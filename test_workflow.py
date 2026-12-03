import unittest

from workflow import Quote, review_acceptance


class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.current = Quote(2, 125000)

    def test_old_revision_with_same_price_is_held(self):
        self.assertEqual(review_acceptance(self.current, Quote(1, 125000)), "Hold for office review")

    def test_current_revision_with_changed_price_is_held(self):
        self.assertEqual(review_acceptance(self.current, Quote(2, 110000)), "Hold for office review")

    def test_matching_acceptance_can_proceed(self):
        self.assertEqual(review_acceptance(self.current, self.current), "Ready to book")
