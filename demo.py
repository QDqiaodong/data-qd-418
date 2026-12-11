from io import BytesIO
import struct
from bmp import BitmapError, decode

RLE = bytes.fromhex('0201 0000 00020100 000301020100 0001')


def fixture(payload=RLE):
    palette = bytes.fromhex('00000000 ffffff00 00ff0000')
    offset = 54 + len(palette)
    return (struct.pack('<2sIII', b'BM', offset + len(payload), 0, offset)
            + struct.pack('<IiiHHIIiiII', 40, 5, 2, 1, 8, 1, len(payload), 0, 0, 3, 0)
            + palette + payload)


def main():
    mask = decode(BytesIO(fixture()))
    assert mask.rows == (bytes([0, 1, 2, 1, 0]), bytes([1, 1, 0, 0, 0]))
    print('Top and bottom mask rows:', [list(row) for row in mask.rows])
    try:
        decode(BytesIO(fixture(bytes.fromhex('06010001'))))
    except BitmapError as error:
        print('Cross-row run refused:', error)
    else:
        raise AssertionError('cross-row run accepted')


if __name__ == '__main__':
    main()
