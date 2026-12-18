"""Shared, home-only CSS for the desktop rails of the two IW editions."""
from pathlib import Path

HOME_RAILS_CSS = '<style id="iw-home-rails">' + Path(__file__).with_suffix('.css').read_text(encoding='utf-8') + '</style>'
