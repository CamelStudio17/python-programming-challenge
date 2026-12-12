# Mengimpor modul untuk membaca dan menyimpan data JSON,
# mengelola file, mengacak soal, serta mencatat tanggal permainan.
import json 
import os
import random
from datetime import datetime

# Mengimpor fungsi pemeriksa jawaban dan uji coba kode.
from auto_grader import grade_answer, preview_code


# Konfigurasi skor, bonus, dan penalti untuk setiap tingkat kesulitan.
KONFIG_LEVEL = {
    "noob": {
        "skor_soal": 20,
        "batas_cepat": (12, 25, 40),
        "poin_cepat": (10, 6, 3),
        "bonus_waktu": 15,
        "bonus_akurasi": 3,
        "penalti_hint": 15,
        "bonus_kombo_poin": 10,
        "bonus_kombo_waktu": 15,
        "bonus_nyawa_utuh": 15,
    },
    "pro": {
        "skor_soal": 30,
        "batas_cepat": (35, 65, 100),
        "poin_cepat": (15, 10, 5),
        "bonus_waktu": 25,
        "bonus_akurasi": 5,
        "penalti_hint": 20,
        "bonus_kombo_poin": 15,
        "bonus_kombo_waktu": 20,
        "bonus_nyawa_utuh": 20,
    },
    "hacker": {
        "skor_soal": 40,
        "batas_cepat": (60, 110, 160),
        "poin_cepat": (20, 14, 7),
        "bonus_waktu": 35,
        "bonus_akurasi": 8,
        "penalti_hint": 25,
        "bonus_kombo_poin": 20,
        "bonus_kombo_waktu": 25,
        "bonus_nyawa_utuh": 25,
    },
}

# Class utama yang mengatur logika dan jalannya permainan PyChallenge.
class QuizEngine:
    _riwayat_global = {"noob": set(), "pro": set(), "hacker": set()}
    _ronde_terakhir_global = {"noob": set(), "pro": set(), "hacker": set()}

     # Fungsi untuk menginisialisasi data awal permainan.
    def __init__(self, question_file="data/questions.json", leaderboard_file="data/leaderboard.json"):
        self.question_file = question_file
        self.leaderboard_file = leaderboard_file

        self.username = ""
        self.level = "noob"
        self.soal_terpilih = []
        self.index_soal = 0
        self.skor_dasar = 0
        self.speed_points = 0
        self.nyawa = 2
        self.sisa_waktu = 300

        self.streak = 0
        self.max_streak = 0
        self.benar_count = 0
        self.total_dijawab = 0
        self.waktu_per_soal = []
        self.soal_salah = []
        self.riwayat_jawaban = []
        self.bonus_nyawa_utuh = 0

        self.max_hints = 3
        self.hints_used = 0
        self.hint_terpakai = False

        self._pastikan_file_leaderboard()

    def _konfig_aktif(self) -> dict:
        return KONFIG_LEVEL.get(self.level, KONFIG_LEVEL["noob"])

    # Memastikan file leaderboard tersedia dan memiliki format JSON yang benar.
    def _pastikan_file_leaderboard(self):
        folder = os.path.dirname(self.leaderboard_file)
        if folder and not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)

        if not os.path.exists(self.leaderboard_file):
            with open(self.leaderboard_file, "w", encoding="utf-8") as file:
                json.dump([], file, indent=2)
            return

        try:
            with open(self.leaderboard_file, "r", encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, list):
                raise ValueError("Format leaderboard bukan list")
        except (json.JSONDecodeError, ValueError):
            with open(self.leaderboard_file, "w", encoding="utf-8") as file:
                json.dump([], file, indent=2)

    # Memeriksa kelengkapan data soal sesuai format masing-masing level.
    def _validasi_daftar_soal(self, daftar_soal: list, level: str) -> list:
        soal_valid = []
        if not isinstance(daftar_soal, list):
            return soal_valid

        for soal in daftar_soal:
            if not isinstance(soal, dict):
                continue
            if not isinstance(soal.get("question"), str) or not soal["question"].strip():
                continue

            if level == "noob":
                opsi = soal.get("options")
                kunci = soal.get("answer")
                if isinstance(opsi, list) and len(opsi) >= 2 and isinstance(kunci, str) and kunci.strip():
                    soal_valid.append(soal)
            elif level == "pro":
                target = soal.get("expected_output")
                if isinstance(target, str) and target.strip():
                    soal_valid.append(soal)
            elif level == "hacker":
                nama_fungsi = soal.get("function_name")
                tes = soal.get("test_cases")
                if (
                    isinstance(nama_fungsi, str)
                    and nama_fungsi.strip()
                    and isinstance(tes, list)
                    and len(tes) > 0
                    and all(
                        isinstance(t, dict) and isinstance(t.get("inputs"), list) and "expected" in t
                        for t in tes
                    )
                ):
                    soal_valid.append(soal)

        return soal_valid

    def _kunci_unik_soal(self, soal: dict) -> str:
        soal_id = str(soal.get("id", "")).strip()
        if soal_id:
            return soal_id
        return str(soal.get("question", "")).strip()

    # Menghapus soal yang memiliki ID atau pertanyaan duplikat.
    def _deduplikasi_soal(self, daftar_soal: list) -> list:
        hasil = []
        terlihat = set()
        for soal in daftar_soal:
            kunci = self._kunci_unik_soal(soal)
            if kunci and kunci not in terlihat:
                terlihat.add(kunci)
                hasil.append(soal)
        return hasil

     # Memilih soal secara acak agar setiap sesi permainan bervariasi.
    def _pilih_soal_acak(self, daftar_soal: list, jumlah_ambil: int) -> list:
        if jumlah_ambil <= 0 or not daftar_soal:
            return []

        terpakai = self._riwayat_global.setdefault(self.level, set())
        ronde_lalu = self._ronde_terakhir_global.setdefault(self.level, set())

        belum_dipakai = [s for s in daftar_soal if self._kunci_unik_soal(s) not in terpakai]

        if len(belum_dipakai) >= jumlah_ambil:
            terpilih = random.sample(belum_dipakai, jumlah_ambil)
        else:
            terpilih = list(belum_dipakai)
            kunci_terpilih = {self._kunci_unik_soal(s) for s in terpilih}
            sisa_butuh = jumlah_ambil - len(terpilih)

            kandidat_ulang = [
                s for s in daftar_soal
                if self._kunci_unik_soal(s) not in kunci_terpilih
                and self._kunci_unik_soal(s) not in ronde_lalu
            ]
            if len(kandidat_ulang) < sisa_butuh:
                kandidat_ulang = [
                    s for s in daftar_soal
                    if self._kunci_unik_soal(s) not in kunci_terpilih
                ]

            terpilih.extend(random.sample(kandidat_ulang, min(sisa_butuh, len(kandidat_ulang))))
            terpakai.clear()

        random.shuffle(terpilih)

        kunci_baru = {self._kunci_unik_soal(s) for s in terpilih}
        terpakai.update(kunci_baru)
        self._ronde_terakhir_global[self.level] = kunci_baru

        return terpilih

    # Memulai permainan, mengatur ulang status pemain,
    # membaca bank soal, dan mengambil maksimal lima soal.
    def start_game(self, username: str, level: str) -> dict:
        self.username = username.strip() or "Player"
        self.level = level.lower().strip()
        self.index_soal = 0
        self.skor_dasar = 0
        self.speed_points = 0
        self.nyawa = 2
        self.sisa_waktu = 300

        self.streak = 0
        self.max_streak = 0
        self.benar_count = 0
        self.total_dijawab = 0
        self.waktu_per_soal = []
        self.soal_salah = []
        self.riwayat_jawaban = []
        self.bonus_nyawa_utuh = 0

        self.max_hints = 3
        self.hints_used = 0
        self.hint_terpakai = False

        if not os.path.exists(self.question_file):
            raise FileNotFoundError(f"File bank soal '{self.question_file}' tidak ditemukan.")

        try:
            with open(self.question_file, "r", encoding="utf-8") as file:
                semua_soal = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError(f"Format JSON pada '{self.question_file}' rusak: {error}")

        if not isinstance(semua_soal, dict):
            raise ValueError("Struktur utama questions.json harus berupa dictionary.")

        daftar_mentah = semua_soal.get(self.level, [])
        daftar_soal = self._deduplikasi_soal(self._validasi_daftar_soal(daftar_mentah, self.level))
        jumlah_ambil = min(5, len(daftar_soal))

        self.soal_terpilih = self._pilih_soal_acak(daftar_soal, jumlah_ambil)

        return self.soal_terpilih[0] if self.soal_terpilih else {}

    # Mengirim kode pengguna ke auto_grader untuk dicoba dijalankan.
    def test_run_code(self, user_answer: str) -> dict:
        return preview_code(user_answer)

    # Mengambil petunjuk soal dan menerapkan aturan penggunaan hint.
    def use_hint(self) -> dict:
        if not self.soal_terpilih or self.index_soal >= len(self.soal_terpilih):
            return {
                "success": False,
                "hint": "Tidak ada soal aktif.",
                "hints_used": self.hints_used,
                "max_hints": self.max_hints,
                "sisa_waktu": self.sisa_waktu,
                "speed_points": self.speed_points
            }

        soal = self.soal_terpilih[self.index_soal]

        if self.hint_terpakai:
            return {
                "success": True,
                "hint": self._ambil_teks_hint(soal),
                "hints_used": self.hints_used,
                "max_hints": self.max_hints,
                "sisa_waktu": self.sisa_waktu,
                "speed_points": self.speed_points
            }

        if self.hints_used >= self.max_hints:
            return {
                "success": False,
                "hint": f"Kuota petunjuk ({self.hints_used}/{self.max_hints}) untuk level ini sudah habis.",
                "hints_used": self.hints_used,
                "max_hints": self.max_hints,
                "sisa_waktu": self.sisa_waktu,
                "speed_points": self.speed_points
            }

        penalti_waktu = self._konfig_aktif()["penalti_hint"]
        self.hints_used += 1
        self.hint_terpakai = True
        self.sisa_waktu = max(1, self.sisa_waktu - penalti_waktu)

        teks_hint = self._ambil_teks_hint(soal)
        return {
            "success": True,
            "hint": f"{teks_hint} (-{penalti_waktu} detik)",
            "hints_used": self.hints_used,
            "max_hints": self.max_hints,
            "sisa_waktu": self.sisa_waktu,
            "speed_points": self.speed_points
        }

    def _ambil_teks_hint(self, soal: dict) -> str:
        if "hint" in soal and soal["hint"]:
            return soal["hint"]

        if self.level == "noob":
            kunci = soal.get("answer", "").strip().upper()
            if "." in kunci and kunci.split(".")[0].strip() in ["A", "B", "C", "D"]:
                kunci = kunci.split(".")[0].strip()
            opsi_salah = [h for h in ["A", "B", "C", "D"] if h != kunci]
            eliminasi = random.choice(opsi_salah) if opsi_salah else ""
            return f"Eliminasi: Jawaban bukan opsi {eliminasi}."
        elif self.level == "pro":
            return f"Pastikan output yang dicetak persis: {soal.get('expected_output', '')}"
        else:
            return f"Pastikan fungsi '{soal.get('function_name', '')}' menggunakan 'return' untuk mengembalikan hasil."

    def _kunci_jawaban_soal(self, soal: dict) -> str:
        if self.level == "noob":
            kunci_mentah = str(soal.get("answer", "")).strip()
            huruf = kunci_mentah.split(".")[0].strip().upper() if "." in kunci_mentah else kunci_mentah.upper()
            for opsi in soal.get("options", []):
                opsi_str = str(opsi).strip()
                if opsi_str.upper().startswith(f"{huruf}.") or opsi_str.upper() == kunci_mentah.upper():
                    return opsi_str
            return kunci_mentah

        solusi = str(soal.get("solution") or soal.get("solution_code") or "").strip()
        if solusi:
            return solusi

        if self.level == "pro":
            return str(soal.get("expected_output", "")).strip()

        nama_fungsi = str(soal.get("function_name", ""))
        kasus = soal.get("test_cases", [])
        baris_tes = [
            f"{nama_fungsi}({', '.join(repr(x) for x in t.get('inputs', []))})  ->  {t.get('expected')!r}"
            for t in kasus
        ]
        return "\n".join(baris_tes)

    def _info_pengujian_soal(self, soal: dict) -> str:
        if self.level == "pro":
            return str(soal.get("expected_output", "")).strip()
        if self.level == "hacker":
            nama_fungsi = str(soal.get("function_name", ""))
            kasus = soal.get("test_cases", [])
            return "\n".join(
                f"{nama_fungsi}({', '.join(repr(x) for x in t.get('inputs', []))})  ->  {t.get('expected')!r}"
                for t in kasus
            )
        return ""

    def _buat_penjelasan_edukatif(self, soal: dict, user_answer: str, hasil_cek: dict, terjawab: bool = True) -> str:
        penjelasan_kustom = str(soal.get("explanation") or soal.get("pembahasan") or "").strip()
        if penjelasan_kustom:
            return penjelasan_kustom

        hint = str(soal.get("hint", "")).strip()
        benar = bool(hasil_cek.get("is_correct", False))
        pesan_cek = str(hasil_cek.get("message", "")).strip()

        if self.level == "noob":
            kunci = self._kunci_jawaban_soal(soal)
            bagian = [f"Jawaban yang tepat adalah '{kunci}'."]
            if hint:
                bagian.append(f"Konsep utama: {hint}")
            if not terjawab:
                bagian.append("Soal ini belum sempat terjawab karena sesi misi berakhir lebih dulu.")
            elif not benar and user_answer.strip():
                bagian.append(f"Pilihan '{user_answer.strip()}' belum sesuai dengan logika atau sintaks Python yang diminta pada soal.")
            return " ".join(bagian)

        if self.level == "pro":
            target = str(soal.get("expected_output", "")).strip()
            bagian = [f"Program harus menghasilkan keluaran persis '{target}' melalui fungsi print()."]
            if hint:
                bagian.append(f"Petunjuk perbaikan: {hint}")
            if terjawab and not benar and pesan_cek:
                bagian.append(f"Evaluasi kode terakhir: {pesan_cek.splitlines()[0]}")
            return " ".join(bagian)

        nama_fungsi = str(soal.get("function_name", ""))
        jumlah_tes = len(soal.get("test_cases", []))
        bagian = [
            f"Fungsi '{nama_fungsi}' harus memproses parameter input lalu mengembalikan hasil menggunakan pernyataan 'return' agar lolos seluruh {jumlah_tes} pengujian."
        ]
        if hint:
            bagian.append(f"Pendekatan algoritma: {hint}")
        if terjawab and not benar and pesan_cek:
            bagian.append(f"Evaluasi kode terakhir: {pesan_cek.splitlines()[0]}")
        return " ".join(bagian)

    def _rekam_item_pembahasan(self, nomor: int, soal: dict, user_answer: str, hasil_cek: dict,
                               terjawab: bool, waktu: float = None, hint_dipakai: bool = False) -> dict:
        return {
            "nomor": nomor,
            "id": soal.get("id", f"Soal {nomor}"),
            "level": self.level,
            "question": soal.get("question", ""),
            "code_snippet": soal.get("code_snippet", ""),
            "starter_code": soal.get("starter_code", ""),
            "is_correct": bool(hasil_cek.get("is_correct", False)),
            "terjawab": terjawab,
            "user_answer": user_answer,
            "kunci_jawaban": self._kunci_jawaban_soal(soal),
            "info_pengujian": self._info_pengujian_soal(soal),
            "output_user": hasil_cek.get("output", ""),
            "waktu": round(waktu, 1) if waktu is not None else None,
            "hint_dipakai": hint_dipakai,
            "hint_teks": str(soal.get("hint", "")).strip(),
            "penjelasan": self._buat_penjelasan_edukatif(soal, user_answer, hasil_cek, terjawab),
        }

    def _hitung_poin_kecepatan(self, time_taken: float) -> int:
        konfig = self._konfig_aktif()
        batas_1, batas_2, batas_3 = konfig["batas_cepat"]
        poin_1, poin_2, poin_3 = konfig["poin_cepat"]

        if time_taken <= batas_1:
            return poin_1
        elif time_taken <= batas_2:
            return poin_2
        elif time_taken <= batas_3:
            return poin_3
        return 0

    # Memeriksa jawaban dan memperbarui skor, waktu, nyawa, serta combo.
    def submit_answer(self, user_answer: str, time_taken: float) -> dict:
        soal_sekarang = self.soal_terpilih[self.index_soal]
        hasil_cek = grade_answer(self.level, soal_sekarang, user_answer)
        konfig = self._konfig_aktif()
        hint_soal_ini = self.hint_terpakai

        self.total_dijawab += 1
        self.waktu_per_soal.append(time_taken)

        bonus_speed = 0
        bonus_akurasi = 0
        combo_bonus = 0
        pesan_hasil = hasil_cek["message"]

        if hasil_cek["is_correct"]:
            self.benar_count += 1
            self.skor_dasar += konfig["skor_soal"]
            self.sisa_waktu += konfig["bonus_waktu"]

            bonus_speed = self._hitung_poin_kecepatan(time_taken)
            if not hint_soal_ini:
                bonus_akurasi = konfig["bonus_akurasi"]

            self.speed_points += bonus_speed + bonus_akurasi

            self.streak += 1
            if self.streak > self.max_streak:
                self.max_streak = self.streak

            if self.streak % 3 == 0:
                combo_bonus = konfig["bonus_kombo_poin"]
                self.speed_points += combo_bonus
                self.sisa_waktu += konfig["bonus_kombo_waktu"]

            if bonus_akurasi > 0:
                pesan_hasil += f"\nBonus mandiri tanpa petunjuk: +{bonus_akurasi} poin"
        else:
            self.nyawa -= 1
            self.streak = 0
            self.soal_salah.append(soal_sekarang.get("id", f"Soal {self.index_soal + 1}"))

        self.riwayat_jawaban.append(
            self._rekam_item_pembahasan(
                nomor=self.index_soal + 1,
                soal=soal_sekarang,
                user_answer=user_answer,
                hasil_cek=hasil_cek,
                terjawab=True,
                waktu=time_taken,
                hint_dipakai=hint_soal_ini,
            )
        )

        self.index_soal += 1
        self.hint_terpakai = False

        game_over = (self.nyawa <= 0) or (self.sisa_waktu <= 0) or (self.index_soal >= len(self.soal_terpilih))
        soal_berikutnya = None if game_over else self.soal_terpilih[self.index_soal]

        if game_over and self.nyawa == 2 and self.sisa_waktu > 0 and self.index_soal >= len(self.soal_terpilih):
            self.bonus_nyawa_utuh = konfig["bonus_nyawa_utuh"]
            self.speed_points += self.bonus_nyawa_utuh
            pesan_hasil += f"\nBonus nyawa utuh: +{self.bonus_nyawa_utuh} poin"

        return {
            "is_correct": hasil_cek["is_correct"],
            "output": hasil_cek["output"],
            "message": pesan_hasil,
            "bonus_speed": bonus_speed,
            "bonus_akurasi": bonus_akurasi,
            "combo_bonus": combo_bonus,
            "streak": self.streak,
            "skor_dasar": self.skor_dasar,
            "speed_points": self.speed_points,
            "score": self.skor_dasar + self.speed_points,
            "nyawa": self.nyawa,
            "sisa_waktu": self.sisa_waktu,
            "game_over": game_over,
            "next_question": soal_berikutnya
        }

    # Menentukan predikat akhir berdasarkan perolehan skor pemain.
    def _tentukan_grade(self, misi_tuntas: bool) -> str:
        konfig = self._konfig_aktif()
        jumlah_soal = max(1, len(self.soal_terpilih))
        skor_maks = (
            jumlah_soal * (konfig["skor_soal"] + konfig["poin_cepat"][0] + konfig["bonus_akurasi"])
            + (jumlah_soal // 3) * konfig["bonus_kombo_poin"]
            + konfig["bonus_nyawa_utuh"]
        )

        total_skor = self.skor_dasar + self.speed_points
        rasio = (total_skor / skor_maks) * 100 if skor_maks > 0 else 0.0

        if not misi_tuntas:
            return "C" if rasio >= 35 else "D"

        if rasio >= 88:
            return "S"
        elif rasio >= 78:
            return "A+"
        elif rasio >= 68:
            return "A"
        elif rasio >= 58:
            return "B+"
        elif rasio >= 48:
            return "B"
        elif rasio >= 35:
            return "C"
        return "D"

    # Menghitung hasil akhir permainan dan menyimpan riwayat skor.
    def get_final_result(self) -> dict:
        akurasi = round((self.benar_count / self.total_dijawab) * 100, 1) if self.total_dijawab > 0 else 0.0
        rata_waktu = round(sum(self.waktu_per_soal) / len(self.waktu_per_soal), 2) if self.waktu_per_soal else 0.0
        tanggal_main = datetime.now().strftime("%d %b %Y")
        total_skor = self.skor_dasar + self.speed_points

        misi_tuntas = (
            self.nyawa > 0
            and self.sisa_waktu > 0
            and self.index_soal >= len(self.soal_terpilih)
        )
        status_misi = "SELESAI" if misi_tuntas else "GAGAL"

        pembahasan_lengkap = list(self.riwayat_jawaban)
        for idx in range(len(pembahasan_lengkap), len(self.soal_terpilih)):
            soal_sisa = self.soal_terpilih[idx]
            pembahasan_lengkap.append(
                self._rekam_item_pembahasan(
                    nomor=idx + 1,
                    soal=soal_sisa,
                    user_answer="(Tidak sempat dijawab)",
                    hasil_cek={},
                    terjawab=False,
                    waktu=None,
                    hint_dipakai=False,
                )
            )

        data_lama = self.get_leaderboard(limit=0)
        skor_pribadi_lama = [
            r.get("score", r.get("skor_dasar", 0) + r.get("speed_points", 0))
            for r in data_lama
            if str(r.get("username", "")).casefold() == self.username.casefold()
            and str(r.get("level", "")).lower() == self.level
        ]
        rekor_sebelumnya = max(skor_pribadi_lama) if skor_pribadi_lama else 0
        is_new_high_score = total_skor > rekor_sebelumnya and total_skor > 0

        hasil_akhir = {
            "username": self.username,
            "level": self.level,
            "status_misi": status_misi,
            "skor_dasar": self.skor_dasar,
            "speed_points": self.speed_points,
            "score": total_skor,
            "grade": self._tentukan_grade(misi_tuntas),
            "date": tanggal_main,
            "mission_date": tanggal_main,
            "akurasi": akurasi,
            "rata_rata_waktu": rata_waktu,
            "max_streak": self.max_streak,
            "hints_used": self.hints_used,
            "bonus_nyawa_utuh": self.bonus_nyawa_utuh,
            "is_new_high_score": is_new_high_score,
            "rekor_sebelumnya": rekor_sebelumnya,
            "soal_salah": self.soal_salah,
            "pembahasan": pembahasan_lengkap,
        }

        catatan_simpan = {k: v for k, v in hasil_akhir.items() if k != "pembahasan"}
        data_lama.append(catatan_simpan)
        self._pastikan_file_leaderboard()
        with open(self.leaderboard_file, "w", encoding="utf-8") as file:
            json.dump(data_lama, file, indent=2)

        return hasil_akhir

    # Membaca data leaderboard, mengurutkan skor,
    # dan menampilkan peringkat pemain.
    def get_leaderboard(self, level_filter="all", limit=10) -> list:
        self._pastikan_file_leaderboard()
        try:
            with open(self.leaderboard_file, "r", encoding="utf-8") as file:
                records = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            records = []

        if level_filter != "all":
            records = [r for r in records if r.get("level", "").lower() == level_filter.lower()]

        records.sort(
            key=lambda x: (
                x.get("score", x.get("skor_dasar", 0) + x.get("speed_points", 0)),
                x.get("skor_dasar", 0)
            ),
            reverse=True
        )

        return records[:limit] if limit > 0 else records