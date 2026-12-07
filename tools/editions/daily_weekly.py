#!/usr/bin/env python3
"""Read official IW editorial metadata and emit a deterministic PDF-edition slate.

No mail, no private content, no publication. A missing source fails closed unless
--allow-empty explicitly requests a clearly labeled local draft. ISO weeks run
Monday to Monday in Europe/Berlin; this is not the newsletter's send-slot window.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo("Europe/Berlin")
API = "https://intelligenz-welt.de/api/v1/articles.json"
OWN_HOSTS = frozenset({"intelligenz-welt.de", "www.intelligenz-welt.de"})
MAX_BYTES = 8 * 1024 * 1024
MAX_INPUT_ITEMS = 10_000
SLUG = re.compile(r"^/artikel/[a-z0-9]+(?:-[a-z0-9]+)*/?$")
IMAGE = re.compile(r"^/assets/editorial/[a-z0-9][a-z0-9._-]{0,255}\.(?:jpg|jpeg|png|webp)$", re.I)
ID = re.compile(r"^iw:[a-z0-9][a-z0-9-]{0,255}$")
DAYS = ("Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag")


def parse_stamp(value: object) -> datetime:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2})", value):
        raise ValueError("Zeitangaben brauchen ein ISO-Format mit Offset oder Z.")
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if result.utcoffset() is None:
        raise ValueError("Zeitangaben brauchen einen UTC-Offset.")
    return result.astimezone(BERLIN)


def parse_day(value: str) -> date:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError("Datum muss als JJJJ-MM-TT eingegeben werden.")
    return date.fromisoformat(value)


def at_start(day: date) -> datetime:
    return datetime.combine(day, time.min, tzinfo=BERLIN)


def parse_week(value: str) -> date:
    match = re.fullmatch(r"(\d{4})-W(\d{2})", value)
    if not match:
        raise ValueError("ISO-Woche muss als JJJJ-Wnn eingegeben werden.")
    return date.fromisocalendar(int(match[1]), int(match[2]), 1)


def window(kind: str, as_of: datetime, day: str | None = None,
           week: str | None = None) -> tuple[datetime, datetime, datetime]:
    if kind == "daily":
        if week:
            raise ValueError("--week ist nur für weekly.")
        start = at_start(parse_day(day) if day else as_of.date())
        end = at_start(start.date() + timedelta(days=1))
    elif kind == "weekly":
        if day:
            raise ValueError("--date ist nur für daily; für Wochen --week JJJJ-Wnn nutzen.")
        selected = parse_week(week) if week else as_of.date() - timedelta(days=as_of.weekday() + 7)
        start = at_start(selected)
        end = at_start(start.date() + timedelta(days=7))
    else:
        raise ValueError("Unbekannter Ausgabetyp.")
    if as_of < start:
        raise ValueError("Der Ausgabezeitraum liegt nach dem angegebenen Redaktionsschluss.")
    return start, end, min(end, as_of)


def clean_text(raw: object, max_len: int) -> str:
    if not isinstance(raw, str):
        return ""
    # Article fields are declared plain text; keep the publisher's text verbatim.
    # Renderer must HTML-escape these values (adapter doesn't interpret markup).
    cleaned = " ".join("".join(c for c in unicodedata.normalize("NFC", raw)
                               if not (unicodedata.category(c) in {"Cf", "Cc"} and c not in "\r\n\t")).split())
    if len(cleaned) <= max_len:
        return cleaned
    partial = cleaned[:max_len - 1]
    clipped = partial.rsplit(" ", 1)[0] if " " in partial else partial
    return clipped.rstrip() + "…"


def safe_own_url(raw: object, pattern: re.Pattern) -> str:
    if not isinstance(raw, str) or len(raw) > 1024 or any(c.isspace() or c in "\\<>" for c in raw):
        return ""
    try:
        split = urllib.parse.urlsplit(raw)
        if split.scheme != "https" or split.netloc.lower() not in OWN_HOSTS or not pattern.fullmatch(split.path):
            return ""
    except ValueError:
        return ""
    # Only the confirmed canonical article/image path. Never preserve UTM,
    # fragments, or any query payload in a distributable PDF link.
    return urllib.parse.urlunsplit(("https", split.netloc.lower(), split.path, "", ""))


def load_bytes(source: str | None) -> bytes:
    if source:
        with Path(source).open("rb") as stream:
            raw = stream.read(MAX_BYTES + 1)
    else:
        request = urllib.request.Request(API, headers={
            "User-Agent": "IW-Edition-Renderer/1.0", "Accept": "application/json",
        })
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *args, **kwargs):
                return None
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=15) as stream:
            if stream.headers.get_content_type() != "application/json":
                raise ValueError("Die offizielle Artikelquelle lieferte kein JSON.")
            raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Artikel-Datensatz überschreitet das Größenlimit.")
    return raw


def decode(raw: bytes) -> dict:
    try:
        data = json.loads(raw.decode("utf-8-sig"))
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise ValueError("Ungültiges Artikel-JSON.") from exc
    if not isinstance(data, dict) or str(data.get("version")) != "1":
        raise ValueError("Unbekannte Artikel-API-Version.")
    if not isinstance(data.get("articles"), list) or len(data["articles"]) > MAX_INPUT_ITEMS:
        raise ValueError("Ungültige oder zu große Artikelliste.")
    base = data.get("base")
    if base not in {"https://intelligenz-welt.de", "https://www.intelligenz-welt.de"}:
        raise ValueError("Der Snapshot muss den offiziellen IW-Ursprung deklarieren.")
    if "count" in data and data["count"] != len(data["articles"]):
        raise ValueError("Artikelanzahl im Snapshot widerspricht der Liste.")
    try:
        parse_stamp(data.get("generated_at"))
    except ValueError as exc:
        raise ValueError("Snapshot hat keinen gültigen Quellzeitpunkt.") from exc
    return data


def prepare_source(source: str | None, fallback_snapshot: str | None,
                   allow_empty: bool) -> tuple[dict | None, str, str | None]:
    try:
        raw = load_bytes(source)
        return decode(raw), "snapshot" if source else "live", hashlib.sha256(raw).hexdigest()
    except (OSError, ValueError) as first:
        if fallback_snapshot:
            try:
                raw = load_bytes(fallback_snapshot)
                return decode(raw), "fallback", hashlib.sha256(raw).hexdigest()
            except (OSError, ValueError) as second:
                if not allow_empty:
                    raise ValueError("Artikelquelle und lokaler Ersatzsnapshot nicht nutzbar.") from second
        elif not allow_empty:
            raise ValueError(f"Artikelquelle nicht nutzbar: {first}") from first
    return None, "unavailable", None


def normalize(data: dict | None, start: datetime, end: datetime, cutoff: datetime,
              source_generated: datetime | None) -> tuple[list[dict], int, int]:
    valid: dict[str, dict] = {}
    invalid = 0
    later_changes = 0
    if not data:
        return [], invalid, later_changes
    for raw in data["articles"]:
        if not isinstance(raw, dict):
            invalid += 1
            continue
        try:
            published = parse_stamp(raw.get("published"))
            raw_updated = raw.get("updated")
            updated = parse_stamp(raw_updated) if raw_updated else published
        except ValueError:
            invalid += 1
            continue
        if not (start <= published < end and published <= cutoff):
            continue
        # A document updated after editorial cutoff isn't valid historical copy.
        if updated > cutoff or (source_generated is not None and
                                 (published > source_generated or updated > source_generated)):
            later_changes += 1
            continue
        title = clean_text(raw.get("title"), 250)
        url = safe_own_url(raw.get("url"), SLUG)
        model_id = raw.get("id")
        kind = raw.get("kind")
        if (not title or not url or not isinstance(model_id, str) or not ID.fullmatch(model_id)
                or kind not in ("artikel", "ueberblick") or updated < published):
            invalid += 1
            continue
        entry = {
            "id": model_id,
            "title": title,
            "url": url,
            "summary": clean_text(raw.get("summary"), 360),
            "category": clean_text(raw.get("category"), 48),
            "kind": kind,
            "published_at": published.isoformat(timespec="seconds"),
            "image": safe_own_url(raw.get("image"), IMAGE) or None,
            "source": "Intelligenz Welt",
            "_published": published,
            "_updated": updated,
        }
        # The canonical URL is the primary deduplication key. Deterministic
        # tie-breaking also works when equivalent snapshots reorder their input.
        prev = valid.get(url)
        keys = lambda v: (v["_updated"].timestamp(), -(len(v["id"])), v["id"], v["title"],
                          v["summary"], v["category"], v["image"] or "")
        if prev is None or keys(entry) > keys(prev):
            valid[url] = entry
    rows = sorted(valid.values(), key=lambda row: (-row["_published"].timestamp(), row["url"]))
    seen_ids: set[str] = set()
    unique = []
    for row in rows:
        if row["id"] in seen_ids:
            continue
        seen_ids.add(row["id"])
        unique.append(row)
    for row in unique:
        row.pop("_published")
        row.pop("_updated")
    return unique, invalid, later_changes


def choose(rows: list[dict], kind: str, limit: int) -> list[dict]:
    own = [entry for entry in rows if entry["kind"] == "artikel"]
    roundups = [entry for entry in rows if entry["kind"] == "ueberblick"]
    if kind == "daily":
        return (own + roundups)[:limit]
    # Keep one original feature per day when available, then fill by date with
    # other original feature pieces. Roundups never displace original features.
    by_day: dict[str, dict] = {}
    for entry in own:
        by_day.setdefault(entry["published_at"][:10], entry)
    chosen = list(by_day.values())
    lead_ids = {row["id"] for row in chosen}
    return (chosen + [row for row in own if row["id"] not in lead_ids] + roundups)[:limit]


def edition(kind: str, as_of: datetime, day: str | None, week: str | None,
            data: dict | None, input_status: str, digest: str | None, limit: int) -> dict:
    if as_of.utcoffset() is None:
        raise ValueError("Naiver Redaktionsschluss ist nicht zulässig.")
    as_of = as_of.astimezone(BERLIN)
    start, end, cutoff = window(kind, as_of, day, week)
    source_generated = parse_stamp(data["generated_at"]) if data else None
    status = input_status
    if source_generated and source_generated > cutoff and status != "fallback":
        status = "historical"
    notices: list[str] = []
    if status == "unavailable":
        notices.append("Die Artikelquelle war nicht erreichbar. Dieser Entwurf enthält keine Ersatzmeldungen.")
    elif status == "fallback":
        notices.append("Die Primärquelle war nicht nutzbar. Es wurde ein ausdrücklich bereitgestellter lokaler Ersatzsnapshot verwendet.")
    if source_generated and source_generated > cutoff:
        notices.append("Rückblick aus einem späteren Artikelsnapshot; nach Redaktionsschluss geänderte Beiträge wurden ausgeschlossen.")
    if kind == "weekly" and cutoff < end:
        notices.append("Zwischenstand dieser Kalenderwoche; der Zeitraum ist noch nicht abgeschlossen.")
    rows, invalid, later_changes = normalize(data, start, end, cutoff, source_generated)
    picked = choose(rows, kind, limit)
    if later_changes:
        notices.append(f"{later_changes} Beiträge oder Datensätze mit späterer Änderung/Veröffentlichung wurden nicht übernommen.")
    if invalid:
        notices.append(f"{invalid} Datensätze mit ungültigen Quellenangaben oder Zeitfeldern wurden übersprungen.")
    if not picked and status != "unavailable":
        notices.append("Im verfügbaren Artikelsnapshot liegen für diesen Zeitraum keine geeigneten Beiträge vor.")
    elif picked and len(picked) < len(rows):
        notices.append(f"Redaktionelle Auswahl: {len(picked)} von {len(rows)} verfügbaren Beiträgen im Zeitraum.")
    if source_generated and source_generated < cutoff:
        notices.append(f"Die Artikelquelle wurde zuletzt am {source_generated.strftime('%d.%m.%Y um %H:%M Uhr')} erstellt; spätere Beiträge können fehlen.")
    iso_year, iso_number, _ = start.date().isocalendar()
    iso_week = f"{iso_year}-W{iso_number:02}"
    if kind == "daily":
        issue_id = "IW-T-" + start.strftime("%Y%m%d")
        title = "Intelligenz Welt Tagesausgabe"
        label = f"{DAYS[start.weekday()]}, {start.strftime('%d.%m.%Y')}"
    else:
        issue_id = f"IW-W-{iso_year}-KW{iso_number:02}"
        title = "Intelligenz Welt Wochenausgabe"
        label = f"KW {iso_number:02}/{iso_year} · {start.strftime('%d.%m.%Y')}–{(end - timedelta(days=1)).strftime('%d.%m.%Y')}"
    return {
        "schema_version": 1,
        "kind": kind,
        "title": title,
        "issue_id": issue_id,
        "date_iso": start.date().isoformat(),
        "week_iso": iso_week,
        "period": {"start": start.isoformat(), "end": end.isoformat(),
                   "timezone": "Europe/Berlin", "label": label},
        "cutoff": cutoff.isoformat(timespec="seconds"),
        "generated_at": as_of.isoformat(timespec="seconds"),
        "source_generated_at": source_generated.isoformat(timespec="seconds") if source_generated else None,
        "source_url": API,
        "source_status": status,
        "source_sha256": digest,
        "fallback": input_status in ("fallback", "unavailable"),
        "notices": notices,
        "counts": {"in_period": len(rows), "included": len(picked), "invalid": invalid,
                   "later_changes": later_changes},
        "lead": picked[0] if picked else None,
        "articles": picked[1:],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=("daily", "weekly"), required=True)
    parser.add_argument("--date", help="Tagesausgabe JJJJ-MM-TT; Standard: aktueller Berliner Kalendertag")
    parser.add_argument("--week", help="ISO-Kalenderwoche JJJJ-Wnn; Standard: letzte vollständig abgeschlossene Woche")
    parser.add_argument("--as-of", help="ISO-Zeitpunkt mit Offset/Z; ansonsten SOURCE_DATE_EPOCH oder jetzt",
                        default=None)
    parser.add_argument("--source", metavar="JSON", help="Unveränderter lokaler IW-Artikel-API-Snapshot; sonst offizielles HTTPS-API")
    parser.add_argument("--fallback-snapshot", metavar="JSON", help="Offizieller lokaler Snapshot bei Fehler; sichtbar gekennzeichnet")
    parser.add_argument("--limit", type=int, help="Obergrenze inklusive Leitartikel (1 bis 15)")
    parser.add_argument("--allow-empty", action="store_true", help="Bei Quellausfall ausdrücklich einen leeren, beschrifteten Entwurf erlauben")
    parser.add_argument("--output", "-o", metavar="JSON", help="Pfad; sonst Ausgabe auf stdout")
    args = parser.parse_args()
    max_by_kind = {"daily": 7, "weekly": 10}
    limit = args.limit if args.limit is not None else max_by_kind[args.kind]
    if not 1 <= limit <= 15:
        parser.error("--limit muss von 1 bis 15 reichen.")
    try:
        explicit = args.as_of
        if explicit:
            as_of = parse_stamp(explicit)
        elif "SOURCE_DATE_EPOCH" in os.environ:
            as_of = datetime.fromtimestamp(int(os.environ["SOURCE_DATE_EPOCH"]), tz=timezone.utc).astimezone(BERLIN)
        else:
            as_of = datetime.now(BERLIN)
        window(args.kind, as_of, args.date, args.week)  # Reject bad dates before opening inputs.
        data, status, digest = prepare_source(args.source, args.fallback_snapshot, args.allow_empty)
        payload = edition(args.kind, as_of, args.date, args.week, data, status, digest, limit)
        serialized = json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        if args.output:
            Path(args.output).write_text(serialized, encoding="utf-8")
        else:
            sys.stdout.write(serialized)
    except (OSError, ValueError, OverflowError) as exc:
        print(f"daily_weekly: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
