import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from articles import ORG
from iw_entity import AUTHOR_URL, LISTING_URL, ORG_ID, PERSON_ID, homepage_schema, organization


class OrganizationSchemaTests(unittest.TestCase):
    def test_magazine_and_founder_have_distinct_ids(self):
        root, website = homepage_schema('editor@example.org')
        self.assertEqual(root['@id'], ORG_ID)
        self.assertEqual(website['publisher'], {'@id': ORG_ID})
        self.assertEqual(root['email'], 'editor@example.org')
        self.assertEqual(root['founder']['@id'], PERSON_ID)
        self.assertNotEqual(root['founder']['@id'], root['@id'])
        self.assertEqual(root['founder']['url'], AUTHOR_URL)

    def test_same_as_names_only_verified_pages_about_the_magazine(self):
        root, _ = homepage_schema('editor@example.org')
        self.assertEqual(root['sameAs'], [LISTING_URL])
        # The founder's profiles describe a different entity.
        self.assertNotIn('https://x.com/philppplik', root['sameAs'])
        self.assertNotIn(AUTHOR_URL, root['sameAs'])

    def test_policy_pages_are_absolute_site_urls(self):
        root, _ = homepage_schema('editor@example.org')
        for key in ('masthead', 'publishingPrinciples', 'correctionsPolicy', 'ethicsPolicy',
                    'actionableFeedbackPolicy', 'ownershipFundingInfo',
                    'missionCoveragePrioritiesPolicy'):
            self.assertTrue(root[key].startswith('https://intelligenz-welt.de/'), key)

    def test_articles_publish_under_same_entity_without_personal_aliases(self):
        self.assertEqual(ORG, organization())
        self.assertEqual(ORG['@id'], homepage_schema('editor@example.org')[0]['@id'])
        self.assertNotIn('email', ORG)


if __name__ == '__main__':
    unittest.main()
