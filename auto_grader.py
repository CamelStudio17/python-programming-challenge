import io
from contextlib import redirect_stdout


def preview_code(user_answer):
    if user_answer.strip() == "":
        return {"success": False, "output": "Kode masih kosong!"}

    if "input(" in user_answer:
        return {
            "success": False,
            "output": "Jangan gunakan input() di arena ini, langsung isi nilai variabel di dalam kode."
        }

    try:
        penampung = io.StringIO()
        with redirect_stdout(penampung):
            exec(user_answer, {})

        hasil = penampung.getvalue().strip()
        if hasil == "":
            hasil = "(Kode berjalan lancar tanpa output print)"
        return {"success": True, "output": hasil}

    except Exception as error:
        return {"success": False, "output": f"Kode Error: {error}"}


def grade_answer(level, question_data, user_answer):
    level = level.lower().strip()

    if level == "noob":
        kunci = question_data["answer"].strip().upper()
        jawaban = user_answer.strip().upper()

        if "." in kunci:
            kunci = kunci.split(".")[0].strip()
        if "." in jawaban:
            jawaban = jawaban.split(".")[0].strip()

        if jawaban == kunci:
            return {"is_correct": True, "output": jawaban, "message": "Benar!"}
        else:
            return {"is_correct": False, "output": jawaban, "message": f"Salah, harusnya {kunci}"}

    elif level == "pro":
        if user_answer.strip() == "":
            return {"is_correct": False, "output": "", "message": "Kode masih kosong!"}

        if "input(" in user_answer:
            return {
                "is_correct": False,
                "output": "",
                "message": "Jangan gunakan input(), langsung isi nilai variabel di dalam kode."
            }

        try:
            penampung = io.StringIO()
            with redirect_stdout(penampung):
                exec(user_answer, {})

            hasil_print = penampung.getvalue().strip()
            target = question_data["expected_output"].strip()

            if hasil_print == "":
                return {
                    "is_correct": False,
                    "output": "",
                    "message": "Tidak ada output! Pastikan kamu memanggil print()."
                }

            if hasil_print == target:
                return {"is_correct": True, "output": hasil_print, "message": "Output sesuai!"}
            else:
                return {
                    "is_correct": False,
                    "output": hasil_print,
                    "message": f"Output salah. Hasilmu: {hasil_print} | Seharusnya: {target}"
                }

        except Exception as error:
            return {"is_correct": False, "output": "", "message": f"Kode Error: {error}"}

    elif level == "hacker":
        if user_answer.strip() == "":
            return {"is_correct": False, "output": "", "message": "Kode masih kosong!"}

        if "input(" in user_answer:
            return {
                "is_correct": False,
                "output": "",
                "message": "Jangan gunakan input() di dalam fungsi, gunakan parameter fungsi."
            }

        try:
            ruang_kode = {}
            with redirect_stdout(io.StringIO()):
                exec(user_answer, ruang_kode)

            nama_fungsi = question_data["function_name"]
            if nama_fungsi not in ruang_kode:
                return {
                    "is_correct": False,
                    "output": "",
                    "message": f"Fungsi '{nama_fungsi}' tidak ditemukan!"
                }

            fungsi_pemain = ruang_kode[nama_fungsi]

            for case in question_data["test_cases"]:
                angka_input = case["inputs"]
                target = case["expected"]
                with redirect_stdout(io.StringIO()):
                    hasil = fungsi_pemain(*angka_input)

                if hasil is None and target is not None:
                    return {
                        "is_correct": False,
                        "output": "None",
                        "message": "Fungsimu mengembalikan None. Pastikan pakai 'return', bukan 'print()'!"
                    }

                if hasil != target:
                    return {
                        "is_correct": False,
                        "output": str(hasil),
                        "message": f"Gagal pada input {angka_input}. Hasilmu {hasil}, harusnya {target}"
                    }

            return {"is_correct": True, "output": "Semua tes lolos!", "message": "Sempurna!"}

        except Exception as error:
            return {"is_correct": False, "output": "", "message": f"Kode Error: {error}"}