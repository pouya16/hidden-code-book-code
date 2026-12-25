# فصل چهارم: پیاده‌سازی تحلیل بسامد ابویوسف کِندی (Frequency Analysis)
# مخزن رسمی کتاب در گیت‌هاب: github.com/pouya16/hidden-code-book-code/tree/main/ch04

from collections import Counter
import string

# ترتیب استاندارد فراوانی حروف در زبان انگلیسی (از بیشترین به کمترین)
ENGLISH_FREQ = "ETAOINSHRDLCUMWFGYPBVKJXQZ"

def analyze_frequencies(ciphertext: str):
    """
    شمارش فراوانی حروف و کلمات پرتکرار در متن رمزشده به روش کِندی
    """
    # ۱. استخراج فقط حروف الفبا برای شمارش تک‌حرفی
    letters_only = [c.upper() for c in ciphertext if c.isalpha()]
    total_letters = len(letters_only)
    letter_counts = Counter(letters_only)

    print("=== ۱. جدول فراوانی حروف در متن رمزشده (به ترتیب بیشترین تکرار) ===")
    for char, count in letter_counts.most_common(8):
        percentage = (count / total_letters) * 100
        print(f"حرف رمزشده '{char}': {count:02d} بار ({percentage:.1f}% از کل متن)")

    # ۲. استخراج کلمات برای یافتن الگوهای تکراری (مثل THE)
    words = ciphertext.replace(".", "").replace("_", " ").split()
    word_counts = Counter(words)

    print("\n=== ۲. پرتکرارترین کلمات در متن رمزشده ===")
    for word, count in word_counts.most_common(5):
        if count > 1:
            print(f"کلمه '{word}' (طول {len(word)}): {count} بار تکرار شده است.")

def decrypt_with_discovered_rule(ciphertext: str) -> str:
    """
    پس از تحلیل بسامد، متوجه می‌شویم که در این پیام:
    کلمه پرتکرار 'GSV' همان 'THE' است (یعنی G->T, S->H, V->E).
    با دقت در این سه حرف، کشف می‌کنیم که هر حرف با قرینه‌اش در الفبا (A<->Z, B<->Y) عوض شده است!
    """
    decrypted = []
    for char in ciphertext:
        if char.isalpha():
            base = ord('A') if char.isupper() else ord('a')
            # فرمول قرینه الفبایی: جایگزینی حرف اول با آخر
            mirrored_code = base + (25 - (ord(char) - base))
            decrypted.append(chr(mirrored_code))
        elif char == '_':
            decrypted.append(' ')
        else:
            decrypted.append(char)
    return "".join(decrypted)

# اجرای سناریوی داستانی فصل چهارم:
if __name__ == "__main__":
    parisa_layer4_cipher = (
        "GSV_TRIO_RH_RM_GSV_MLIGS_WLNV. "
        "HSV_RH_GSV_SVZIG_LU_GSV_HBHGVN. "
        "URMW_GSV_SRWWVM_DZOO_RM_HVXGLI_MRMV."
    )

    # گام اول: تحلیل آماری متن بدون داشتن کلید
    analyze_frequencies(parisa_layer4_cipher)

    # گام دوم: رمزگشایی پس از کشف الگوی حروف پرتکرار
    print("\n=== ۳. متن رمزگشایی‌شده پس از کشف نگاشت حروف ===")
    secret_location = decrypt_with_discovered_rule(parisa_layer4_cipher)
    print(secret_location)
