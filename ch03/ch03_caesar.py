# فصل سوم: پیاده‌سازی کامل رمز سزار (Caesar Cipher) و حمله Brute-Force
# مخزن رسمی کتاب در گیت‌هاب: github.com/pouya16/hidden-code-book-code/tree/main/ch03

def caesar_encrypt(plaintext: str, shift: int) -> str:
    """
    رمزگذاری متن با انتقال هر حرف به اندازه shift گام به جلو در الفبا.
    """
    ciphertext = []
    # اطمینان از اینکه مقدار شیفت همیشه بین 0 تا 25 قرار دارد
    shift = shift % 26

    for char in plaintext:
        if char.isalpha():
            # تشخیص حروف بزرگ یا کوچک برای حفظ ساختار متن
            base = ord('A') if char.isupper() else ord('a')
            # فرمول: C = (P + k) mod 26
            shifted_code = (ord(char) - base + shift) % 26 + base
            ciphertext.append(chr(shifted_code))
        else:
            # فاصله‌ها، اعداد و علائم نگارشی بدون تغییر منتقل می‌شوند
            ciphertext.append(char)

    return "".join(ciphertext)

def caesar_decrypt(ciphertext: str, shift: int) -> str:
    """
    رمزگشایی متن با برگرداندن حروف به اندازه shift گام به عقب.
    """
    # رمزگشایی دقیقاً همان رمزگذاری با شیفت منفی است!
    return caesar_encrypt(ciphertext, -shift)

def break_caesar_brute_force(ciphertext: str):
    """
    شکستن رمز سزار بدون داشتن کلید از طریق آزمودن تمام ۲۵ حالت ممکن
    """
    print("--- شروع حمله جستجوی فراگیر (Brute-Force) روی تمام کلیدها ---")
    for key in range(1, 26):
        attempt = caesar_decrypt(ciphertext, key)
        print(f"کلید شیفت {key:02d} به عقب -> {attempt}")

# اجرای سناریوی داستانی فصل سوم:
if __name__ == "__main__":
    # پیامی که پریسا در لایه سوم قطعه فلز برای آرمان جا گذاشته بود:
    parisa_cipher = "KH WRRN WKH JLUO"

    print("=== بازگشایی پیام پریسا با کلید کلاسیک سزار (Key = 3) ===")
    secret_truth = caesar_decrypt(parisa_cipher, 3)
    print(f"متن رمزشده: {parisa_cipher}")
    print(f"حقیقت آشکارشده: {secret_truth}\n")

    # آزمایش شکستن یک پیام ناشناس دیگر بدون داشتن کلید:
    unknown_intercept = "YMNX NX F YJXY"
    break_caesar_brute_force(unknown_intercept)
