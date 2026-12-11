from io import BytesIO
import unittest
from bmp import BitmapError, decode
from demo import RLE, fixture, main


class BitmapTests(unittest.TestCase):
    def test_delta_absolute_and_encoded_modes(self):
        main()

    def test_invalid_palette_and_truncated_absolute(self):
        for payload in (bytes.fromhex('01030001'), bytes.fromhex('00030102'), RLE[:-2]):
            with self.assertRaises(BitmapError):
                decode(BytesIO(fixture(payload)))

    def test_padding_and_canvas_bounds(self):
        for payload in (bytes.fromhex('0003010201ff0001'), bytes.fromhex('000206000001')):
            with self.assertRaises(BitmapError):
                decode(BytesIO(fixture(payload)))
