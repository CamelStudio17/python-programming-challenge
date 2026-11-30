import io
from contextlib import redirect_stdout


def grade_answer(level, question_data, user_answer):
    level = level.lower().strip()

    # 1. level 1
    if level == "noob":
        kunci = question_data["answer"].strip().upper()
        jawaban = user_answer.strip().upper()

        # Ambil huruf depannya saja kalau jawaban berbentuk "A. teks opsi"
        if "." in jawaban:
            jawaban = jawaban.split(".")[0].strip()

        if jawaban == kunci:
            return {"is_correct": True, "output": jawaban, "message": "Benar!"}
        else:
            return {"is_correct": False, "output": jawaban, "message": f"Salah, harusnya {kunci}"}

    # 2. level 2 
    elif level == "pro":
        if user_answer.strip() == "":
            return {"is_correct": False, "output": "", "message": "Kode masih kosong!"}

        try:
            # Belokkan hasil print() agar masuk ke variabel 'penampung'
            penampung = io.StringIO()
            with redirect_stdout(penampung):
                exec(user_answer, {})

            hasil_print = penampung.getvalue().strip()
            target = question_data["expected_output"].strip()

            if hasil_print == target:
                return {"is_correct": True, "output": hasil_print, "message": "Output sesuai!"}
            else:
                return {
                    "is_correct": False,
                    "output": hasil_print,
                    "message": f"Output salah.\nHasilmu: {hasil_print}\nSeharusnya: {target}"
                }

        except Exception as error:
            # Kalau indentasi berantakan atau sintaks salah, otomatis masuk ke sini
            return {"is_correct": False, "output": "", "message": f"Kode Error: {error}"}

    # 3. level 3
    elif level == "hacker":
        if user_answer.strip() == "":
            return {"is_correct": False, "output": "", "message": "Kode masih kosong!"}

        try:
            # Simpan fungsi buatan pemain ke dalam dictionary 'ruang_kode'
            ruang_kode = {}
            exec(user_answer, ruang_kode)

            nama_fungsi = question_data["function_name"]
            if nama_fungsi not in ruang_kode:
                return {
                    "is_correct": False,
                    "output": "",
                    "message": f"Fungsi '{nama_fungsi}' tidak ditemukan!"
                }

            fungsi_pemain = ruang_kode[nama_fungsi]

            # Uji fungsi pemain dengan setiap angka di test_cases
            for case in question_data["test_cases"]:
                angka_input = case["inputs"]
                target = case["expected"]
                hasil = fungsi_pemain(*angka_input)

                if hasil != target:
                    return {
                        "is_correct": False,
                        "output": str(hasil),
                        "message": f"Gagal saat input {angka_input}. Hasilmu {hasil}, harusnya {target}"
                    }

            return {"is_correct": True, "output": "Semua tes lolos!", "message": "Sempurna!"}

        except Exception as error:
            return {"is_correct": False, "output": "", "message": f"Kode Error: {error}"}


# contoh tes untuk kode ini
if __name__ == "__main__":
    print(grade_answer("noob", {"answer": "A"}, "A"))
    print(grade_answer("pro", {"expected_output": "10"}, "print(5 + 5)"))
    print(grade_answer("hacker", {
        "function_name": "kali",
        "test_cases": [{"inputs": [3, 4], "expected": 12}]
    }, "def kali(a, b):\n    return a * b"))