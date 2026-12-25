# کدهای کتاب The Hidden Code

کد پایتون هر ۱۱ فصل کتاب *The Hidden Code: The Story, Science, and Secrets of Cryptography*.

همه‌ی کدها فقط به پایتون ۳٫۹ یا بالاتر نیاز دارند و هیچ کتابخانه‌ی دیگری لازم نیست.

| فصل | فایل | موضوع | پیامی که باز می‌شود |
|---|---|---|---|
| ۱ | [ch01_steganography.py](ch01/ch01_steganography.py) | پنهان‌نگاری با نویسه‌های نامرئی | حمله فردا در غروب |
| ۱ | [ch01_lsb_image.py](ch01/ch01_lsb_image.py) | پنهان‌نگاری در تصویر PNG با LSB | |
| ۲ | [ch02_scytale.py](ch02/ch02_scytale.py) | رمز جایگشتی اسکیتل | `I_ALWAYS_LOVED_HER_MORE_` |
| ۳ | [ch03_caesar.py](ch03/ch03_caesar.py) | رمز سزار و جستجوی فراگیر | `HE TOOK THE GIRL` |
| ۴ | [ch04_frequency.py](ch04/ch04_frequency.py) | تحلیل بسامد کِندی | `THE GIRL IS IN THE NORTH DOME.` |
| ۵ | [ch05_vigenere.py](ch05/ch05_vigenere.py) | رمز ویژنر | `BREAK OF DAWN CUT LINE FOUR` |
| ۶ | [ch06_kasiski.py](ch06/ch06_kasiski.py) | شکستن ویژنر با کازیسکی | کلید `SHADOW` |
| ۷ | [ch07_enigma.py](ch07/ch07_enigma.py) | انیگما و بمب تورینگ | کلید `SKY` |
| ۸ | [ch08_feistel.py](ch08/ch08_feistel.py) | شبکه‌ی فیستل و XOR | `SHUT_OFF` |
| ۹ | [ch09_public_key.py](ch09/ch09_public_key.py) | دیفی-هلمن، RSA و امضا | `FREE` |
| ۱۰ | [ch10_blockchain.py](ch10/ch10_blockchain.py) | درخت مرکل و بلاکچین | |
| ۱۱ | [ch11_bb84.py](ch11/ch11_bb84.py) | پروتکل کوانتومی BB84 | |

## اجرا

```
python ch03/ch03_caesar.py
```

پنهان کردن پیام در یک تصویر PNG و بیرون آوردن آن:

```
python ch01/ch01_lsb_image.py hide cover.png stego.png "پیام محرمانه"
python ch01/ch01_lsb_image.py show stego.png
```

اگر در ویندوز هنگام ریختن خروجی در فایل خطای `UnicodeEncodeError` دیدید، پیش از اجرا `$env:PYTHONUTF8=1` را بزنید.

## آزمون

```
python -m unittest discover -s tests
```

آزمون‌ها هر ۱۱ فصل را اجرا می‌کنند و بررسی می‌کنند که همان پیام داستان باز شود.

## تفاوت با متن چاپی

کد شش فصل با متن کتاب فرق دارد، چون نسخه‌ی چاپی اجرا نمی‌شد یا به پیام داستان نمی‌رسید.
فهرست تغییرها در [ERRATA.md](ERRATA.md) است. برچسب `as-printed` هم کد کتاب را عیناً دارد:

```
git diff as-printed -- ch01/ch01_steganography.py ch02 ch05 ch06 ch08 ch09
```

**این کدها آموزشی‌اند.** از هیچ‌کدام برای محافظت از اطلاعات واقعی استفاده نکنید.
