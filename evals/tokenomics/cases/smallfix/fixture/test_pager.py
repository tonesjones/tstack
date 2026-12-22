import unittest

from pager import page_count


class T(unittest.TestCase):
    def test_partial(self):
        self.assertEqual(page_count(45, 10), 5)

    def test_exact(self):
        self.assertEqual(page_count(40, 10), 4)
