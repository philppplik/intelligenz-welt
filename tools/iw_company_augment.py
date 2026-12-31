#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Schärft die IW-Unternehmens-Porträts und ergänzt Fireworks AI.

Idempotent: mehrfaches Ausführen ändert nichts zusätzlich. Schreibt
content/portraits.json mit indent=2 zurück (Format des Bestands).
Aufruf im Repo-Root: python3 tools/iw_company_augment.py
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'content', 'portraits.json')
CHECKED = '2026-12-31'

SOURCES = {
    'google-blog-argon': {
        'title': 'Gemini 4 Argon: Built to solve your hardest problems',
        'url': 'https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-argon/',
        'accessed': CHECKED,
    },
    'google-blog-neon': {
        'title': 'Introducing Gemini 4 Neon',
        'url': 'https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-neon/',
        'accessed': CHECKED,
    },
    'zai-blog-glm53': {
        'title': 'GLM-5.3: Frontier Coding with Emergent Cyber Capabilities',
        'url': 'https://z.ai/blog/glm-5.3',
        'accessed': CHECKED,
    },
    'hf-zai-glm53': {
        'title': 'zai-org/GLM-5.3 auf Hugging Face',
        'url': 'https://huggingface.co/zai-org/GLM-5.3',
        'accessed': CHECKED,
    },
    'aws-bedrock-glm53': {
        'title': 'GLM 5.3, Modellkarte von Amazon Bedrock',
        'url': 'https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-zai-glm-5-3.html',
        'accessed': CHECKED,
    },
    'fireworks-about': {
        'title': 'Fireworks: Own your specialized intelligence',
        'url': 'https://fireworks.ai/',
        'accessed': CHECKED,
    },
    'fireworks-series-d': {
        'title': 'Fireworks Raises a $1.5 Billion Series D to Lead the Specialized Intelligence Revolution',
        'url': 'https://fireworks.ai/news/fireworks-raises-1-5-billion-series-d',
        'accessed': CHECKED,
    },
    'reuters-fireworks': {
        'title': 'Nvidia-backed startup Fireworks valued at $17.5 billion in latest funding',
        'url': 'https://www.reuters.com/technology/nvidia-backed-startup-fireworks-valued-175-billion-latest-funding-2026-07-16/',
        'accessed': CHECKED,
    },
    'cnbc-fireworks': {
        'title': 'Fireworks hits $17.5 billion valuation and $1B in annualized revenue',
        'url': 'https://www.cnbc.com/2026/07/16/fireworks-nvidia-cloud-ai-startup-value.html',
        'accessed': CHECKED,
    },
    'fireworks-serverless': {
        'title': 'Serverless inference overview, Fireworks AI Docs',
        'url': 'https://docs.fireworks.ai/serverless/overview',
        'accessed': CHECKED,
    },
    'fireworks-incident': {
        'title': 'October 2026 security incident update',
        'url': 'https://fireworks.ai/security/bulletins/october-2026-security-incident-update',
        'accessed': CHECKED,
    },
    'bi-fireworks-funding': {
        'title': 'Fireworks AI is in early talks for new funding at a valuation between $30 billion and $40 billion',
        'url': 'https://www.businessinsider.com/fireworks-ai-is-seeking-new-funding-at-around-valuation-2026-10',
        'accessed': CHECKED,
    },
}

SEO_TITLES = {
    'bytedance': 'ByteDance: Konzern hinter TikTok, Doubao und Seedream',
    'google-deepmind': 'Google DeepMind: Was ist das? Gemini, AlphaFold und Forschung',
    'z-ai': 'z.ai: Was ist das? GLM-Modelle, Preise und Zugang erklärt',
    'alibaba': 'Alibaba Cloud: Qwen-Modelle, Model Studio und Zugang erklärt',
    'fireworks-ai': 'Fireworks AI: Was ist das? Inference, Preise und Modelle',
}

ZAI_RICH = {
    'eyebrow': 'Zhipu · GLM · offene Gewichte',
    'headline': 'Ein Modellhaus mit offenen Gewichten.',
    'intro': ('Z.ai, international früher als Zhipu AI bekannt, ist ein chinesisches KI-Unternehmen aus Peking. Es entwickelt die GLM-Familie und '
              'veröffentlicht die Flaggschiffe als offene Gewichte; die API läuft über api.z.ai. Für die Praxis sind drei Ebenen zu trennen: das '
              'Unternehmen, ein konkretes Modell wie GLM-5.3 und der Zugangsweg über API, Hugging Face oder einen Cloud-Anbieter.'),
    'repo': 'zai-org',
    'primary': 'zai-docs-glm53',
    'layers': [
        ['Unternehmen', 'Zhipu / Z.ai, Peking, gegründet 2019'],
        ['Modelle', 'GLM-5.3, GLM-5.3-Flash, dazu Vision-, Video- und OCR-Modelle'],
        ['Zugang', 'api.z.ai, GLM Coding Plan, Hugging Face, ModelScope, Amazon Bedrock'],
    ],
    'sections': [
        ['Woher das Unternehmen kommt',
         'Z.ai entstand 2019 als Ausgründung der Tsinghua-Universität und ist seit Januar 2026 in Hongkong börsennotiert. International trat das '
         'Unternehmen als Zhipu AI auf; die Marke Z.ai bündelt heute die Entwicklerangebote. Dieses Portrait behandelt nur den KI-Ausschnitt, keine '
         'vollständige Unternehmensanalyse.', 'zai-model-api'],
        ['GLM-5.3 ist das Flaggschiff',
         'GLM-5.3 nutzt dasselbe Basismodell wie GLM-5.2; alle Verbesserungen kommen laut Anbieter aus dem Post-Training. Die Modellkarte von Amazon '
         'Bedrock nennt 753 Milliarden Parameter insgesamt, 744 Milliarden ohne die Multi-Token-Prediction-Schicht, rund 40 Milliarden aktiv pro Token, '
         'ein Kontextfenster von einer Million Token und bis zu 128.000 Ausgabe-Token.', 'aws-bedrock-glm53'],
        ['Offene Gewichte, mehrere Bezugswege',
         'Die Gewichte liegen auf Hugging Face und ModelScope, zusätzlich ist GLM-5.3 über Cloud-Anbieter wie Amazon Bedrock erreichbar. Wer selbst '
         'hostet, braucht Hardware für ein Modell dieser Größe; wer die API nutzt, bleibt von Region und Bedingungen des Anbieters abhängig.',
         'hf-zai-glm53'],
        ['Modellname, Marke, Firmenname',
         'In China firmiert das Unternehmen als 智谱 (Zhipu), die Modellfamilie heißt GLM, General Language Model. Verwechslungen entstehen, weil Modell, '
         'Marke und Firma unterschiedlich heißen; die Modell-ID im API-Aufruf ist die verlässliche Angabe.', 'zai-docs-glm53'],
    ],
    'milestones': [
        ['2019', 'Ausgründung der Tsinghua-Universität.', 'zai-model-api'],
        ['Januar 2026', 'Börsengang in Hongkong.', 'zai-model-api'],
        ['14.08.2026', 'GLM-5.3 veröffentlicht, Verbesserungen ausschließlich aus Post-Training.', 'zai-blog-glm53'],
    ],
    'offerings': [
        ['GLM-5.3', 'Flaggschiff für Coding und Agenten, offene Gewichte, ein Million Token Kontext.', 'aws-bedrock-glm53'],
        ['GLM-5.3-Flash', 'Schnellere, günstigere Variante derselben Familie.', 'zai-docs-glm53flash'],
        ['GLM Coding Plan', 'Abo-Zugang für Coding-Werkzeuge über die Plattform z.ai.', 'zai-model-api'],
    ],
    'checks': [
        'Modell-ID im API-Aufruf prüfen: GLM-5.3, GLM-5.3-Flash und GLM-5.3-FlashX sind verschiedene Modelle.',
        'Lizenz der Gewichte vor dem Selbsthosting lesen. Offene Gewichte bedeuten nicht automatisch freie kommerzielle Nutzung.',
        'Herkunft und Region prüfen: Das Unternehmen steht auf der Entity List des US-Handelministeriums, Nutzung und Beschaffung können je nach Land und Anbieter geregelt sein.',
        'Preis pro Token und Kontextlänge am gewählten Endpunkt nachsehen, nicht aus Vergleichstabellen übernehmen.',
    ],
    'faq': [
        ['Was ist Z.ai?',
         'Z.ai ist ein chinesisches KI-Unternehmen aus Peking, international früher als Zhipu AI bekannt. Es entwickelt die GLM-Modellfamilie und '
         'veröffentlicht die Flaggschiffe mit offenen Gewichten.', 'zai-model-api'],
        ['Ist GLM-5.3 Open Source?',
         'Die Gewichte von GLM-5.3 liegen auf Hugging Face und ModelScope. Welche Lizenz gilt und ob kommerzielle Nutzung erlaubt ist, steht in der '
         'Lizenzdatei und muss vor dem Einsatz geprüft werden.', 'hf-zai-glm53'],
        ['Wie groß ist GLM-5.3?',
         'Laut Modellkarte von Amazon Bedrock 753 Milliarden Parameter insgesamt, davon rund 40 Milliarden aktiv pro Token, mit einem Kontextfenster '
         'von einer Million Token und bis zu 128.000 Ausgabe-Token.', 'aws-bedrock-glm53'],
    ],
}

FIREWORKS = {
    'slug': 'fireworks-ai',
    'name': 'Fireworks AI',
    'seo_title': 'Fireworks AI: Was ist das? Inference, Preise und Modelle',
    'initials': 'FW',
    'summary': ('Fireworks AI ist ein US-amerikanisches Infrastrukturunternehmen aus San Mateo, das offene Modelle für andere Firmen betreibt: '
                'Serverless-Inference, eigenes Training und mehrere Regionen. Gegründet 2022 von ehemaligen Meta-Ingenieuren, im Juli 2026 mit '
                '17,5 Milliarden Dollar bewertet.'),
    'detail': ('Die Plattform api.fireworks.ai stellt offene Modelle per API bereit, abgerechnet pro Token, dazu Fireworks Training für eigenes '
               'Post-Training und eine eigene Modellreihe. Zu den genannten Kunden gehören Uber und Shopify, CEO ist Lin Qiao. Im Oktober 2026 '
               'bestätigte das Unternehmen einen Sicherheitsvorfall; im Oktober 2026 wurde außerdem über Gespräche für eine neue Finanzierungsrunde berichtet.'),
    'limits': ('Eine Inference-Plattform ist kein Modellhersteller im engeren Sinn: Was ein Modell kann, hängt am Modell, nicht am Hoster. Preise, '
               'Modellkatalog und Regionsverfügbarkeit ändern sich laufend. Der Sicherheitsvorfall vom Oktober 2026 zeigt, dass bei einem Hoster auch '
               'Konto- und Abrechnungsdaten betroffen sein können.'),
    'sources': ['fireworks-about', 'fireworks-series-d', 'reuters-fireworks', 'cnbc-fireworks', 'fireworks-serverless', 'fireworks-incident', 'bi-fireworks-funding'],
    'facts': [
        {'label': 'Gegründet', 'value': '2022 von ehemaligen Meta-Ingenieuren', 'source': 'reuters-fireworks'},
        {'label': 'Sitz', 'value': 'San Mateo, Kalifornien', 'source': 'fireworks-series-d'},
        {'label': 'Geschäftsführung', 'value': 'Lin Qiao, Mitgründerin und CEO', 'source': 'fireworks-series-d'},
        {'label': 'Bewertung', 'value': '17,5 Milliarden US-Dollar nach der Series D im Juli 2026; im Oktober 2026 Gespräche über 30 bis 40 Milliarden', 'source': 'bi-fireworks-funding'},
        {'label': 'Umsatz', 'value': 'über 1 Milliarde US-Dollar annualisiert (Juli 2026, Anbieterangabe)', 'source': 'fireworks-series-d'},
    ],
    'rich': {
        'eyebrow': 'Inference · Training · Regionen',
        'headline': 'Inference als Geschäft.',
        'intro': ('Fireworks betreibt offene Modelle für andere Firmen: per API abgerechnet pro Token, dazu Training auf eigenen Daten und mehrere '
                  'Regionen. Das Unternehmen entwickelt selbst Modelle, sein Hauptgeschäft ist aber die Bereitstellung. Für die Praxis heißt das: '
                  'Qualität kommt vom Modell, Geschwindigkeit, Preis und Vertrag kommen vom Hoster.'),
        'repo': 'fireworks-ai',
        'primary': 'fireworks-about',
        'layers': [
            ['Unternehmen', 'Fireworks AI, San Mateo, gegründet 2022'],
            ['Plattform', 'Serverless-Inference, Training, Modellbibliothek'],
            ['Kunden', 'Firmen mit eigenen Modellen, genannt Uber und Shopify'],
        ],
        'sections': [
            ['Was Fireworks verkauft',
             'Fireworks betreibt offene Modelle für andere Firmen. Der Serverless-Zugang läuft über api.fireworks.ai, abgerechnet pro Token, ohne '
             'eigene GPUs. Dazu kommen dedizierte Deployments, mehrere Regionen und Werkzeuge für eigenes Post-Training. Sechs Serverless-Modi '
             'unterscheiden sich in Preis und Latenz.', 'fireworks-serverless'],
            ['Wachstum in Zahlen',
             'Im Juli 2026 meldete das Unternehmen eine Series D über 1,505 Milliarden US-Dollar bei 17,5 Milliarden Bewertung und einen annualisierten '
             'Umsatz von über einer Milliarde Dollar. Die Runde führten Atreides Management, Index Ventures und TCV, beteiligt war unter anderem NVIDIA. '
             'Alle Zahlen sind Anbieterangaben.', 'fireworks-series-d'],
            ['Kunden und Abhängigkeiten',
             'Als Kunden nennt Fireworks unter anderem Uber und Shopify. CNBC berichtete im Juli 2026, einst habe mehr als die Hälfte des Umsatzes von '
             'einem einzigen Coding-Startup gestammt; inzwischen sei das diversifiziert. Solche Abhängigkeiten sind für die Bewertung des Geschäfts '
             'wichtig, nicht für die Qualität eines Modells.', 'cnbc-fireworks'],
            ['Der Sicherheitsvorfall vom Oktober 2026',
             'Am 9. November 2026 veröffentlichte Fireworks ein Update zum Vorfall vom Oktober: Angreifer erreichten auch Konto- und '
             'Abrechnungsinformationen, bei einer begrenzten Zahl von Konten zusätzlich Secrets, Datensätze und unvollständige Modellgewichte. Wer die '
             'Plattform nutzt, sollte Schlüssel rotieren und Abrechnungsdaten prüfen.', 'fireworks-incident'],
        ],
        'milestones': [
            ['2022', 'Gegründet von ehemaligen Meta-Ingenieuren.', 'reuters-fireworks'],
            ['16.07.2026', 'Series D über 1,505 Milliarden US-Dollar bei 17,5 Milliarden Bewertung.', 'fireworks-series-d'],
            ['20.10.2026', 'Gespräche über eine neue Runde bei 30 bis 40 Milliarden Bewertung.', 'bi-fireworks-funding'],
        ],
        'offerings': [
            ['Serverless Inference', 'Offene Modelle per API, Abrechnung pro Token, ohne eigene GPUs.', 'fireworks-serverless'],
            ['Fireworks Training', 'Post-Training eigener Modelle auf eigenen Daten.', 'fireworks-about'],
            ['Fireworks Nexus', 'Coding- und Co-Work-Werkzeug auf derselben Plattform.', 'fireworks-about'],
        ],
        'checks': [
            'Modell und Hoster getrennt bewerten: Die Qualität kommt vom Modell, der Hoster liefert Geschwindigkeit, Regionen und Abrechnung.',
            'Preis pro Token mit Cache- und Batch-Regeln prüfen; die Serverless-Modi werden unterschiedlich abgerechnet.',
            'Nach dem Vorfall vom Oktober 2026 API-Schlüssel rotieren und Abrechnungsdaten kontrollieren.',
            'Datenresidenz und Vertragsbedingungen prüfen, bevor eigene Daten oder Modellgewichte hochgeladen werden.',
        ],
        'faq': [
            ['Was ist Fireworks AI?',
             'Ein US-amerikanisches Infrastrukturunternehmen aus San Mateo, das offene Modelle für andere Firmen betreibt: Serverless-Inference per '
             'API, eigenes Training und mehrere Regionen.', 'fireworks-about'],
            ['Wie viel ist Fireworks AI wert?',
             'Nach der Series D im Juli 2026 rund 17,5 Milliarden US-Dollar. Im Oktober 2026 berichtete Business Insider über Gespräche für eine neue '
             'Runde bei 30 bis 40 Milliarden Dollar Bewertung.', 'bi-fireworks-funding'],
            ['Was passierte beim Sicherheitsvorfall 2026?',
             'Nach Unternehmensangaben erreichten Angreifer Konto- und Abrechnungsinformationen, bei einer begrenzten Zahl von Konten auch Secrets, '
             'Datensätze und unvollständige Modellgewichte.', 'fireworks-incident'],
        ],
    },
    'checked': CHECKED,
}

FAQ_PREPEND = {
    'bytedance': ['Was ist ByteDance?',
                  'ByteDance ist ein Technologieunternehmen aus Peking, gegründet im März 2012 von Yiming Zhang und Rubo Liang. Bekannt ist es für '
                  'TikTok und Douyin; die KI-Modelle entwickelt das Team ByteDance Seed (Seed, Seedream, Seedance), vertrieben über Volcengine Ark in '
                  'China und BytePlus ModelArk international.', 'bytedance-about'],
    'google-deepmind': ['Was ist Google DeepMind?',
                        'Google DeepMind ist Googles KI-Forschungseinheit. Sie entstand im April 2023 aus der Zusammenführung von DeepMind (2010) und '
                        'Google Brain (2011). CEO ist Demis Hassabis; die bekanntesten Ergebnisse sind die Gemini-Modelle und AlphaFold.', 'google-merge'],
}


def main():
    with open(PATH, encoding='utf-8') as f:
        d = json.load(f)

    changed = []

    # Quellen
    for key, val in SOURCES.items():
        if d['sources'].get(key) != val:
            d['sources'][key] = val
            changed.append('source:' + key)

    companies = {c['slug']: c for c in d['companies']}

    # Bestehende Porträts schärfen
    for slug, title in SEO_TITLES.items():
        c = companies.get(slug)
        if not c:
            continue
        if c.get('seo_title') != title:
            c['seo_title'] = title
            changed.append(slug + ':seo_title')
        if c.get('checked') != CHECKED:
            c['checked'] = CHECKED
            changed.append(slug + ':checked')

    # z.ai: Rich-Block
    z = companies.get('z-ai')
    if z is not None and z.get('rich') != ZAI_RICH:
        z['rich'] = ZAI_RICH
        extra = {'label': 'Flaggschiff', 'value': 'GLM-5.3, offene Gewichte, 744B Parameter (40B aktiv), 1 Mio. Token Kontext', 'source': 'aws-bedrock-glm53'}
        if extra not in z['facts']:
            z['facts'].append(extra)
            changed.append('z-ai:fact')

    # Google DeepMind: neue Meilensteine
    g = companies.get('google-deepmind')
    if g is not None and g.get('rich'):
        add = [['30.09.2026', 'Gemini 4 Argon angekündigt, am 13.10.2026 für alle verfügbar.', 'google-blog-argon'],
               ['18.11.2026', 'Gemini 4 Neon vorgestellt.', 'google-blog-neon']]
        for m in add:
            if m not in g['rich']['milestones']:
                g['rich']['milestones'].append(m)
                changed.append('deepmind:milestone')

    # ByteDance + DeepMind: FAQ "Was ist ...?"
    for slug, item in FAQ_PREPEND.items():
        c = companies.get(slug)
        if c is not None and c.get('rich') is not None:
            faq = c['rich'].get('faq') or []
            if item[0] not in [q[0] for q in faq]:
                c['rich']['faq'] = [item] + faq
                changed.append(slug + ':faq')

    # Fireworks AI neu
    if 'fireworks-ai' not in companies:
        d['companies'].append(FIREWORKS)
        changed.append('fireworks-ai:new')
    else:
        idx = next(i for i, c in enumerate(d['companies']) if c['slug'] == 'fireworks-ai')
        expected = dict(FIREWORKS)
        expected['seo_title'] = SEO_TITLES['fireworks-ai']
        if d['companies'][idx] != expected:
            d['companies'][idx] = expected
            changed.append('fireworks-ai:update')

    if changed:
        with open(PATH, 'w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
            f.write('\n')
    print('%d Änderungen: %s' % (len(changed), ', '.join(sorted(set(changed))) if changed else 'keine'))


if __name__ == '__main__':
    main()
