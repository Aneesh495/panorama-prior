import unittest

from panorama.ocr import summarize


class Text(unittest.TestCase):
    def test_confidence(self):
        head = "level\tconf\ttext\n"
        low = summarize(head + "5\t12\tMain\n")
        medium = summarize(head + "5\t50\tMain\n")
        high = summarize(head + "5\t95\tMain\n")
        self.assertEqual(low.sum(), 0)
        self.assertGreater(high[0], medium[0])
        self.assertEqual(high.shape, (36,))
