# فصل دوم: پیاده‌سازی رمز جایگشتی اسکیتل و شکستنِ خودکار آن
# مخزن رسمی کتاب در گیت‌هاب: github.com/pouya16/hidden-code-book-code/tree/main/ch02

import math

def encrypt_scytale(plaintext: str, diameter: int) -> str:
    """
    رمزگذاری متن به روش اسکیتل اسپارتی.
    diameter: قطر استوانه (تعداد سطرهایی که دور چوب جا می‌شوند)
    """
    # محاسبه تعداد ستون‌های مورد نیاز بر اساس طول متن و قطر چوب
    num_cols = math.ceil(len(plaintext) / diameter)

    # پر کردن خانه‌های خالی انتهای جدول با کاراکتر '_' تا مستطیل کامل شود
    padded_text = plaintext.ljust(num_cols * diameter, '_')

    ciphertext = []
    # خواندن جدول به صورت ستونی (شبیه‌سازی باز شدن تسمه چرمی)
    for col in range(num_cols):
        for row in range(diameter):
            index = row * num_cols + col
            ciphertext.append(padded_text[index])

    return "".join(ciphertext)

def decrypt_scytale(ciphertext: str, diameter: int) -> str:
    """
    رمزگشایی متن با پیچیدن دوباره آن به دور استوانه‌ای با قطر مشخص.
    """
    num_cols = math.ceil(len(ciphertext) / diameter)
    decrypted = [''] * len(ciphertext)

    index = 0
    for col in range(num_cols):
        for row in range(diameter):
            pos = row * num_cols + col
            if pos < len(ciphertext):
                decrypted[pos] = ciphertext[index]
                index += 1

    return "".join(decrypted)

def brute_force_scytale(ciphertext: str):
    """
    شکستن رمز اسکیتل بدون داشتن کلید (آزمودن تمام قطرهای ممکن)
    """
    print(f"در حال تحلیل پیام رمزشده به طول {len(ciphertext)} کاراکتر...\n")
    for candidate_diameter in range(2, len(ciphertext)):
        # تنها قطرهایی را بررسی می‌کنیم که طول متن بر آن‌ها بخش‌پذیر است
        if len(ciphertext) % candidate_diameter == 0:
            attempt = decrypt_scytale(ciphertext, candidate_diameter)
            print(f"[قطر استوانه = {candidate_diameter:02d}] -> {attempt}")

# اجرای سناریوی داستانی فصل دوم:
if __name__ == "__main__":
    # پیامی که روی قطعه فلز سیاه در آزمایشگاه آرمان ظاهر شد:
    mystery_cipher = "IYE__SDMA__OLLHRWOEEAVR_"

    print("--- شروع عملیات شکستن قفل لایه دوم ---")
    brute_force_scytale(mystery_cipher)
