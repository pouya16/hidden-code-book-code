# فصل نهم: پیاده‌سازی تبادل کلید دیفی-هلمن، الگوریتم RSA و امضای دیجیتال
# مخزن رسمی کتاب در گیت‌هاب: github.com/pouya16/hidden-code-book-code/tree/main/ch09

def diffie_hellman_simulation():
    """
    ۱. شبیه‌سازی تبادل کلید دیفی-هلمن بین آرمان و تارا در حضور شنودگر (بهنام)
    """
    print("=== ۱. پروتکل تبادل کلید دیفی-هلمن (معجون رنگ‌های ریاضی) ===")
    # اعداد عمومی که همه (حتی بهنام) آن‌ها را روی شبکه می‌بینند:
    p = 23  # عدد اول عمومی (رنگ زرد)
    g = 5   # پایه عمومی

    # کلیدهای خصوصی که هرگز روی شبکه فرستاده نمی‌شوند:
    arman_secret_a = 4   # عدد مخفی آرمان
    tara_secret_b = 3    # عدد مخفی تارا

    # محاسبه مقادیر عمومی و ارسال روی خط شنودشده:
    arman_public_A = pow(g, arman_secret_a, p) # (5^4) mod 23 = 4
    tara_public_B = pow(g, tara_secret_b, p)   # (5^3) mod 23 = 10

    print(f"مقادیر آشکار روی خط (که بهنام می‌بیند): p={p}, g={g}, A={arman_public_A}, B={tara_public_B}")

    # محاسبه کلید مشترک در هر دو طرف بدون ارسال آن:
    arman_shared_key = pow(tara_public_B, arman_secret_a, p) # (10^4) mod 23 = 18
    tara_shared_key = pow(arman_public_A, tara_secret_b, p)  # (4^3) mod 23 = 18

    print(f"کلید مشترک ساخته شده در ذهن آرمان: {arman_shared_key}")
    print(f"کلید مشترک ساخته شده در کپسول تارا: {tara_shared_key}\n")


def extended_gcd(a: int, b: int) -> tuple:
    """الگوریتم اقلیدسی تعمیم‌یافته برای یافتن معکوس ضربی در RSA"""
    if a == 0:
        return b, 0, 1
    gcd, x1, y1 = extended_gcd(b % a, a)
    x = y1 - (b // a) * x1
    y = x1
    return gcd, x, y

def mod_inverse(e: int, phi: int) -> int:
    """پیدا کردن کلید خصوصی d به طوری که (d * e) % phi == 1"""
    gcd, x, _ = extended_gcd(e, phi)
    if gcd != 1:
        raise ValueError("معکوس ضربی وجود ندارد!")
    return x % phi

def rsa_full_scenario():
    """
    ۲. پیاده‌سازی کامل RSA: شکستن مدول با داشتن عدد اول خاطره (p=61)،
    بازگشایی پیام پریسا و ارسال فرمان امضاشده برای نجات تارا!
    """
    print("=== ۲. الگوریتم کلید عمومی RSA و امضای دیجیتال ===")
    # اطلاعات عمومی موجود روی قطعه بلورین:
    n = 3233
    e = 17
    cipher_from_parisa = [325, 1859, 28, 28] # چهار کاراکتر رمزشده توسط پریسا

    # آرمان عدد اول اول (p = 61) را از خاطره تولد تارا به یاد می‌آورد!
    p = 61
    # یافتن عدد اول دوم (q) با یک تقسیم ساده:
    q = n // p  # 3233 / 61 = 53

    # محاسبه تابع فی اویلر: phi(n) = (p - 1) * (q - 1)
    phi_n = (p - 1) * (q - 1)  # 60 * 52 = 3120

    # استخراج کلید خصوصی گمشده پریسا (d):
    d = mod_inverse(e, phi_n)  # d = 2753

    print(f"عوامل اول کشف‌شده: p = {p}, q = {q}")
    print(f"کلید عمومی (Public Key):  (e={e}, n={n})")
    print(f"کلید خصوصی (Private Key): (d={d}, n={n})")

    # الف) رمزگشایی پیام پریسا با فرمول: M = (C ^ d) mod n
    decrypted_chars = [chr(pow(c, d, n)) for c in cipher_from_parisa]
    secret_word = "".join(decrypted_chars)
    print(f"\nپیام رمزگشایی‌شده پریسا با کلید خصوصی: [{secret_word}]")

    # ب) ایجاد امضای دیجیتال توسط آرمان روی کد ترخیص (مثلاً کد عددی 1001):
    # امضا با کلید خصوصی انجام می‌شود: S = (Message ^ d) mod n
    release_code = 1001
    digital_signature = pow(release_code, d, n)
    print(f"\nکد ترخیص تارا: {release_code}")
    print(f"امضای دیجیتال تولیدشده با کلید خصوصی (S): {digital_signature}")

    # ج) تأیید امضا توسط کپسول تارا فقط با استفاده از کلید عمومی (e):
    # تأیید: Verified_M = (S ^ e) mod n
    verified_code = pow(digital_signature, e, n)
    print(f"کد استخراج‌شده از امضا در کپسول تارا با کلید عمومی: {verified_code}")
    if verified_code == release_code:
        print("--> [اصالت امضا تأیید شد! گیره‌های نخاعی کپسول آزاد شدند!]")

# اجرای سناریوی داستانی فصل نهم:
if __name__ == "__main__":
    diffie_hellman_simulation()
    rsa_full_scenario()
