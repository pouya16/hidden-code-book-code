# فصل دهم: پیاده‌سازی کامل تابع هش SHA-256، درخت مرکل و زنجیره‌بلوکی (Blockchain)
# مخزن رسمی کتاب در گیت‌هاب: github.com/pouya16/hidden-code-book-code/tree/main/ch10

import hashlib
import json

def compute_sha256(data: str) -> str:
    """محاسبه اثرانگشت دیجیتال ۲۵۶ بیتی (۶۴ کاراکتر هگزادسیمال) با الگوریتم SHA-256"""
    return hashlib.sha256(data.encode('utf-8')).hexdigest()

def build_merkle_root(documents: list) -> str:
    """
    ۱. ساخت درخت مرکل از لیست اسناد و استخراج ریشه نهایی (Merkle Root)
    """
    # ابتدا هش تک‌تک اسناد را در سطح برگ‌ها حساب می‌کنیم
    current_level = [compute_sha256(doc) for doc in documents]

    # ترکیب دو به دوی هش‌ها تا رسیدن به یک ریشه واحد در نوک هرم
    while len(current_level) > 1:
        if len(current_level) % 2 != 0:
            current_level.append(current_level[-1]) # کپی کردن آخرین گره در صورت فرد بودن
        next_level = []
        for i in range(0, len(current_level), 2):
            combined_hash = compute_sha256(current_level[i] + current_level[i+1])
            next_level.append(combined_hash)
        current_level = next_level

    return current_level[0]


class Block:
    """
    ۲. ساختار یک بلوک در زنجیره زمان همراه با مکانیسم اثبات کار (Proof-of-Work)
    """
    def __init__(self, index: int, timestamp: str, documents: list, prev_hash: str):
        self.index = index
        self.timestamp = timestamp
        self.documents = documents
        self.merkle_root = build_merkle_root(documents)
        self.prev_hash = prev_hash
        self.nonce = 0
        self.hash = self.mine_block(difficulty=3) # اثبات کار با ۳ صفر در ابتدا

    def calculate_block_hash(self) -> str:
        """محاسبه هش کل بلوک از ترکیب ریشه مرکل، زمان، هش قبلی و نانس"""
        block_header = f"{self.index}|{self.timestamp}|{self.merkle_root}|{self.prev_hash}|{self.nonce}"
        return compute_sha256(block_header)

    def mine_block(self, difficulty: int) -> str:
        """استخراج بلوک (Proof-of-Work): یافتن عددی که هش بلوک را با '000' شروع کند"""
        target = "0" * difficulty
        while True:
            h = self.calculate_block_hash()
            if h.startswith(target):
                return h
            self.nonce += 1


def verify_history_chain(chain: list, trusted_heart_hash: str) -> bool:
    """
    ۳. الگوریتم دادگاه فدرال برای بررسی اصالت زنجیره تاریخ و کشف دستکاری بهنام
    """
    print("--- شروع راستی‌آزمایی ریاضی زنجیره بلوکی تاریخ ---")
    for i in range(len(chain)):
        block = chain[i]
        # الف) بررسی اینکه آیا اسناد داخل بلوک دستکاری شده‌اند (تغییر ریشه مرکل)؟
        recalculated_merkle = build_merkle_root(block.documents)
        if recalculated_merkle != block.merkle_root:
            print(f"[هشدار جعل!] اسناد در بلوک شماره {block.index} ({block.timestamp}) دستکاری شده‌اند!")
            print(f"   ریشه مرکل ثبت‌شده: {block.merkle_root[:16]}...")
            print(f"   ریشه مرکل فعلی:    {recalculated_merkle[:16]}...")
            return False

        # ب) بررسی سلامت هش خود بلوک و اثبات کار
        if block.calculate_block_hash() != block.hash:
            print(f"[هشدار جعل!] هش بلوک {block.index} باطل شده و زنجیره زمان شکسته است!")
            return False

        # ج) بررسی پیوند زنجیره با بلوک قبلی
        if i > 0 and block.prev_hash != chain[i-1].hash:
            print(f"[هشدار جعل!] پیوند بین بلوک {i-1} و بلوک {i} قطع شده است!")
            return False

    # بررسی تطابق با هش تغییرناپذیر ضربان‌ساز قلب آرمان
    if chain[1].hash != trusted_heart_hash:
        print("[هشدار جعل!] هش تاریخ با امضای سخت‌افزاری ضربان‌ساز مطابقت ندارد!")
        return False

    print("--> [تأیید قطعی]: زنجیره تاریخ کاملاً اصیل، دست‌نخورده و معتبر است!\n")
    return True


# اجرای سناریوی داستانی فصل دهم:
if __name__ == "__main__":
    print("=== ۱. ساخت زنجیره واقعی تاریخ در سال ۲۰۶۷ توسط آرمان و پریسا ===")
    # بلوک صفر (پیدایش آزمایشگاه)
    genesis_block = Block(0, "2065-01-01", ["تأسیس مرکز تحقیقات امنیت شناختی آریا"], "0"*64)

    # بلوک یک (روز حادثه ۱۶ آوریل ۲۰۶۷ - حاوی ۴ سند حیاتی پریسا)
    real_docs_2067 = [
        "سند ۱: پروژه سایه توسط بهنام سهرابی به انحراف کشیده شد.",
        "سند ۲: تارا نادری (Subject 15) زنده به گنبد شمالی منتقل گردید.",
        "سند ۳: عامل شلیک در زیرزمین بخش نه: بهنام سهرابی.",
        "سند ۴: حافظه آرمان نادری با شیفت شناختی مسدود شد."
    ]
    block_2067 = Block(1, "2067-04-16", real_docs_2067, genesis_block.hash)

    # بلوک دو (ادامه تاریخ تا سال ۲۱۸۹)
    block_2189 = Block(2, "2189-10-28", ["بیداری هسته مرکزی و بازگشایی قفل‌ها"], block_2067.hash)

    # ذخیره هش بلوک ۲۰۶۷ در ضربان‌ساز قلب آرمان:
    arman_heart_hash = block_2067.hash
    print(f"هش ثبت‌شده در ضربان‌ساز قلب آرمان (۱۶ آوریل ۲۰۶۷):\n{arman_heart_hash}\n")

    # راستی‌آزمایی زنجیره واقعی توسط پلیس فدرال:
    real_blockchain = [genesis_block, block_2067, block_2189]
    verify_history_chain(real_blockchain, arman_heart_hash)

    print("=== ۲. تلاش شبح بهنام برای جعل تاریخ (تغییر نام قاتل در سال ۲۰۶۷) ===")
    # بهنام در سند شماره ۳، نام خودش را با نام 'آرمان نادری' عوض می‌کند!
    block_2067.documents[2] = "سند ۳: عامل شلیک در زیرزمین بخش نه: آرمان نادری."

    # حالا سیستم قضایی شهر دوباره زنجیره را بررسی می‌کند:
    verify_history_chain(real_blockchain, arman_heart_hash)
