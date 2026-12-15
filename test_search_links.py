import unittest
from urllib.parse import parse_qs, urlparse

from naukri import ROLES, search_links


class SearchLinkTests(unittest.TestCase):
    def test_each_role_has_india_and_remote_full_time_entry_level_links(self):
        for role in ROLES:
            with self.subTest(role=role):
                links = search_links(role)
                self.assertEqual([label for label, _ in links], ["India", "Remote-focused"])
                for _, url in links:
                    parsed = urlparse(url)
                    query = parse_qs(parsed.query)
                    self.assertEqual(parsed.scheme, "https")
                    self.assertEqual(parsed.hostname, "www.naukri.com")
                    self.assertIn("-jobs-in-india", parsed.path)
                    self.assertEqual(query["experience"], ["0"])
                    self.assertEqual(query["jobType"], ["fulltime"])
                self.assertEqual(parse_qs(urlparse(links[0][1]).query)["k"], [role])
                self.assertIn("remote", parse_qs(urlparse(links[1][1]).query)["k"][0].lower())

    def test_unknown_role_is_rejected(self):
        with self.assertRaises(ValueError):
            search_links("Astronaut")


if __name__ == "__main__":
    unittest.main()
