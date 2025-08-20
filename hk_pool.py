#!/usr/bin/env python3
import os
import sys
import time
import datetime
import hashlib
from colorama import init, Fore, Back, Style
from tabulate import tabulate

init(autoreset=True)

CACHE_FILE = ".hkfull_cache"

# ===== DATA TETAP =====
EKOR_MAP = {
    "0": "123987",
    "1": "234098",
    "2": "345109",
    "3": "456210",
    "4": "567321",
    "5": "678432",
    "6": "789543",
    "7": "890654",
    "8": "901765",
    "9": "012876"
}

KUMAT_TABLE = {
    "0": ["012", "345", "67"],
    "1": ["123", "456", "78"],
    "2": ["234", "567", "89"],
    "3": ["345", "678", "90"],
    "4": ["456", "789", "01"],
    "5": ["567", "890", "12"],
    "6": ["678", "901", "23"],
    "7": ["789", "012", "34"],
    "8": ["890", "123", "45"],
    "9": ["901", "234", "56"]
}

MATOT_DAYS = {
    "Legi": {"digit": 5, "range": (24, 44)},
    "Pahing": {"digit": 9, "range": (80, 100)},
    "Pon": {"digit": 7, "range": (46, 69)},
    "Wage": {"digit": 4, "range": (16, 36)},
    "Kliwon": {"digit": 8, "range": (64, 84)}
}

TABEL_40LN = {
    "Legi": {
        1: [91, 82, 46, 73],
        2: [2, 38, 65, 74],
        3: [21, 39, 48, 57],
        4: [4, 49, 67, 85],
        5: [41, 50, 59, 86],
        6: [15, 24, 60, 87],
        7: [16, 79, 52, 70],
        8: [98, 80, 35, 26],
        9: [9, 18, 54, 63],
        0: [11, 33, 77, 88]
    },
    "Pahing": {
        1: [1, 19, 82, 46],
        2: [29, 47, 56, 83],
        3: [3, 21, 84, 93],
        4: [85, 67, 40, 49],
        5: [95, 23, 86, 5],
        6: [51, 69, 6, 78],
        7: [7, 25, 97, 16],
        8: [26, 71, 53, 89],
        9: [90, 45, 36, 81],
        0: [22, 33, 55, 88]
    },
    "Pon": {
        1: [1, 46, 28, 91],
        2: [38, 20, 29, 65],
        3: [12, 39, 48, 57],
        4: [49, 4, 31, 76],
        5: [41, 95, 32, 86],
        6: [42, 78, 15, 69],
        7: [16, 70, 43, 79],
        8: [71, 53, 80, 89],
        9: [18, 27, 90, 63],
        0: [11, 44, 77, 99]
    },
    "Wage": {
        1: [1, 46, 28, 73],
        2: [2, 29, 47, 83],
        3: [21, 30, 57, 39],
        4: [49, 31, 85, 4],
        5: [23, 41, 50, 59],
        6: [15, 42, 60, 87],
        7: [25, 61, 79, 70],
        8: [80, 98, 71, 62],
        9: [90, 63, 45, 36],
        0: [22, 44, 33, 66]
    },
    "Kliwon": {
        1: [1, 19, 46, 73],
        2: [65, 92, 74, 38],
        3: [48, 39, 12, 75],
        4: [67, 49, 85, 4],
        5: [5, 68, 95, 41],
        6: [6, 42, 51, 78],
        7: [7, 34, 25, 16],
        8: [71, 98, 35, 62],
        9: [90, 63, 81, 72],
        0: [22, 44, 66, 99]
    }
}

# ===== FUNGSI BANTU =====
def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def banner():
    clear()
    print(Fore.CYAN + Style.BRIGHT + """
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    ~/\\     /\\/\\   /\\        /\\\\\\\                       /\\                  ~
    ~/\\     /\\/\\  /\\         /\\    /\\                     /\\                  ~
    ~/\\     /\\/\\ /\\          /\\    /\\   /\\       /\\     /\\ /\\\\            ~
    ~/\\\\\\ /\\/\ /\            /\\\\\\\   /\\  /\\  /\\  /\\  /\\/\\               ~
    ~/\\     /\\/\\  /\\         /\\       /\\    /\\/\\    /\\ /\\  /\\\            ~
    ~/\\     /\\/\\   /\\        /\\        /\\  /\\  /\\  /\\  /\\    /\\           ~
    ~/\\     /\\/\\     /\\      /\\          /\\       /\\    /\\\/\\ /\\           ~
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    """ + Style.RESET_ALL)
    print(Fore.YELLOW + "    FULL SYSTEM HK 4D - Ekor, Kumat, Matot, 40 LN\n" + Style.RESET_ALL)

def loading(sec=2):
    for _ in range(sec * 5):
        for ch in "|/-\\":
            print(f"\r{Fore.GREEN}[{ch}] Menghitung prediksi... ", end="")
            time.sleep(0.1)
    print()

def get_pasaran_day():
    # Mapping hari Jawa berdasar weekday (Senin = Legi, Selasa = Pahing, ...)
    days = ["Minggu", "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"]
    pasaran = ["Legi", "Pahing", "Pon", "Wage", "Kliwon", "Legi", "Pahing", "Pon", "Wage", "Kliwon"]
    today = datetime.datetime.now()
    weekday = today.weekday()
    return pasaran[weekday]

def cache_key():
    return datetime.datetime.now().strftime("%Y%m%d")

def get_cache(inp):
    if not os.path.exists(CACHE_FILE):
        return None
    with open(CACHE_FILE) as f:
        data = f.read().strip().split("|")
        if len(data) == 3 and data[0] == cache_key() and data[1] == inp:
            return data[2]
    return None

def save_cache(inp, res):
    with open(CACHE_FILE, "w") as f:
        f.write(f"{cache_key()}|{inp}|{res}")

def generate_report(inp):
    if len(inp) != 4 or not inp.isdigit():
        raise ValueError("Input harus 4 digit angka.")

    as_, kop, kep, ekor = inp[0], inp[1], inp[2], inp[3]
    pasaran = get_pasaran_day()
    matot_digit = MATOT_DAYS[pasaran]["digit"]
    matot_range = MATOT_DAYS[pasaran]["range"]

    ekor_digits = EKOR_MAP[ekor]
    kumat = KUMAT_TABLE[ekor]

    ln40 = TABEL_40LN[pasaran]

    report = f"""
{Fore.CYAN}📊 HASIL ANALISIS HK FULL SYSTEM{Style.RESET_ALL}
{Fore.YELLOW}─────────────────────────────────────────────{Style.RESET_ALL}
{Fore.GREEN}Input 4D      : {inp}{Style.RESET_ALL}
{Fore.GREEN}Hari Pasaran  : {pasaran}{Style.RESET_ALL}
{Fore.GREEN}Angka Matot   : {matot_digit} (Range: {matot_range[0]:02d}-{matot_range[1]:02d}){Style.RESET_ALL}
{Fore.GREEN}Ekor Tabel    : {ekor_digits}{Style.RESET_ALL}
{Fore.GREEN}Kumat 2D     : {kumat}{Style.RESET_ALL}
{Fore.YELLOW}─────────────────────────────────────────────{Style.RESET_ALL}
{Fore.MAGENTA}Tabel 40 LN 2D ({pasaran}){Style.RESET_ALL}
"""
    table = [[k, ", ".join(map(str, v))] for k, v in ln40.items()]
    report += tabulate(table, headers=["Digit", "2D"], tablefmt="fancy_grid")
    return report

def main():
    banner()
    inp = input(f"{Fore.CYAN}Masukkan 4D HK terakhir: {Style.BRIGHT}").strip()
    cached = get_cache(inp)
    if cached:
        print(f"\n{Fore.YELLOW}ℹ️  Data cache ditemukan untuk hari ini.\n")
        print(cached)
    else:
        try:
            loading()
            result = generate_report(inp)
            save_cache(inp, result)
            print(result)
        except ValueError as e:
            print(f"\n{Fore.RED}❌ {e}")
            sys.exit(1)
    input(f"\n{Fore.CYAN}Tekan Enter untuk keluar...")

if __name__ == "__main__":
    main()
