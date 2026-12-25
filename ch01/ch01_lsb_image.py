"""فصل اول: پنهان‌نگاری در تصویر با کم‌ارزش‌ترین بیت (LSB).

فقط با کتابخانه‌ی استاندارد. ورودی باید PNG هشت‌بیتیِ RGB یا RGBA باشد.

    python ch01_lsb_image.py demo
    python ch01_lsb_image.py hide cover.png stego.png "پیام محرمانه"
    python ch01_lsb_image.py show stego.png
"""

import struct
import sys
import zlib

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
HEADER_BITS = 32  # طول پیام (بر حسب بایت) پیش از خود پیام ذخیره می‌شود


def write_png(path, width, height, channels, pixels):
    """نوشتن پیکسل‌های خام در یک فایل PNG بدون افت کیفیت."""
    def chunk(kind, data):
        crc = zlib.crc32(kind + data)
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", crc)

    stride = width * channels
    raw = b"".join(b"\0" + bytes(pixels[y * stride:(y + 1) * stride]) for y in range(height))
    color_type = {3: 2, 4: 6}[channels]
    header = struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(PNG_SIGNATURE + chunk(b"IHDR", header)
                + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def read_png(path):
    """خواندن PNG؛ خروجی: (عرض، ارتفاع، تعداد کانال، پیکسل‌ها)."""
    with open(path, "rb") as f:
        data = f.read()
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("این فایل PNG نیست")
    pos, idat = 8, b""
    while pos < len(data):
        length, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            width, height, depth, color, _, _, interlace = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            idat += body
        pos += length + 12
    if depth != 8 or color not in (2, 6) or interlace:
        raise ValueError("فقط PNG هشت‌بیتی RGB یا RGBA و بدون interlace پشتیبانی می‌شود")

    channels = 3 if color == 2 else 4
    stride = width * channels
    raw = zlib.decompress(idat)
    pixels, previous = bytearray(), bytearray(stride)
    for y in range(height):
        start = y * (stride + 1)
        mode, row = raw[start], bytearray(raw[start + 1:start + 1 + stride])
        for x in range(stride):
            left = row[x - channels] if x >= channels else 0
            up = previous[x]
            corner = previous[x - channels] if x >= channels else 0
            predictor = (0, left, up, (left + up) // 2, _paeth(left, up, corner))[mode]
            row[x] = (row[x] + predictor) & 0xFF
        pixels += row
        previous = row
    return width, height, channels, pixels


def _color_positions(channels, size):
    """جای بایت‌های R و G و B؛ کانال شفافیت دست نمی‌خورد."""
    return (i for i in range(size) if channels == 3 or i % 4 != 3)


def hide_in_pixels(pixels, channels, message):
    """پنهان کردن پیام در کم‌ارزش‌ترین بیت بایت‌های رنگ."""
    payload = message.encode("utf-8")
    payload = struct.pack(">I", len(payload)) + payload
    bits = [(byte >> shift) & 1 for byte in payload for shift in range(7, -1, -1)]
    positions = list(_color_positions(channels, len(pixels)))
    if len(bits) > len(positions):
        raise ValueError(f"پیام جا نمی‌شود: {len(bits)} بیت لازم است و {len(positions)} بیت جا هست")
    result = bytearray(pixels)
    for position, bit in zip(positions, bits):
        result[position] = (result[position] & 0xFE) | bit
    return result


def extract_from_pixels(pixels, channels):
    """بیرون کشیدن پیام پنهان از پیکسل‌ها."""
    bits = [pixels[i] & 1 for i in _color_positions(channels, len(pixels))]

    def to_bytes(chunk):
        return bytes(int("".join(map(str, chunk[i:i + 8])), 2) for i in range(0, len(chunk), 8))

    length = struct.unpack(">I", to_bytes(bits[:HEADER_BITS]))[0]
    end = HEADER_BITS + length * 8
    if end > len(bits):
        raise ValueError("در این تصویر پیامی پیدا نشد")
    return to_bytes(bits[HEADER_BITS:end]).decode("utf-8")


def demo():
    # بایت نمونه‌ی کتاب: 10110110 (182) با بیت 1 می‌شود 10110111 (183)
    print(f"بایت نمونه‌ی کتاب: 182 -> {(182 & 0xFE) | 1}")
    width, height = 160, 100
    cover = bytearray()
    for y in range(height):
        for x in range(width):
            cover += bytes((x * 255 // width, y * 255 // height, 140))
    secret = "حمله فردا در غروب"
    stego = hide_in_pixels(cover, 3, secret)
    changes = [abs(a - b) for a, b in zip(cover, stego)]
    print(f"بایت‌های تغییرکرده: {sum(c > 0 for c in changes)} از {len(cover)}")
    print(f"بیشترین تغییر در یک بایت: {max(changes)}")
    print(f"پیام استخراج‌شده: {extract_from_pixels(stego, 3)}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["hide"] and len(args) == 4:
        w, h, ch, px = read_png(args[1])
        write_png(args[2], w, h, ch, hide_in_pixels(px, ch, args[3]))
        print(f"پیام در {args[2]} پنهان شد")
    elif args[:1] == ["show"] and len(args) == 2:
        _, _, ch, px = read_png(args[1])
        print(extract_from_pixels(px, ch))
    elif args in ([], ["demo"]):
        demo()
    else:
        sys.exit(__doc__)
