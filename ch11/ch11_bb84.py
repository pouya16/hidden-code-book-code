# فصل یازدهم: شبیه‌سازی کامل پروتکل توزیع کلید کوانتومی (BB84) و کشف شنودگر
# مخزن رسمی کتاب در گیت‌هاب: github.com/pouya16/hidden-code-book-code/tree/main/ch11

import random

def run_bb84_quantum_protocol(num_photons: int = 1000, behnam_eavesdropping: bool = False):
    """
    شبیه‌سازی ارسال تک‌فوتون‌ها بین آرمان (فرستنده) و تارا (گیرنده) با پایه‌های '+' و 'x'.
    اگر بهنام (شنودگر) روی خط باشد، اندازه‌گیری او باعث فروپاشی تابع موج و ایجاد خطای ۲۵٪ می‌شود!
    """
    # ۱. آرمان بیت‌های تصادفی (0 و 1) و صافی‌های قطبش تصادفی ('+' یا 'x') تولید می‌کند
    arman_bits = [random.randint(0, 1) for _ in range(num_photons)]
    arman_bases = [random.choice(['+', 'x']) for _ in range(num_photons)]

    # ۲. تارا هم در مقصد، صافی‌های اندازه‌گیری خودش را به صورت کاملاً تصادفی انتخاب می‌کند
    tara_bases = [random.choice(['+', 'x']) for _ in range(num_photons)]
    tara_measured_bits = []

    for i in range(num_photons):
        photon_bit = arman_bits[i]
        photon_base = arman_bases[i]

        # --- اگر شبح بهنام در میانه فیبر نوری نشسته باشد و به فوتون نگاه کند: ---
        if behnam_eavesdropping:
            behnam_base = random.choice(['+', 'x'])
            # اگر صافی بهنام با صافی آرمان فرق داشته باشد، فوتون تغییر حالت می‌دهد!
            if behnam_base != photon_base:
                photon_bit = random.randint(0, 1) # فروپاشی تصادفی کوانتومی
                photon_base = behnam_base         # پایه فوتون اکنون به پایه بهنام تغییر می‌یابد!

        # ۳. رسیدن فوتون به آشکارسازِ تارا در گنبد شمالی:
        if tara_bases[i] == photon_base:
            # اگر صافی تارا با پایه فعلی فوتون یکی باشد، بیت را دقیق می‌خواند
            tara_measured_bits.append(photon_bit)
        else:
            # اگر صافی‌ها فرق داشته باشد، نتیجه اندازه‌گیری کاملاً تصادفی (۵۰-۵۰) است
            tara_measured_bits.append(random.randint(0, 1))

    # ۴. مرحله غربالگری (Sifting): آرمان و تارا پشت خط عمومی می‌گویند از چه صافی‌هایی استفاده کردند
    # و فقط بیت‌هایی را نگه می‌دارند که صافیِ هر دو نفر یکسان بوده است!
    arman_sifted_key = []
    tara_sifted_key = []

    for i in range(num_photons):
        if arman_bases[i] == tara_bases[i]:
            arman_sifted_key.append(arman_bits[i])
            tara_sifted_key.append(tara_measured_bits[i])

    # ۵. محاسبه نرخ خطای بیت کوانتومی (QBER) برای کشف حضور بهنام:
    mismatches = sum(1 for a, t in zip(arman_sifted_key, tara_sifted_key) if a != t)
    qber = (mismatches / len(arman_sifted_key)) * 100

    print(f"تعداد کل فوتون‌های شلیک‌شده: {num_photons}")
    print(f"طول کلید غربال‌شده (تطابق صافی‌ها): {len(arman_sifted_key)} بیت")
    print(f"۲۰ بیت اول کلید آرمان: {''.join(map(str, arman_sifted_key[:20]))}")
    print(f"۲۰ بیت اول کلید تارا:  {''.join(map(str, tara_sifted_key[:20]))}")
    print(f"--> نرخ خطای کوانتومی (QBER): {qber:.2f}%")

    if qber == 0.0:
        print("[وضعیت]: کانال ۱۰۰٪ امن است! هیچ ناظری به فوتون‌ها نگاه نکرده است. درِ خروجی باز شد!\n")
    elif qber > 11.0:
        print("[هشدار کوانتومی!]: فروپاشی تابع موج تشخیص داده شد! شنودگر روی خط است!")
        print("--> موقعیت مکانی گره شنودگر (هسته ققنوس) از روی تغییر فاز فوتون‌ها قفل و منهدم گردید!\n")

# اجرای سناریوی نهایی فصل یازدهم:
if __name__ == "__main__":
    print("=== آزمایش اول: تلاش شبح بهنام برای شنود فوتون‌های آرمان و تارا ===")
    run_bb84_quantum_protocol(num_photons=2000, behnam_eavesdropping=True)

    print("=== آزمایش دوم: ارسال کلید نهایی پس از انهدام هسته ققنوس (کانال پاک) ===")
    run_bb84_quantum_protocol(num_photons=2000, behnam_eavesdropping=False)
