# فصل هفتم: شبیه‌سازی ماشین انیگما و رمزشکنی به روش الن تورینگ (Crib & Bombe)
# مخزن رسمی کتاب در گیت‌هاب: github.com/pouya16/hidden-code-book-code/tree/main/ch07

import itertools

class EnigmaMachine:
    """
    شبیه‌ساز دقیق ماشین انیگمای ۳ روتوره همراه با بازتابنده (Reflector B)
    """
    # سیم‌کشی‌های تاریخی روتورهای ارتش آلمان (I, II, III) و بازتابنده B
    ROTORS = [
        "EKMFLGDQVZNTOWYHXUSPAIBRCJ", # روتور I
        "AJDKSIRUXBLHWTMCQGZNPYFVOE", # روتور II
        "BDFHJLCPRTXVZNYEIWGAKMUSQO"  # روتور III
    ]
    REFLECTOR = "YRUHQSLDPXNGOKMIEBFZCWVJAT"

    def __init__(self, key_positions: str = "AAA"):
        # تبدیل کلید سه حرفی (مثلاً 'KEY') به اعداد 0 تا 25 برای موقعیت شروع روتورها
        self.positions = [ord(c.upper()) - ord('A') for c in key_positions]

    def _step_rotors(self):
        """چرخش کیلومترشماری روتورها پیش از رمز شدن هر حرف"""
        self.positions[2] = (self.positions[2] + 1) % 26
        if self.positions[2] == 0:
            self.positions[1] = (self.positions[1] + 1) % 26
            if self.positions[1] == 0:
                self.positions[0] = (self.positions[0] + 1) % 26

    def _pass_rotor(self, idx: int, rotor_str: str, pos: int, reverse: bool = False) -> int:
        """عبور جریان الکتریکی از یک روتور در جهت رفت یا برگشت"""
        if not reverse:
            shifted_in = (idx + pos) % 26
            out_char = rotor_str[shifted_in]
            return (ord(out_char) - ord('A') - pos) % 26
        else:
            in_char = chr(((idx + pos) % 26) + ord('A'))
            out_idx = rotor_str.index(in_char)
            return (out_idx - pos) % 26

    def process_char(self, char: str) -> str:
        if not char.isalpha():
            return char

        # ۱. چرخش روتورها با فشرده شدن کلید
        self._step_rotors()
        idx = ord(char.upper()) - ord('A')

        # ۲. مسیر رفت: از روتور راست (۲) به چپ (۰)
        for i in [2, 1, 0]:
            idx = self._pass_rotor(idx, self.ROTORS[i], self.positions[i], reverse=False)

        # ۳. برخورد با بازتابنده (عامل اصلی اینکه هیچ حرفی به خودش تبدیل نمی‌شود!)
        idx = ord(self.REFLECTOR[idx]) - ord('A')

        # ۴. مسیر برگشت: از روتور چپ (۰) به راست (۲)
        for i in [0, 1, 2]:
            idx = self._pass_rotor(idx, self.ROTORS[i], self.positions[i], reverse=True)

        return chr(idx + ord('A'))

    def process_text(self, text: str) -> str:
        return "".join(self.process_char(c) for c in text)


def turing_crib_alignment(ciphertext: str, crib: str) -> list:
    """
    فاز اول تورینگ: لغزاندن کلمه حدسی (Crib) زیر متن رمزشده
    و حذف موقعیت‌هایی که در آن‌ها یک حرف به خودش رمز شده است!
    """
    valid_offsets = []
    print(f"--- فاز اول: لغزاندن کلمه حدسی '{crib}' زیر متن رمزشده ---")

    for offset in range(len(ciphertext) - len(crib) + 1):
        sub_cipher = ciphertext[offset : offset + len(crib)]
        collision = False
        for c_char, p_char in zip(sub_cipher, crib):
            if c_char == p_char:
                # تناقض بازتابنده! حرف به خودش برخورده است
                print(f"موقعیت {offset:02d} رد شد: برخورد حرف '{p_char}' با خودش در '{sub_cipher}'")
                collision = True
                break
        if not collision:
            print(f"--> موقعیت {offset:02d} معتبر است! (بدون هیچ برخوردی با خود)")
            valid_offsets.append(offset)

    return valid_offsets


def turing_bombe_attack(ciphertext_slice: str, crib: str) -> str:
    """
    فاز دوم تورینگ (ماشین بمب): چرخاندن تمام ۱۷,۵۷۶ وضعیت روتورها
    برای یافتن کلیدی که قطعه رمزشده را به کلمه حدسی (Crib) تبدیل می‌کند.
    """
    print("\n--- فاز دوم: روشن شدن ماشین بمب برای یافتن کلید ۳ روتور ---")
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    # تولید تمام حالت‌های سه‌حرفی از AAA تا ZZZ
    for key_tuple in itertools.product(alphabet, repeat=3):
        candidate_key = "".join(key_tuple)
        machine = EnigmaMachine(candidate_key)

        # بررسی اینکه آیا این کلید کلمه حدسی را تولید می‌کند؟
        decrypted_attempt = machine.process_text(ciphertext_slice)
        if decrypted_attempt == crib:
            print(f"[کلید توسط ماشین بمب کشف شد!] تنظیمات اولیه روتورها: [{candidate_key}]")
            return candidate_key

    return None

# اجرای سناریوی داستانی فصل هفتم (شکستن قفل روتورهای محفظه تارا):
if __name__ == "__main__":
    # پیام اصلی بهنام که با هدر استاندارد 'CORTEXSTABLE' شروع می‌شود و فرمان باز کردن قفل را دارد:
    secret_full_message = "CORTEXSTABLEUNLOCKTHEDOME"

    # فرض کنید بهنام روتورها را روی یک کلید مخفی (مثلاً 'SKY') تنظیم کرده بود:
    behnam_enigma = EnigmaMachine("SKY")
    intercepted_cipher = behnam_enigma.process_text(secret_full_message)
    print(f"پیام رمزشده رهگیری‌شده از محفظه: {intercepted_cipher}\n")

    # حالا آرمان کلید 'SKY' را نمی‌داند! فقط می‌داند کلمه 'CORTEXSTABLE' در متن هست:
    known_crib = "CORTEXSTABLE"

    # ۱. پیدا کردن محل قرارگیری کلمه با قانون بازتابنده تورینگ
    possible_positions = turing_crib_alignment(intercepted_cipher, known_crib)

    # ۲. اجرای ماشین بمب روی اولین موقعیت معتبر (موقعیت 0)
    discovered_rotor_key = turing_bombe_attack(
        intercepted_cipher[:len(known_crib)], 
        known_crib
    )

    # ۳. رمزگشایی کل پیام با کلید کشف‌شده!
    if discovered_rotor_key:
        rescue_enigma = EnigmaMachine(discovered_rotor_key)
        final_plaintext = rescue_enigma.process_text(intercepted_cipher)
        print(f"\n=== پیام کامل رمزگشایی‌شده: [{final_plaintext}] ===")
