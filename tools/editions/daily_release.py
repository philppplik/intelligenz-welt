#!/usr/bin/env python3
"""Stage today's Vivliostyle PDF and preview JPEGs before the existing IW download gate.

No live source fetches, uploads, mail, archive-date backfills, or publishing. This
hook only consumes the local site build's API snapshot and replaces that build's
existing copies for today. It must run before mandatory gate_reports.py.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import os
import re
import shutil
import stat
import struct
import subprocess
import sys
import tempfile
from collections.abc import Callable
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo("Europe/Berlin")
MAX_GATE_BYTES = 4_000_000  # Shared private Vercel upload route's payload ceiling.
MAX_OLD_PDF = 5 * 1024 * 1024
MAX_JPEG = 900_000
MAX_HTML = 1_000_000
PREFIX = "intelligenz-welt-tagesausgabe"
PAGE_NAME = re.compile(r"page-(0*[12])\.jpg\Z")


class Recoverable(RuntimeError):
    """All durable targets are intact; preexisting renderer may be used."""


class Unsafe(RuntimeError):
    """Staging is unfit for publishing; stop mandatory workflow."""


class ReportPage(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.pages: dict[int, str] = {}

    def handle_starttag(self, tag: str, attributes: list[tuple[str, str | None]]) -> None:
        if tag != "img":
            return
        src = dict(attributes).get("src") or ""
        prefix = "/assets/report-preview/"
        if src.startswith(prefix):
            name = src.removeprefix(prefix)
            match = PAGE_NAME.fullmatch(name)
            if match:
                self.pages[int(match.group(1))] = name


def inside(p: Path, root: Path) -> bool:
    return p.resolve().is_relative_to(root.resolve())


def plain_path(path: Path, root: Path) -> None:
    if path.is_symlink() or not inside(path, root):
        raise Unsafe(f"Nicht zugelassener Stagingpfad: {path.name}")


def read_limited(path: Path, limit: int) -> bytes:
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"Staging-Datei zu groß: {path.name}")
    return data


def run(cmd: list[str], timeout: int = 35) -> bytes:
    args = {"env": {**os.environ, "LC_ALL": "C"}, "timeout": timeout,
            "capture_output": True, "check": False}
    proc = subprocess.run(cmd, **args)
    if proc.returncode:
        # Failure trace may include paths or tool internals. Keep log bounded.
        msg = proc.stderr.decode("utf-8", errors="replace")[-350:].strip()
        raise ValueError(f"{Path(cmd[0]).name} exit {proc.returncode}: {msg}")
    return proc.stdout


def pdf_basics(data: bytes, max_bytes: int) -> bool:
    return 1024 <= len(data) <= max_bytes and data.startswith(b"%PDF-") and data.rstrip().endswith(b"%%EOF")


def verify_pdf(path: Path, issue: str, lead_url: str) -> tuple[bytes, int]:
    data = read_limited(path, MAX_GATE_BYTES)
    if not pdf_basics(data, MAX_GATE_BYTES):
        raise ValueError("Keine gültige, uploadfähige PDF-Datei.")
    info = run(["pdfinfo", str(path)]).decode("utf-8", errors="replace")
    if not re.search(r"^Creator:\s+Vivliostyle\b", info, re.M):
        raise ValueError("PDF-Metadaten belegen Vivliostyle nicht.")
    if not re.search(r"^Encrypted:\s+no\b", info, re.M):
        raise ValueError("PDF ist verschlüsselt oder nicht eindeutig unverschlüsselt.")
    if re.search(r"^(?:JavaScript|Suspects):\s+yes\b", info, re.M):
        raise ValueError("PDF meldet JavaScript oder unerwartete Strukturmerkmale.")
    pages_match = re.search(r"^Pages:\s+(\d+)\s*$", info, re.M)
    pages = int(pages_match.group(1)) if pages_match else 0
    if not 5 <= pages <= 12:
        raise ValueError(f"Unplausible Seitenzahl der Tagesausgabe: {pages}")
    if not re.search(r"(?:Page size:|Page\s+1 size:)\s+59[45]\.[0-9]+\s+x\s+84[12]\.[0-9]+\s+pts", info):
        raise ValueError("Das PDF ist nicht erkennbar im A4-Hochformat.")
    cover = run(["pdftotext", "-f", "1", "-l", "1", str(path), "-"]).decode("utf-8", errors="replace")
    toc = run(["pdftotext", "-f", "2", "-l", "2", str(path), "-"]).decode("utf-8", errors="replace")
    legal = run(["pdftotext", "-f", str(pages), "-l", str(pages), str(path), "-"]).decode("utf-8", errors="replace")
    if issue not in cover or "Tagesausgabe" not in cover or "Inhalt" not in toc or "Impressum" not in legal:
        raise ValueError("Ausgabe-ID, Inhaltsseite oder Impressum stimmen nicht.")
    urls = run(["pdfinfo", "-url", str(path)]).decode("utf-8", errors="replace")
    if lead_url not in urls or "https://intelligenz-welt.de/impressum/" not in urls:
        raise ValueError("Leitartikel oder Impressum sind nicht verlinkt.")
    return data, pages


def jpeg_dimensions(raw: bytes) -> tuple[int, int]:
    if len(raw) < 50 or not raw.startswith(b"\xff\xd8") or not raw.endswith(b"\xff\xd9"):
        raise ValueError("Vorschaudatei ist kein vollständiges JPEG.")
    i = 2
    while i + 4 < len(raw):
        if raw[i] != 0xff:
            break
        j = i + 1
        while j < len(raw) and raw[j] == 0xff:
            j += 1
        if j + 2 >= len(raw):
            break
        marker = raw[j]
        size = int.from_bytes(raw[j + 1:j + 3], "big")
        if size < 2 or j + 1 + size > len(raw):
            break
        if marker in (0xC0, 0xC1, 0xC2, 0xC3) and size >= 8:
            h, w = struct.unpack(">HH", raw[j + 4:j + 8])
            return w, h
        if marker == 0xda:  # start of scan, before an expected frame header
            break
        i = j + 1 + size
    raise ValueError("JPEG enthält keinen lesbaren Frame-Header.")


def previews(pdf: Path, work: Path) -> dict[tuple[int, int], bytes]:
    result = {}
    for page in (1, 2):
        for size in (1000, 420):
            prefix = work / f"preview-{page}-{size}"
            run(["pdftoppm", "-f", str(page), "-l", str(page), "-singlefile", "-scale-to",
                 str(size), "-jpeg", "-jpegopt", "quality=82" if size == 1000 else "quality=80",
                 str(pdf), str(prefix)])
            output = prefix.with_suffix(".jpg")
            raw = read_limited(output, MAX_JPEG)
            w, h = jpeg_dimensions(raw)
            if h != size or not (0.69 <= w / h <= 0.72):
                raise ValueError(f"Ungültige Formatmaße für Vorschau {page}/{size}: {w} × {h}.")
            result[page, size] = raw
    if result[1, 1000] == result[2, 1000] or result[1, 420] == result[2, 420]:
        raise ValueError("Die zwei PDF-Vorschauseiten sind unerwartet identisch.")
    return result


def atomic_candidate(target: Path, data: bytes, mode: int = 0o644) -> Path:
    handle, file = tempfile.mkstemp(prefix=".iw-vivliostyle-", suffix=".tmp", dir=target.parent)
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(file, mode)
    except BaseException:
        Path(file).unlink(missing_ok=True)
        raise
    return Path(file)


def replace_transaction(candidates: dict[Path, bytes], repo: Path,
                        replace: Callable[[Path, Path], None] = os.replace) -> None:
    """Atomic rename per path; preflight everything; restore on partial commit."""
    new_file: dict[Path, Path] = {}
    backup: dict[Path, Path | None] = {}
    applied: list[Path] = []
    try:
        # Stage all replacement inodes on their target filesystem before changing
        # any target; make rollback inodes here too, not while handling failure.
        for path, data in candidates.items():
            plain_path(path, repo)
            old_exists = path.is_file()
            if path.exists() and not old_exists:
                raise Unsafe(f"Stagingziel ist keine Datei: {path.name}")
            old_mode = stat.S_IMODE(path.stat().st_mode) if old_exists else 0o644
            new_file[path] = atomic_candidate(path, data, old_mode)
            backup[path] = atomic_candidate(path, read_limited(path, MAX_OLD_PDF), old_mode) if old_exists else None
        try:
            for path, temporary in new_file.items():
                replace(temporary, path)
                applied.append(path)
            for path, expected in candidates.items():
                if read_limited(path, MAX_OLD_PDF) != expected:
                    raise Unsafe(f"Nachkontrolle des Stagingziels fehlgeschlagen: {path.name}")
        except BaseException as exc:
            rollback_failures = []
            for path in reversed(applied):
                try:
                    if backup[path] is None:
                        path.unlink(missing_ok=True)
                    else:
                        os.replace(backup[path], path)
                except OSError:
                    rollback_failures.append(path.name)
            if rollback_failures:
                raise Unsafe("Rollback fehlgeschlagen; nicht veröffentlichen: " + ", ".join(rollback_failures)) from exc
            if isinstance(exc, (KeyboardInterrupt, SystemExit)):
                raise
            raise Recoverable("Transaktion zurückgesetzt; die vorherige Standfassung ist unverändert.") from exc
    finally:
        for temporary in (*new_file.values(), *backup.values()):
            if temporary is not None:
                temporary.unlink(missing_ok=True)


def check_staging(repo: Path, out: Path, issue_date: str) -> tuple[list[Path], Path, Path, dict[int, str], bool]:
    if not repo.is_dir() or not out.is_dir() or out.resolve() == repo.resolve() or not inside(out, repo):
        raise Unsafe("Der Ausgabepfad muss ein vorhandenes Unterverzeichnis des Repositorys sein.")
    reports = out / "berichte"
    archive = repo / "report-archive"
    jpg_dir = out / "assets" / "report-preview"
    page = reports / "index.html"
    for parent in (reports, archive, jpg_dir):
        plain_path(parent, repo)
        if not parent.is_dir():
            raise Recoverable(f"Erwartetes Stagingverzeichnis fehlt: {parent.name}")
    pdfs = [reports / f"{PREFIX}.pdf", reports / f"{PREFIX}-{issue_date}.pdf",
            archive / f"{issue_date}.pdf"]
    for path in pdfs:
        plain_path(path, repo)
        if not path.is_file() or not pdf_basics(read_limited(path, MAX_OLD_PDF), MAX_OLD_PDF):
            raise Recoverable(f"Keine gültige bestehende Staging-Ausgabe für heute: {path.name}")
    plain_path(page, repo)
    html = read_limited(page, MAX_HTML).decode("utf-8")
    parsed = ReportPage()
    parsed.feed(html)
    if set(parsed.pages) != {1, 2}:
        raise Recoverable("Berichte-Seite verweist nicht auf genau zwei erwartete Vorschaubilder.")
    if html.count("Vorschauseiten aus dem aktuellen PDF.") == 1:
        replace_caption = False
    elif html.count('<figcaption>Echte PDF-Vorschau vom ') == 1:
        replace_caption = True
    else:
        raise Recoverable("Vorschautext der Berichte-Seite lässt sich nicht verlässlich abgleichen.")
    return pdfs, jpg_dir, page, parsed.pages, replace_caption


def build(args: argparse.Namespace) -> dict:
    repo = args.repo_root.resolve()
    out = args.site_out.resolve()
    if not inside(out, repo) or out == repo:
        raise Unsafe("Nicht zugelassener Site-Ausgabepfad.")
    renderer_dir = args.renderer_dir.resolve()
    sys.path.insert(0, str(renderer_dir))
    dw = importlib.import_module("daily_weekly")
    renderer = importlib.import_module("render_edition")
    local = dw.parse_stamp(args.as_of).astimezone(BERLIN) if args.as_of else datetime.now(BERLIN)
    if local.date() != datetime.now(BERLIN).date():
        raise Unsafe("Dieser Release-Hook darf kein früheres oder künftiges Datum überschreiben.")
    today = local.date().isoformat()
    issue = "IW-T-" + today.replace("-", "")
    pdfs, jpg_dir, report_page, names, replace_caption = check_staging(repo, out, today)
    input_snapshot = out / "api" / "v1" / "articles.json"
    plain_path(input_snapshot, out)
    # Private working directory must never fall inside build output or archive.
    with tempfile.TemporaryDirectory(prefix="iw-vivliostyle-private-") as temp:
        work = Path(temp)
        if inside(work, out) or inside(work, repo / "report-archive"):
            raise Unsafe("Privates Arbeitsverzeichnis wäre Teil des veröffentlichten Baums.")
        try:
            data, mode, digest = dw.prepare_source(str(input_snapshot), None, False)
            source_time = dw.parse_stamp(data["generated_at"]).astimezone(BERLIN)
            if source_time.date() != local.date() or source_time.timestamp() > local.timestamp():
                raise ValueError("Der lokale Artikelstand gehört nicht zum aktuellen Redaktionsfenster.")
            slate = dw.edition("daily", local, today, None, data, mode, digest, args.limit)
            if slate.get("fallback") or slate.get("issue_id") != issue or not slate.get("lead"):
                raise ValueError("Keine verwendbare dynamische Tagesausgabe für heute.")
            slate_file = work / "staged-slate.json"
            slate_file.write_text(json.dumps(slate, ensure_ascii=False), encoding="utf-8")
            pdf = work / "tagesausgabe.pdf"
            renderer.generate(slate_file, pdf, args.cli, args.browser)
            validated, pages = verify_pdf(pdf, issue, slate["lead"]["url"])
            shots = previews(pdf, work)
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
            raise Recoverable(f"Vivliostyle-Vorbereitung fehlgeschlagen: {exc}") from exc
        changes = {target: validated for target in pdfs}
        for index in (1, 2):
            # Preserve the report page's generated filename (Poppler pads when
            # old PDF had 10+ pages); refresh unpadded breaker aliases too.
            changes[jpg_dir / names[index]] = shots[index, 1000]
            changes[jpg_dir / f"page-{index}.jpg"] = shots[index, 1000]
            thumb = "breaker-thumb.jpg" if index == 1 else "breaker-thumb2.jpg"
            changes[jpg_dir / thumb] = shots[index, 420]
        if replace_caption:
            html = read_limited(report_page, MAX_HTML).decode("utf-8")
            fixed, count = re.subn(r"<figcaption>Echte PDF-Vorschau vom [^<]+</figcaption>",
                                   "<figcaption>Vorschauseiten aus dem aktuellen PDF. Für lesbare Details das PDF öffnen.</figcaption>",
                                   html)
            if count != 1:
                raise Recoverable("Vorschaucaption konnte nicht eindeutig abgeglichen werden.")
            changes[report_page] = fixed.encode("utf-8")
        replace_transaction(changes, repo)
    return {
        "status": "vivliostyle-staged", "date": today, "issue_id": issue, "pages": pages,
        "pdf_sha256": hashlib.sha256(validated).hexdigest(),
        "sha256_previews": [hashlib.sha256(shots[key]).hexdigest() for key in sorted(shots)],
        "pdfs_staged": len(pdfs), "jpeg_renders": len(shots),
        "gate_required": True,
    }


def main() -> int:
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--repo-root", type=Path, default=Path("."))
    arg.add_argument("--site-out", type=Path, default=Path("site/out"))
    arg.add_argument("--renderer-dir", type=Path, default=Path(__file__).resolve().parent)
    arg.add_argument("--cli", default="vivliostyle")
    arg.add_argument("--browser", default="google-chrome")
    arg.add_argument("--as-of", help="ISO-Zeitpunkt im heutigen Berliner Kalendertag; sonst aktuelle Zeit.")
    arg.add_argument("--limit", type=int, default=7)
    arg.add_argument("--fallback-to-existing", action="store_true",
                     help="Nur bei sicher unverändertem Staging mit dem bestehenden Renderer fortfahren.")
    args = arg.parse_args()
    if not 1 <= args.limit <= 15:
        arg.error("--limit muss von 1 bis 15 reichen.")
    try:
        print(json.dumps(build(args), ensure_ascii=False))
        return 0
    except Recoverable as exc:
        print(f"::warning::IW-Tagesausgabe: {str(exc)[:650]} Bestehender Download-Gate-Lauf bleibt verpflichtend.", file=sys.stderr)
        return 0 if args.fallback_to_existing else 3
    except (OSError, ValueError, Unsafe, ImportError) as exc:
        print(f"::error::IW-Tagesausgabe: {str(exc)[:650]} Nicht veröffentlichen.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
