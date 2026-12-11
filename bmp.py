"""Decode bottom-up BMP RLE8 masks with bounded rows and palette references."""
from dataclasses import dataclass
import struct


class BitmapError(ValueError):
    pass


def exact(source, size):
    raw = source.read(size)
    if len(raw) != size:
        raise BitmapError('truncated BMP')
    return raw


@dataclass(frozen=True)
class Bitmap:
    palette: tuple
    rows: tuple


def decode(source):
    magic, size, reserved, start = struct.unpack('<2sIII', exact(source, 14))
    dib, width, height, planes, depth, compression, data_size, _, _, colors, _ = struct.unpack(
        '<IiiHHIIiiII', exact(source, 40))
    colors = colors or 256
    if (magic != b'BM' or reserved or dib != 40 or (planes, depth, compression) != (1, 8, 1)
            or not 1 <= width <= 4096 or not 1 <= height <= 4096 or width * height > 1 << 20
            or not 1 <= colors <= 256 or start != 54 + colors * 4 or not 2 <= data_size <= 4 << 20
            or size != start + data_size):
        raise BitmapError('unsupported BMP RLE8 header or budget')
    palette = tuple((r, g, b) for b, g, r, _ in struct.iter_unpack('4B', exact(source, colors * 4)))
    payload = exact(source, data_size)
    if source.read(1):
        raise BitmapError('data after declared BMP size')
    rows = [bytearray(width) for _ in range(height)]
    x = y = pos = 0

    def take(count):
        nonlocal pos
        if pos + count > len(payload):
            raise BitmapError('truncated RLE command')
        result = payload[pos:pos + count]
        pos += count
        return result

    while pos < len(payload):
        count, code = take(2)
        if count == 0 and code == 1:
            if pos != len(payload):
                raise BitmapError('bytes after RLE end marker')
            return Bitmap(palette, tuple(bytes(row) for row in reversed(rows)))
        if y == height:
            raise BitmapError('RLE command after final row')
        if count == 0 and code == 0:
            x, y = 0, y + 1
            continue
        if count == 0 and code == 2:
            dx, dy = take(2)
            x, y = x + dx, y + dy
            if x > width or y >= height:
                raise BitmapError('RLE delta outside canvas')
            continue
        if count:
            data = bytes([code]) * count
        else:
            data = take(code)
            if code % 2 and take(1) != b'\0':
                raise BitmapError('nonzero absolute RLE pad')
        if x + len(data) > width or any(value >= colors for value in data):
            raise BitmapError('RLE run outside row or palette')
        rows[y][x:x + len(data)] = data
        x += len(data)
    raise BitmapError('missing RLE end marker')
