"""Exact, editorially verified model identities for the IW radar."""
from html import escape

# Keep upstream owner/repo IDs intact. Never infer links from names or families:
# forks and quantized variants can otherwise point to a different model.
REVIEWED = {"google/magenta-realtime-3": "magenta-realtime-3"}


def portrait_links(catalog):
    slugs = {model["slug"] for model in catalog["models"]}
    return {repo: f"/ki-modelle/{slug}/" for repo, slug in REVIEWED.items()
            if slug in slugs}


def model_label(repo, text, links):
    href = links.get(repo)
    if href:
        return f'<a class="radar-portrait-link" href="{escape(href, quote=True)}">{escape(text)}</a>'
    return escape(text)
