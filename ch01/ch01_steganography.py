# پیاده‌سازی پنهان‌نگاری متنی با کاراکترهای نامرئی
# مخزن رسمی کتاب در گیت‌هاب: github.com/pouya16/hidden-code-book-code/tree/main/ch01

ZERO_WIDTH_ZERO = "\u200b"  # کاراکتر Zero-Width Space به عنوان بیت 0
ZERO_WIDTH_ONE = "\u200c"   # کاراکتر Zero-Width Non-Joiner به عنوان بیت 1

def text_to_bits(text: str) -> str:
    """تبدیل رشته متنی به رشته‌ای از 0 و 1"""
    # هر نویسه‌ی فارسی در UTF-8 دو بایت است؛ پس به جای کد نویسه، بایت‌ها را به بیت تبدیل می‌کنیم
    return "".join(f"{b:08b}" for b in text.encode("utf-8"))

def bits_to_text(bits: str) -> str:
    """تبدیل رشته بیت‌ها به متن اولیه"""
    chunks = [bits[i:i+8] for i in range(0, len(bits), 8)]
    return bytes(int(b, 2) for b in chunks).decode("utf-8")

def hide_message(cover_text: str, secret_message: str) -> str:
    """پنهان کردن پیام محرمانه در میان متن عادی"""
    secret_bits = text_to_bits(secret_message)
    hidden_payload = "".join(ZERO_WIDTH_ONE if b == "1" else ZERO_WIDTH_ZERO for b in secret_bits)
    # پیام مخفی در ابتدای متن کاور جاسازی می‌شود
    return hidden_payload + cover_text

def extract_message(stego_text: str) -> str:
    """استخراج پیام محرمانه از متن مخفی‌‌نگاری‌شده"""
    extracted_bits = []
    for char in stego_text:
        if char == ZERO_WIDTH_ZERO:
            extracted_bits.append("0")
        elif char == ZERO_WIDTH_ONE:
            extracted_bits.append("1")
        else:
            # پیام فقط در ابتدای متن است؛ نیم‌فاصله‌های خودِ متن عادی را نباید بیت حساب کرد
            break
    return bits_to_text("".join(extracted_bits))

# سناریوی آزمایشی:
if __name__ == "__main__":
    public_text = "گزارش مالی معبد: سهم غلات در این فصل بدون تغییر ثبت شد."
    secret_data = "حمله فردا در غروب"

    # پنهان‌سازی
    stego_result = hide_message(public_text, secret_data)
    print("متن ظاهری که همه می‌بینند:")
    print(stego_result)

    # استخراج
    recovered = extract_message(stego_result)
    print("\nپیام مخفی استخراج‌شده:")
    print(recovered)
