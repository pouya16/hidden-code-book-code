# فصل هشتم: پیاده‌سازی رمز بلوکی (شبکه فیستل ۱۶ دور)، اثر بهمن‌آسا و عملیات بیتی XOR
# مخزن رسمی کتاب در گیت‌هاب: github.com/pouya16/hidden-code-book-code/tree/main/ch08

def s_box_substitute(byte_val: int, use_backdoor: bool = False) -> int:
    """
    شبیه‌سازی جعبه سیاه جانشینی (S-Box): تبدیل غیرخطی یک بایت (0 تا 255).
    اگر درِ پشتیِ بهنام (use_backdoor) فعال شود، جعبه خنثی می‌گردد!
    """
    if use_backdoor:
        return 0  # درِ پشتیِ بهنام: خروجی صفر مطلق که چرخ‌گوشت F را از کار می‌اندازد!
    # یک فرمول غیرخطی در میدان متناهی برای ایجاد آشفتگی (Confusion) شدید
    return ((byte_val * 167 + 89) ^ (byte_val >> 3)) & 0xFF

def feistel_f_function(right_half: list, round_key: int, backdoor: bool = False) -> list:
    """
    چرخ‌گوشت ریاضی فیستل (تابع F): ترکیب نیمه راست با کلید دور و عبور از S-Box و جایگشت
    """
    substituted = [0] * 4
    for i in range(4):
        # ۱. ترکیب بایت با زیرکلید به روش XOR
        mixed = right_half[i] ^ ((round_key >> (i * 8)) & 0xFF)
        # ۲. عبور از جعبه سیاه S-Box (ایجاد آشفتگی)
        substituted[i] = s_box_substitute(mixed, use_backdoor=backdoor)
    # ۳. پخش شدن اثر (Diffusion): هر بایت خروجی از دو بایت همسایه ساخته می‌شود.
    # اگر بایت‌ها فقط جابه‌جا شوند، اثر یک بیت به نیمی از بلوک هرگز نمی‌رسد
    return [substituted[(i - 1) % 4] ^ substituted[i] for i in range(4)]

def feistel_cipher_64bit(block_bytes: list, round_keys: list, decrypt: bool = False) -> list:
    """
    اجرای ۱۶ دور شبکه فیستل بر روی یک بلوک ۶۴ بیتی (۸ بایت).
    نکته جادویی: الگوریتم رمزگذاری و رمزگشایی کاملاً یکی است، فقط ترتیب کلیدها برعکس می‌شود!
    """
    # تقسیم بلوک ۸ بایتی به نیمه چپ (۴ بایت) و نیمه راست (۴ بایت)
    left = block_bytes[:4]
    right = block_bytes[4:]

    # در حالت رمزگشایی، زیرکلیدها از آخر به اول (از دور ۱۶ به ۱) اعمال می‌شوند
    keys = round_keys[::-1] if decrypt else round_keys

    for r_key in keys:
        f_out = feistel_f_function(right, r_key)
        # نیمه راست جدید = نیمه چپ قبلی XOR خروجی تابع F
        new_right = [l_byte ^ f_byte for l_byte, f_byte in zip(left, f_out)]
        # نیمه چپ جدید = همان نیمه راست قبلی بدون تغییر!
        left = right
        right = new_right

    # در پایان دور شانزدهم، جای چپ و راست یک بار دیگر عوض می‌شود تا تقارن حفظ گردد
    return right + left

def count_differing_bits(bytes1: list, bytes2: list) -> int:
    """شمارش تعداد بیت‌های متفاوت بین دو بلوک ۶۴ بیتی برای اثبات اثر بهمن‌آسا"""
    diff_bits = 0
    for b1, b2 in zip(bytes1, bytes2):
        # عملگر XOR بیت‌های متفاوت را برابر ۱ می‌کند
        diff_bits += bin(b1 ^ b2).count('1')
    return diff_bits

# اجرای سناریوی داستانی فصل هشتم:
if __name__ == "__main__":
    # تولید ۱۶ زیرکلید فرضی برای ۱۶ دور فیستل
    sample_keys = [0x1A2B3C4D + i * 0x11111111 for i in range(16)]

    print("=== ۱. آزمایش اثر بهمن‌آسا (Avalanche Effect) در ۱۶ دور فیستل ===")
    msg1 = list(b"TARA_001") # بلوک اول (۶۴ بیت)
    msg2 = list(b"TARA_000") # بلوک دوم (فقط ۱ بیت با بلوک اول تفاوت دارد!)

    cipher1 = feistel_cipher_64bit(msg1, sample_keys, decrypt=False)
    cipher2 = feistel_cipher_64bit(msg2, sample_keys, decrypt=False)

    print(f"تفاوت در ورودی: فقط {count_differing_bits(msg1, msg2)} بیت از ۶۴ بیت!")
    print(f"خروجی رمزشده اول (Hex): {[hex(b) for b in cipher1]}")
    print(f"خروجی رمزشده دوم (Hex): {[hex(b) for b in cipher2]}")
    changed_bits = count_differing_bits(cipher1, cipher2)
    print(f"تفاوت در خروجی پس از ۱۶ دور: {changed_bits} بیت از ۶۴ بیت ({changed_bits/64*100:.1f}% کل بلوک زیر و رو شد!)\n")

    print("=== ۲. باز کردن بلوک سیلیکونی کپسول تارا با درِ پشتیِ XOR بهنام ===")
    # بلوک هگزادسیمالی که روی ویفر سیلیکونی آرمان ظاهر شد:
    behnam_locked_block = [0x09, 0x12, 0x0F, 0x0E, 0x05, 0x15, 0x1C, 0x1C]
    # ماسک درِ پشتیِ بهنام در رجیستر صفر (0x5A برای هر دو نیمه):
    backdoor_mask = 0x5A

    # خنثی کردن ماسک با عملگر برگشت‌پذیر XOR: (P ^ K) ^ K = P
    unlocked_chars = [chr(byte ^ backdoor_mask) for byte in behnam_locked_block]
    secret_release_code = "".join(unlocked_chars)

    print(f"بلوک رمزشده روی تراشه: {[hex(b) for b in behnam_locked_block]}")
    print(f"کد نهایی آزادسازی پس از اعمال درِ پشتی: [{secret_release_code}]")
