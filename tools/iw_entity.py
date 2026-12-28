"""Shared identities for the magazine and its founder."""

BASE = 'https://intelligenz-welt.de'
ORG_ID = BASE + '/#org'
PERSON_ID = 'https://philipp-paulik.de/#person'
AUTHOR_URL = BASE + '/redakteur/philipp-paulik/'
# Verified third-party reference to the magazine itself (AIBeat directory entry,
# published 2026-12-05). The magazine runs no social profiles of its own, so the
# author's profiles stay on the founder entity and are not copied here.
LISTING_URL = 'https://www.aibeat.dev/news/intelligenz-welt-ai-news-and-model-radar'


def organization():
    # sameAs carries only pages that describe this magazine. Everything else is a
    # policy page on the site itself, which schema.org defines as absolute URLs.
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
        'sameAs': [LISTING_URL],
        'masthead': BASE + '/redakteur/',
        'publishingPrinciples': BASE + '/redaktion/',
        'correctionsPolicy': BASE + '/korrekturen/',
        'ethicsPolicy': BASE + '/transparenz/',
        'actionableFeedbackPolicy': BASE + '/kontakt/',
        'ownershipFundingInfo': BASE + '/ueber-uns/',
        'missionCoveragePrioritiesPolicy': BASE + '/was-ist-intelligenz-welt/',
    }


def homepage_schema(contact_email):
    context = {'@context': 'https://schema.org'}
    return [
        {**context, **organization(), 'email': contact_email},
        {**context, '@type': 'WebSite', 'name': 'Intelligenz Welt', 'url': BASE,
         'inLanguage': 'de-DE', 'publisher': {'@id': ORG_ID}},
    ]
