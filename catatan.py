import os
from datetime import datetime

FILE = "catatan.txt"
PIN_FILE = "pin.txt"
PIN_AWAL = "0409"


def ambil_pin():
    if not os.path.exists(PIN_FILE):
        with open(PIN_FILE, "w") as f:
            f.write(PIN_AWAL)

    with open(PIN_FILE, "r") as f:
        return f.read().strip()


def login():
    print("\n=== LOGIN APLIKASI ===")

    for percobaan in range(3):
        pin = input("Masukkan PIN: ")

        if pin == ambil_pin():
            print("Login berhasil!")
            return True

        print("PIN salah!")

    print("Kesempatan login habis.")
    return False


def ganti_pin():
    pin_lama = input("Masukkan PIN lama: ")

    if pin_lama != ambil_pin():
        print("PIN lama salah.")
        return

    pin_baru = input("Masukkan PIN baru (4 digit): ")

    if len(pin_baru) != 4 or not pin_baru.isdigit():
        print("PIN harus terdiri dari 4 angka.")
        return

    konfirmasi = input("Ulangi PIN baru: ")

    if pin_baru != konfirmasi:
        print("PIN baru tidak cocok.")
        return

    with open(PIN_FILE, "w") as f:
        f.write(pin_baru)

    print("PIN berhasil diganti!")


def baca_catatan():
    if not os.path.exists(FILE):
        return []

    with open(FILE, "r") as f:
        return f.readlines()


def tambah_catatan():
    teks = input("Tulis catatan: ")

    waktu = datetime.now().strftime("%d-%m-%Y %H:%M")

    with open(FILE, "a") as f:
        f.write(f"[{waktu}] {teks}\n")

    print("Catatan berhasil ditambahkan!")


def lihat_catatan():
    isi = baca_catatan()

    if not isi:
        print("Belum ada catatan.")
        return

    print("\n=== DAFTAR CATATAN ===")

    for nomor, teks in enumerate(isi, start=1):
        print(f"{nomor}. {teks.strip()}")


def hapus_catatan():
    isi = baca_catatan()

    if not isi:
        print("Belum ada catatan.")
        return

    lihat_catatan()

    try:
        pilihan = int(input("Nomor catatan yang dihapus: "))

        if pilihan < 1 or pilihan > len(isi):
            print("Nomor tidak tersedia.")
            return

        del isi[pilihan - 1]

        with open(FILE, "w") as f:
            f.writelines(isi)

        print("Catatan berhasil dihapus!")

    except ValueError:
        print("Masukkan angka yang benar.")


def cari_catatan():
    isi = baca_catatan()

    if not isi:
        print("Belum ada catatan.")
        return

    kata = input("Masukkan kata yang dicari: ").strip().lower()

    if not kata:
        print("Kata pencarian tidak boleh kosong.")
        return

    hasil = [
        teks.strip()
        for teks in isi
        if kata in teks.lower()
    ]

    if hasil:
        print("\n=== HASIL PENCARIAN ===")

        for teks in hasil:
            print("- " + teks)
    else:
        print("Catatan tidak ditemukan.")


def edit_catatan():
    isi = baca_catatan()

    if not isi:
        print("Belum ada catatan.")
        return

    lihat_catatan()

    try:
        pilihan = int(input("Nomor catatan yang diedit: "))

        if pilihan < 1 or pilihan > len(isi):
            print("Nomor tidak tersedia.")
            return

        teks_lama = isi[pilihan - 1]

        if "] " in teks_lama:
            waktu = teks_lama.split("] ", 1)[0] + "] "
        else:
            waktu = ""

        teks_baru = input("Masukkan isi catatan baru: ")

        isi[pilihan - 1] = waktu + teks_baru + "\n"

        with open(FILE, "w") as f:
            f.writelines(isi)

        print("Catatan berhasil diedit!")

    except ValueError:
        print("Masukkan angka yang benar.")


def jumlah_catatan():
    isi = baca_catatan()

    print(f"Jumlah catatan: {len(isi)}")


def catatan_terbaru():
    isi = baca_catatan()

    if not isi:
        print("Belum ada catatan.")
        return

    print("\n=== CATATAN TERBARU ===")
    print(isi[-1].strip())


def menu():
    while True:
        print("\n====== APLIKASI CATATAN PRO ======")
        print("1. Tambah catatan")
        print("2. Lihat semua catatan")
        print("3. Edit catatan")
        print("4. Hapus catatan")
        print("5. Cari catatan")
        print("6. Jumlah catatan")
        print("7. Catatan terbaru")
        print("8. Ganti PIN")
        print("9. Keluar")
        print("=================================")

        pilihan = input("Pilih menu: ")

        if pilihan == "1":
            tambah_catatan()
        elif pilihan == "2":
            lihat_catatan()
        elif pilihan == "3":
            edit_catatan()
        elif pilihan == "4":
            hapus_catatan()
        elif pilihan == "5":
            cari_catatan()
        elif pilihan == "6":
            jumlah_catatan()
        elif pilihan == "7":
            catatan_terbaru()
        elif pilihan == "8":
            ganti_pin()
        elif pilihan == "9":
            print("Terima kasih telah menggunakan aplikasi!")
            break
        else:
            print("Pilihan tidak tersedia.")


if login():
    menu()

