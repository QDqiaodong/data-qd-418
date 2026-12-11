# RLE8 bitmap mask intake

`bmp.decode()` reads bottom-up Windows BMP RLE8 masks with a 40-byte DIB header and an explicit palette. It interprets encoded runs, absolute runs, row and image terminators and deltas. Omitted pixels have palette index zero. The result contains RGB palette entries and top-down byte rows of indices. The strict profile requires zero absolute padding, exact sizes and no extension fields or gap before pixel data. The image budget is one million pixels.

Python 3.11 standard library. The synthetic demo produces top row `[0,1,2,1,0]` and bottom row `[1,1,0,0,0]`, then refuses a run that crosses a row boundary.

```sh
python3 -B -m unittest -v
python3 -B demo.py
```
