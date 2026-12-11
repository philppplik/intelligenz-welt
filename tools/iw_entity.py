"""Shared identities for the magazine and its founder."""

BASE = 'https://intelligenz-welt.de'
ORG_ID = BASE + '/#org'
PERSON_ID = 'https://philipp-paulik.de/#person'
AUTHOR_URL = BASE + '/redakteur/philipp-paulik/'


def organization():
    # No sameAs until we have profiles of the magazine itself. The author's
    # profiles describe a different entity, linked here as founder.
    return {
        '@type': 'NewsMediaOrganization',
        '@id': ORG_ID,
        'name': 'Intelligenz Welt',
        'url': BASE + '/',
        'logo': {'@type': 'ImageObject', 'url': BASE + '/assets/branding/logo-512.png',
                 'width': 512, 'height': 512},
        'founder': {'@type': 'Person', '@id': PERSON_ID, 'name': 'Philipp Paulik', 'url': AUTHOR_URL},
        'description': ('Unabhängiges deutschsprachiges KI-Magazin von Philipp Paulik: KI- und LLM-News, '
                        'Live-Radar trendender Open-Source-Modelle und Artikel zu Agenten, Modellen und Strategie.'),
        'alternateName': ['Intelligenz-Welt', 'IW'],
    }


def homepage_schema(contact_email):
    context = {'@context': 'https://schema.org'}
    return [
        {**context, **organization(), 'email': contact_email},
        {**context, '@type': 'WebSite', 'name': 'Intelligenz Welt', 'url': BASE,
         'inLanguage': 'de-DE', 'publisher': {'@id': ORG_ID}},
    ]
