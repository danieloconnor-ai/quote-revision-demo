import json
from pathlib import Path
import unittest

from workflow import Quote, review_acceptance


class AcceptanceTests(unittest.TestCase):
    def test_shared_decisions_and_repeat(self):
        for case in json.loads(Path(__file__).with_name("quote_cases.json").read_text()):
            with self.subTest(case=case["name"]):
                quotes = [Quote(case[key]["revision"], case[key]["pence"])
                          for key in ("current", "submitted")]
                for _ in range(2):
                    self.assertEqual(review_acceptance(*quotes), case["expected"])
