from django.test import TestCase

class CIDemoTest(TestCase):
    def test_demo_is_ok(self):
        self.assertEqual(1 + 1, 2)

