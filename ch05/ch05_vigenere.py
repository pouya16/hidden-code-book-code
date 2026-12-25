# فصل پنجم: پیاده‌سازی کامل رمز چندالفبایی ویژنر (Vigenère Cipher)
# مخزن رسمی کتاب در گیت‌هاب: github.com/pouya16/hidden-code-book-code/tree/main/ch05

def vigenere_process(text: str, key: str, mode: str = 'encrypt') -> str:
    """
    رمزگذاری یا رمزگشایی متن به روش چندالفبایی ویژنر.
    mode: 'encrypt' برای رمزگذاری (جمع پیمانه‌ای) و 'decrypt' برای رمزگشایی (تفریق پیمانه‌ای)
    """
    result = []
    # تبدیل کلید به حروف بزرگ برای محاسبه یکنواخت شیفت‌ها (A=0 تا Z=25)
    key = key.upper()
    key_length = len(key)
    key_index = 0

    for char in text:
        if char.isalpha():
            # تشخیص بزرگ یا کوچک بودن حرف متن
            base = ord('A') if char.isupper() else ord('a')
            text_val = ord(char) - base

            # پیدا کردن مقدار شیفت از روی حرف فعلیِ کلمه کلید
            key_char = key[key_index % key_length]
            key_shift = ord(key_char) - ord('A')

            # اگر در حالت رمزگشایی هستیم، جهت شیفت معکوس (منفی) می‌شود
            if mode == 'decrypt':
                key_shift = -key_shift

            # اعمال فرمول ویژنر در پیمانه ۲۶
            processed_val = (text_val + key_shift) % 26
            result.append(chr(base + processed_val))

            # تنها زمانی که یک حرف الفبا پردازش شد، به سراغ حرف بعدیِ کلید می‌رویم
            key_index += 1
        elif char == '_':
            result.append(' ')
        else:
            # علائم نگارشی و فاصله‌ها بدون تغییر منتقل می‌شوند
            result.append(char)

    return "".join(result)

def show_frequency_flattening(plaintext: str, key: str):
    """
    نمایش اینکه چگونه رمز ویژنر یک حرف تکراری را به حروف مختلف تبدیل می‌کند
    """
    cipher = vigenere_process(plaintext, key, mode='encrypt')
    print(f"متن اصلی:   {plaintext}")
    print(f"کلمه کلید:  {key}")
    print(f"متن رمزشده: {cipher}\n")

# اجرای سناریوی داستانی فصل پنجم:
if __name__ == "__main__":
    print("=== ۱. آزمایش شکستن تحلیل بسامد (تکرار حرف E) ===")
    # متنی که فقط از حرف E تشکیل شده است:
    show_frequency_flattening("EEEEEEEEEEEE", "AURORA")

    print("=== ۲. بازگشایی پیام لایه پنجم پریسا در آزمایشگاه آرمان ===")
    parisa_vigenere_cipher = "BLVOB_OF_XRKE_CUN_CWEE_FILF"
    remembered_key = "AURORA"

    decrypted_command = vigenere_process(
        parisa_vigenere_cipher, 
        remembered_key, 
        mode='decrypt'
    )

    print(f"پیام رمزشده روی فلز: {parisa_vigenere_cipher}")
    print(f"کلید بازیابی‌شده از خاطره کاشان: {remembered_key}")
    print(f"دستور نهایی آشکارشده: {decrypted_command}")
