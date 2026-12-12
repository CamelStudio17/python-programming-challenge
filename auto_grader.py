#Mengimpor modul untuk menampung output program dan memantau proses eksekusi kode.
import io
import sys
from contextlib import redirect_stdout

# Daftar perintah yang tidak diperbolehkan saat pengguna menjalankan kode.
# Tujuannya untuk membatasi penggunaan perintah tertentu di dalam arena coding.
KATA_TERLARANG = [
    "import os",
    "import sys",
    "import subprocess",
    "import shutil",
    "from os",
    "from sys",
    "from subprocess",
    "open(",
    "__import__",
    "eval(",
    "exec(",
]

# Fungsi untuk memeriksa apakah kode pengguna mengandung perintah terlarang.
def _cek_kode_aman(kode):
    kode_kecil = kode.lower()
    for kata in KATA_TERLARANG:
        if kata in kode_kecil:
            return False, f"Perintah '{kata}' tidak diizinkan demi keamanan."
    return True, ""


# Fungsi untuk menjalankan kode pengguna dengan batas jumlah langkah.
# Pembatasan ini membantu menghentikan proses yang berjalan terlalu lama.
def _jalankan_exec_aman(kode, ruang_lingkup, batas_langkah=25000):
    langkah = 0

    def pantau_langkah(frame, event, arg):
        nonlocal langkah
        if event == "line":
            langkah += 1
            if langkah > batas_langkah:
                raise RuntimeError("Batas langkah eksekusi terlampaui (kemungkinan infinite loop).")
        return pantau_langkah

    sys.settrace(pantau_langkah)
    try:
        exec(kode, ruang_lingkup)
    finally:
        sys.settrace(None)


# Fungsi untuk menjalankan fungsi buatan pengguna dengan batas jumlah langkah.
def _jalankan_fungsi_aman(fungsi, argumen, batas_langkah=25000):
    langkah = 0

    def pantau_langkah(frame, event, arg):
        nonlocal langkah
        if event == "line":
            langkah += 1
            if langkah > batas_langkah:
                raise RuntimeError("Batas langkah eksekusi terlampaui (kemungkinan infinite loop).")
        return pantau_langkah

    sys.settrace(pantau_langkah)
    try:
        return fungsi(*argumen)
    finally:
        sys.settrace(None)


# Fungsi untuk mengubah pesan error Python menjadi penjelasan yang lebih mudah dipahami.
def _terjemahkan_error(error):
    if isinstance(error, SyntaxError):
        return "SyntaxError: Periksa penulisan tanda kurung, titik dua (:), atau tanda kutip."
    if isinstance(error, IndentationError):
        return "IndentationError: Periksa spasi/indentasi di awal baris kode."
    if isinstance(error, NameError):
        return f"NameError: Variabel atau fungsi belum didefinisikan ({error})."
    if isinstance(error, TypeError):
        return f"TypeError: Tipe data atau jumlah argumen tidak sesuai ({error})."
    if isinstance(error, IndexError):
        return "IndexError: Indeks urutan melebihi panjang data."
    if isinstance(error, KeyError):
        return f"KeyError: Kunci {error} tidak ditemukan di dalam dictionary."
    if isinstance(error, ValueError):
        return f"ValueError: Nilai data tidak valid ({error})."
    if isinstance(error, ZeroDivisionError):
        return "ZeroDivisionError: Terjadi pembagian dengan angka nol."
    if isinstance(error, RuntimeError):
        return str(error)
    return f"{type(error).__name__}: {error}"


# Fungsi untuk merapikan hasil output agar mudah dibandingkan.
def _rapikan_output(teks):
    baris_bersih = [baris.strip() for baris in teks.strip().splitlines()]
    return "\n".join(baris_bersih)


# Fungsi untuk mencoba menjalankan kode sebelum pengguna mengirim jawaban.
# Hasil percobaan ditampilkan melalui fitur Test Run.
def preview_code(user_answer):
    if user_answer.strip() == "":
        return {"success": False, "output": "Kode masih kosong!"}

    if "input(" in user_answer:
        return {
            "success": False,
            "output": "Jangan gunakan input() di arena ini, langsung isi nilai variabel di dalam kode."
        }

    aman, pesan_aman = _cek_kode_aman(user_answer)
    if not aman:
        return {"success": False, "output": pesan_aman}

    try:
        penampung = io.StringIO()
        with redirect_stdout(penampung):
            _jalankan_exec_aman(user_answer, {})

        hasil = penampung.getvalue().strip()
        if hasil == "":
            hasil = "(Kode berjalan lancar tanpa output print)"
        return {"success": True, "output": hasil}

    except Exception as error:
        return {"success": False, "output": _terjemahkan_error(error)}


# Fungsi utama untuk memeriksa jawaban berdasarkan tingkat kesulitan.
def grade_answer(level, question_data, user_answer):
    level = level.lower().strip()
    # Level Noob: membandingkan pilihan pengguna dengan kunci jawaban.
    if level == "noob":
        kunci = question_data["answer"].strip().upper()
        jawaban = user_answer.strip().upper()

        if "." in kunci and kunci.split(".")[0].strip() in ["A", "B", "C", "D"]:
            kunci = kunci.split(".")[0].strip()
        if "." in jawaban and jawaban.split(".")[0].strip() in ["A", "B", "C", "D"]:
            jawaban = jawaban.split(".")[0].strip()

        if jawaban == kunci:
            return {"is_correct": True, "output": jawaban, "message": "Benar!"}
        return {"is_correct": False, "output": jawaban, "message": f"Salah, jawaban yang tepat adalah {kunci}."}

    # Level Pro: menjalankan kode dan membandingkan output dengan target.
    elif level == "pro":
        if user_answer.strip() == "":
            return {"is_correct": False, "output": "", "message": "Kode masih kosong!"}

        if "input(" in user_answer:
            return {
                "is_correct": False,
                "output": "",
                "message": "Jangan gunakan input(), langsung isi nilai variabel di dalam kode."
            }

        aman, pesan_aman = _cek_kode_aman(user_answer)
        if not aman:
            return {"is_correct": False, "output": "", "message": pesan_aman}

        try:
            penampung = io.StringIO()
            with redirect_stdout(penampung):
                _jalankan_exec_aman(user_answer, {})

            hasil_print = _rapikan_output(penampung.getvalue())
            target = _rapikan_output(question_data["expected_output"])

            if hasil_print == "":
                return {
                    "is_correct": False,
                    "output": "",
                    "message": "Tidak ada output! Pastikan kamu memanggil print()."
                }

            if hasil_print == target:
                return {"is_correct": True, "output": hasil_print, "message": "Output sesuai!"}
            return {
                "is_correct": False,
                "output": hasil_print,
                "message": f"Output belum sesuai.\nHasilmu: {hasil_print}\nTarget: {target}"
            }

        except Exception as error:
            return {"is_correct": False, "output": "", "message": _terjemahkan_error(error)}

    # Level Hacker: menjalankan fungsi dan menguji hasilnya menggunakan test case.
    elif level == "hacker":
        if user_answer.strip() == "":
            return {"is_correct": False, "output": "", "message": "Kode masih kosong!"}

        if "input(" in user_answer:
            return {
                "is_correct": False,
                "output": "",
                "message": "Jangan gunakan input() di dalam fungsi, gunakan parameter fungsi."
            }

        aman, pesan_aman = _cek_kode_aman(user_answer)
        if not aman:
            return {"is_correct": False, "output": "", "message": pesan_aman}

        try:
            ruang_kode = {}
            with redirect_stdout(io.StringIO()):
                _jalankan_exec_aman(user_answer, ruang_kode)

            nama_fungsi = question_data["function_name"]
            if nama_fungsi not in ruang_kode or not callable(ruang_kode[nama_fungsi]):
                return {
                    "is_correct": False,
                    "output": "",
                    "message": f"Fungsi '{nama_fungsi}' tidak ditemukan!"
                }

            fungsi_pemain = ruang_kode[nama_fungsi]
            daftar_tes = question_data["test_cases"]
            total_tes = len(daftar_tes)
            lolos = 0

            for nomor, case in enumerate(daftar_tes, start=1):
                angka_input = case["inputs"]
                target = case["expected"]
                with redirect_stdout(io.StringIO()):
                    hasil = _jalankan_fungsi_aman(fungsi_pemain, angka_input)

                if hasil is None and target is not None:
                    return {
                        "is_correct": False,
                        "output": f"Lolos {lolos}/{total_tes} pengujian (None)",
                        "message": f"Lolos {lolos}/{total_tes} pengujian. Tes #{nomor} mengembalikan None (gunakan 'return', bukan 'print()')."
                    }

                if hasil != target:
                    return {
                        "is_correct": False,
                        "output": f"Lolos {lolos}/{total_tes} pengujian -> {hasil}",
                        "message": f"Lolos {lolos}/{total_tes} pengujian. Gagal pada tes #{nomor} dengan input {angka_input}: hasilmu {hasil}, seharusnya {target}."
                    }

                lolos += 1

            return {
                "is_correct": True,
                "output": f"Lolos {lolos}/{total_tes} pengujian!",
                "message": f"Sempurna! Lolos {lolos}/{total_tes} pengujian."
            }

        except Exception as error:
            return {"is_correct": False, "output": "", "message": _terjemahkan_error(error)}