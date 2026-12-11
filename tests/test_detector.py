import unittest
from detector import levenshtein, normalize_domain, analyze_domain

class DetectorTests(unittest.TestCase):
    def test_edit_distance(self):
        self.assertEqual(levenshtein("paypal", "paypaI"), 1)

    def test_url_normalization(self):
        ascii_domain, _ = normalize_domain("https://www.example.com/login")
        self.assertEqual(ascii_domain, "www.example.com")

    def test_typo_match(self):
        result = analyze_domain("paypaI.com")
        self.assertTrue(any(item["brand"] == "paypal" for item in result["findings"]))

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            normalize_domain("")

    def test_risk_indicator_is_returned(self):
        result = analyze_domain("paypaI.com")
        self.assertGreaterEqual(result["risk_score"], 0)
        self.assertLessEqual(result["risk_score"], 100)
        self.assertIn(result["risk_level"], ["High", "Medium", "Low", "No match"])

if __name__ == "__main__":
    unittest.main()
