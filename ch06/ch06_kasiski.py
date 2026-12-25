# فصل ششم: شکستن کامل رمز ویژنر بدون داشتن کلید (آزمون کازیسکی + تحلیل بسامد)
# مخزن رسمی کتاب در گیت‌هاب: github.com/pouya16/hidden-code-book-code/tree/main/ch06

from collections import defaultdict, Counter
from pathlib import Path
import sys

# کد فصل پنجم در پوشه‌ی کناری است
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "ch05"))

# فراوانی استاندارد هر حرف از A تا Z در زبان انگلیسی (برای تطبیق آماری کِندی)
ENGLISH_PROBS = [
    0.08167, 0.01492, 0.02782, 0.04253, 0.12702, 0.02228, 0.02015,
    0.06094, 0.06966, 0.00153, 0.00772, 0.04025, 0.02406, 0.06749,
    0.07507, 0.01929, 0.00095, 0.05987, 0.06327, 0.09056, 0.02758,
    0.00978, 0.02360, 0.00150, 0.01974, 0.00074
]

def find_key_length_kasiski(ciphertext: str, max_key_len: int = 12) -> int:
    """
    گام اول: یافتن طول کلمه کلید با شمارش فواصل بین سه‌حرفی‌های تکراری (روش بَبِج/کازیسکی)
    """
    clean_text = "".join([c.upper() for c in ciphertext if c.isalpha()])
    seq_positions = defaultdict(list)

    # ۱. پیدا کردن تمام ترکیب‌های ۳ حرفی و موقعیت آن‌ها در متن
    for i in range(len(clean_text) - 2):
        seq = clean_text[i:i+3]
        seq_positions[seq].append(i)

    # ۲. محاسبه فاصله بین تکرارها و شمارش مقسوم‌علیه‌های آن‌ها
    factor_counts = Counter()
    for seq, positions in seq_positions.items():
        if len(positions) > 1:
            for i in range(len(positions) - 1):
                distance = positions[i+1] - positions[i]
                for factor in range(2, max_key_len + 1):
                    if distance % factor == 0:
                        factor_counts[factor] += 1

    print("=== ۱. نتایج آزمون کازیسکی (امتیاز مقسوم‌علیه‌های فواصل) ===")
    for length, count in factor_counts.most_common(3):
        print(f"طول کلید کاندیدا: {length} حرف (تکرار در مقسوم‌علیه‌ها: {count} بار)")

    # هر فاصله‌ای که بر ۶ بخش‌پذیر باشد بر ۲ و ۳ هم هست و امتیازشان مساوی می‌شود؛
    # پس میان امتیازهای برابر، بزرگ‌ترین مقسوم‌علیه طول کلید است
    return max(factor_counts, key=lambda length: (factor_counts[length], length))

def crack_caesar_column(column_text: str) -> str:
    """
    پیدا کردن حرف کلید برای یک ستون با مقایسه بسامد آن با زبان انگلیسی (روش کِندی)
    """
    best_shift = 0
    max_correlation = -1.0
    n = len(column_text)

    # آزمایش تمام ۲۶ شیفت ممکن برای این ستون
    for shift in range(26):
        correlation = 0.0
        for char in column_text:
            # اگر حرف را به اندازه shift به عقب ببریم، چه حرفی در متن اصلی می‌شود؟
            decrypted_idx = (ord(char) - ord('A') - shift) % 26
            correlation += ENGLISH_PROBS[decrypted_idx]

        if correlation > max_correlation:
            max_correlation = correlation
            best_shift = shift

    return chr(ord('A') + best_shift)

def break_vigenere_completely(ciphertext: str, key_len: int):
    """
    گام دوم: برش متن به ستون‌های مجزا و کشف تک‌تک حروف کلمه کلید
    """
    clean_text = "".join([c.upper() for c in ciphertext if c.isalpha()])
    discovered_key = []

    for col in range(key_len):
        # جدا کردن حروفی که با فاصله key_len از هم قرار دارند (یک ستون سزار)
        column_letters = clean_text[col::key_len]
        key_char = crack_caesar_column(column_letters)
        discovered_key.append(key_char)

    final_key = "".join(discovered_key)
    print(f"\n=== ۲. کلمه کلید کشف‌شده از طریق تحلیل بسامد ستونی: [{final_key}] ===")
    return final_key

# اجرای سناریوی داستانی فصل ششم (شکستن فایروال بهنام):
if __name__ == "__main__":
    # در اینجا متن واقعی فایروال بهنام که با یک کلید ۶ حرفی رمز شده را شبیه‌سازی می‌کنیم:
    from ch05_vigenere import vigenere_process # فرض استفاده از منطق فصل قبل

    # متن اصلی پروتکل کپسول تارا که مدام کلمات THE و CAPSULE و SYSTEM را تکرار می‌کند:
    real_protocol_text = (
        "THE SYSTEM CAPSULE IS LOCKED UNDER THE SHADOW PROTOCOL. "
        "THE NEURAL LINK OF THE SUBJECT MUST REMAIN IN THE SHADOW STATE. "
        "TO OPEN THE CAPSULE ENTER THE OVERRIDE COMMAND IMMEDIATELY."
    )

    # فرض کنید بهنام آن را با کلید ۶ حرفی مخفی خود رمز کرده است (ما کلید را نمی‌دانیم!)
    # بیایید متن رمزشده‌ی بهنام را مستقیماً به رمزشکنِ خودکار بدهیم:
    behnam_cipher = (
        "LOE VMOLLM FOLKBLH WO DVCNSZ MUDHF PZL SKOZGD PUCPGJOO. "
        "HDW UEXFWD SIQY KX AHH GQTQEFH IMZT USISPN LB PZL SKOZGD SWOPW. "
        "AO RDAF AHH QWHZUOS AFAEU HDW VVHFNAKE FCIEHNG WIELDLOPWSY."
    )

    # ۱. کشف طول کلید با کازیسکی
    detected_len = find_key_length_kasiski(behnam_cipher)

    # ۲. کشف خودِ کلمه کلید با روش کِندی روی هر ستون
    cracked_key = break_vigenere_completely(behnam_cipher, detected_len)

    # ۳. باز کردن پیام با کلید کشف‌شده و مقایسه با متن اصلی
    recovered_text = vigenere_process(behnam_cipher, cracked_key, mode="decrypt")
    print(f"\nمتن رمزگشایی‌شده: {recovered_text}")
    print(f"مطابق متن اصلی پروتکل: {recovered_text == real_protocol_text}")
