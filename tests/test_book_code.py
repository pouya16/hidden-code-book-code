"""آزمون کدهای کتاب:  python -m unittest discover -s tests"""

import contextlib
import io
import os
import random
import runpy
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = sorted(ROOT.glob("ch*/ch*.py"))
for folder in {script.parent for script in SCRIPTS}:
    sys.path.insert(0, str(folder))

import ch01_lsb_image as lsb
import ch01_steganography as steg
import ch02_scytale as scytale
import ch03_caesar as caesar
import ch05_vigenere as vigenere
import ch07_enigma as enigma
import ch08_feistel as feistel
import ch09_public_key as rsa


def run_story(name):
    """اجرای کامل یک فصل و برگرداندن هر چه چاپ می‌کند."""
    out = io.StringIO()
    path = str(ROOT / name[:4] / f"{name}.py")
    with contextlib.redirect_stdout(out), mock.patch.object(sys, "argv", [path]):
        runpy.run_path(path, run_name="__main__")
    return out.getvalue()


class StoryOutputs(unittest.TestCase):
    """هر فصل باید همان پیامی را نشان بدهد که داستان می‌گوید."""

    def check(self, name, *expected):
        output = run_story(name)
        for text in expected:
            self.assertIn(text, output)

    def test_ch01(self):
        self.check("ch01_steganography", "حمله فردا در غروب")
        self.check("ch01_lsb_image", "182 -> 183", "حمله فردا در غروب")

    def test_ch02(self):
        self.check("ch02_scytale", "[قطر استوانه = 04] -> I_ALWAYS_LOVED_HER_MORE_")

    def test_ch03(self):
        self.check("ch03_caesar", "HE TOOK THE GIRL", "THIS IS A TEST")

    def test_ch04(self):
        self.check("ch04_frequency", "THE GIRL IS IN THE NORTH DOME.",
                   "SHE IS THE HEART OF THE SYSTEM.", "FIND THE HIDDEN WALL IN SECTOR NINE.")

    def test_ch05(self):
        self.check("ch05_vigenere", "BREAK OF DAWN CUT LINE FOUR", "EYVSVEEYVSVE")

    def test_ch06(self):
        self.check("ch06_kasiski", "[SHADOW]", "مطابق متن اصلی پروتکل: True")

    def test_ch07(self):
        self.check("ch07_enigma", "[SKY]", "[CORTEXSTABLEUNLOCKTHEDOME]")

    def test_ch08(self):
        self.check("ch08_feistel", "[SHUT_OFF]")

    def test_ch09(self):
        self.check("ch09_public_key", "[FREE]", "اصالت امضا تأیید شد")

    def test_ch10(self):
        self.check("ch10_blockchain", "تأیید قطعی", "[هشدار جعل!] اسناد در بلوک شماره 1")

    def test_ch11(self):
        random.seed(11)
        self.check("ch11_bb84", "هشدار کوانتومی", "(QBER): 0.00%")


class Properties(unittest.TestCase):
    def test_hidden_text_survives_zwnj_in_cover(self):
        stego = steg.hide_message("کتاب‌های نیم‌فاصله‌دار", "راز ۱۲ abc")
        self.assertEqual(steg.extract_message(stego), "راز ۱۲ abc")

    def test_png_round_trip(self):
        rng = random.Random(1)
        for channels in (3, 4):
            pixels = bytearray(rng.randbytes(20 * 15 * channels))
            stego = lsb.hide_in_pixels(pixels, channels, "سلام LSB")
            with tempfile.TemporaryDirectory() as folder:
                path = os.path.join(folder, "x.png")
                lsb.write_png(path, 20, 15, channels, stego)
                w, h, c, back = lsb.read_png(path)
            self.assertEqual((w, h, c, back), (20, 15, channels, stego))
            self.assertEqual(lsb.extract_from_pixels(back, c), "سلام LSB")
        with self.assertRaises(ValueError):
            lsb.hide_in_pixels(bytearray(30), 3, "خیلی بلند")

    def test_png_reader_supports_every_filter(self):
        """برنامه‌های دیگر سطرهای PNG را با پنج فیلتر مختلف ذخیره می‌کنند."""
        rng = random.Random(2)
        w, h, stride = 7, 10, 21
        rows = [rng.randbytes(stride) for _ in range(h)]
        raw, up = b"", bytes(stride)
        for y, row in enumerate(rows):
            mode, line = y % 5, bytearray([y % 5])
            for x in range(stride):
                a = row[x - 3] if x >= 3 else 0
                b = up[x]
                c = up[x - 3] if x >= 3 else 0
                p = a + b - c
                nearest = min((abs(p - a), 0, a), (abs(p - b), 1, b), (abs(p - c), 2, c))[2]
                line.append((row[x] - (0, a, b, (a + b) // 2, nearest)[mode]) & 0xFF)
            raw, up = raw + bytes(line), row

        def chunk(kind, data):
            return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "filters.png")
            Path(path).write_bytes(
                lsb.PNG_SIGNATURE + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
            self.assertEqual(bytes(lsb.read_png(path)[3]), b"".join(rows))

    def test_round_trips(self):
        text = "ATTACK AT DAWN, Agent 7!"
        for d in range(2, 9):
            self.assertEqual(
                scytale.decrypt_scytale(scytale.encrypt_scytale(text, d), d).rstrip("_"), text)
        for k in range(26):
            self.assertEqual(caesar.caesar_decrypt(caesar.caesar_encrypt(text, k), k), text)
        cipher = vigenere.vigenere_process(text, "AURORA")
        self.assertEqual(vigenere.vigenere_process(cipher, "AURORA", "decrypt"), text)

    def test_enigma_never_maps_letter_to_itself(self):
        text = "ABCDEFGHIJKLMNOPQRSTUVWXYZ" * 20
        cipher = enigma.EnigmaMachine("QEV").process_text(text)
        self.assertTrue(all(a != b for a, b in zip(text, cipher)))
        self.assertEqual(enigma.EnigmaMachine("QEV").process_text(cipher), text)

    def test_feistel_inverts_and_avalanches(self):
        rng = random.Random(8)
        keys = [0x1A2B3C4D + i * 0x11111111 for i in range(16)]
        changed = 0
        for _ in range(500):
            block = [rng.randrange(256) for _ in range(8)]
            flipped = block[:]
            bit = rng.randrange(64)
            flipped[bit // 8] ^= 1 << (bit % 8)
            cipher = feistel.feistel_cipher_64bit(block, keys)
            self.assertEqual(feistel.feistel_cipher_64bit(cipher, keys, decrypt=True), block)
            changed += feistel.count_differing_bits(
                cipher, feistel.feistel_cipher_64bit(flipped, keys))
        self.assertAlmostEqual(changed / 500, 32, delta=2)  # حدود نیمی از ۶۴ بیت

    def test_rsa_key(self):
        self.assertEqual(rsa.mod_inverse(17, 3120), 2753)
        self.assertEqual([pow(ord(c), 17, 3233) for c in "FREE"], [325, 1859, 28, 28])


if __name__ == "__main__":
    unittest.main()
