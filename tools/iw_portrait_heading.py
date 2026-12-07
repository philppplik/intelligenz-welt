"""Shared visual heading for Intelligenz Welt's four directory indexes."""
from html import escape

CSS = """
.portraits.p-overview{padding-top:0}
.portrait-directory-hero{display:block;text-align:center;margin:0 auto clamp(25px,4vw,48px);padding:clamp(34px,6vw,82px) 0 0}
.portrait-directory-hero > h1{font-size:clamp(48px,8.5vw,100px);line-height:.98;letter-spacing:-.06em;margin:0;font-weight:800;color:var(--fg)}
.portrait-directory-hero > .portrait-directory-subtitle{font-size:clamp(20px,3vw,34px);line-height:1.16;letter-spacing:-.025em;font-weight:650;margin:clamp(10px,1.8vw,22px) 0 0;color:var(--fg);text-wrap:balance}
.portrait-directory-hero > .portrait-directory-intro{font-size:clamp(14px,1.35vw,17px);line-height:1.6;color:var(--mut);max-width:60ch;margin:12px auto 0;text-wrap:pretty}
"""


def render(subtitle, description):
    """Use one semantic H1, with the narrower category kept in plain text below."""
    return ('<div class="portrait-directory-hero"><h1>Portraits</h1>'
            f'<p class="portrait-directory-subtitle">{escape(subtitle)}</p>'
            f'<p class="portrait-directory-intro">{escape(description)}</p></div>')
