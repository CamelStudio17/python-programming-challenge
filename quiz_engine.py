import json
import random
from datetime import datetime
from auto_grader import grade_answer, preview_code


class QuizEngine:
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

        self.max_hints = 3
        self.hints_used = 0
        self.hint_terpakai = False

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

        self.max_hints = 3
        self.hints_used = 0
        self.hint_terpakai = False

        with open(self.question_file, "r", encoding="utf-8") as file:
            semua_soal = json.load(file)

        daftar_soal = semua_soal.get(self.level, [])
        jumlah_ambil = min(5, len(daftar_soal))
        self.soal_terpilih = random.sample(daftar_soal, jumlah_ambil)

        return self.soal_terpilih[0] if self.soal_terpilih else {}

    def test_run_code(self, user_answer: str) -> dict:
        return preview_code(user_answer)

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

        self.hints_used += 1
        self.hint_terpakai = True

        return {
            "success": True,
            "hint": self._ambil_teks_hint(soal),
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
            if "." in kunci:
                kunci = kunci.split(".")[0].strip()
            opsi_salah = [h for h in ["A", "B", "C", "D"] if h != kunci]
            eliminasi = random.choice(opsi_salah) if opsi_salah else ""
            return f"Eliminasi: Jawaban bukan opsi {eliminasi}."
        elif self.level == "pro":
            return f"Pastikan output yang dicetak persis: {soal.get('expected_output', '')}"
        else:
            return f"Pastikan fungsi '{soal.get('function_name', '')}' menggunakan 'return' untuk mengembalikan hasil."

    def _hitung_poin_kecepatan(self, time_taken: float) -> int:
        pengali_level = {"noob": 1, "pro": 3, "hacker": 6}
        faktor = pengali_level.get(self.level, 1)

        if time_taken <= 5 * faktor:
            return 10
        elif time_taken <= 10 * faktor:
            return 6
        elif time_taken <= 20 * faktor:
            return 3
        return 0

    def submit_answer(self, user_answer: str, time_taken: float) -> dict:
        soal_sekarang = self.soal_terpilih[self.index_soal]
        hasil_cek = grade_answer(self.level, soal_sekarang, user_answer)

        self.total_dijawab += 1
        self.waktu_per_soal.append(time_taken)

        bonus_speed = 0
        combo_bonus = 0

        if hasil_cek["is_correct"]:
            self.benar_count += 1
            self.skor_dasar += 20
            self.sisa_waktu += 20
            bonus_speed = self._hitung_poin_kecepatan(time_taken)
            self.speed_points += bonus_speed

            self.streak += 1
            if self.streak > self.max_streak:
                self.max_streak = self.streak

            if self.streak % 3 == 0:
                combo_bonus = 10
                self.speed_points += combo_bonus
                self.sisa_waktu += 15
        else:
            self.nyawa -= 1
            self.streak = 0
            self.soal_salah.append(soal_sekarang.get("id", f"Soal {self.index_soal + 1}"))

        self.index_soal += 1
        self.hint_terpakai = False

        game_over = (self.nyawa <= 0) or (self.sisa_waktu <= 0) or (self.index_soal >= len(self.soal_terpilih))
        soal_berikutnya = None if game_over else self.soal_terpilih[self.index_soal]

        return {
            "is_correct": hasil_cek["is_correct"],
            "output": hasil_cek["output"],
            "message": hasil_cek["message"],
            "bonus_speed": bonus_speed,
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

    def _tentukan_grade(self) -> str:
        if self.skor_dasar == 100:
            if self.speed_points >= 50:
                return "S"
            elif self.speed_points >= 30:
                return "A+"
            elif self.speed_points >= 15:
                return "A"
            return "A-"
        elif self.skor_dasar == 80:
            if self.speed_points >= 24:
                return "B+"
            elif self.speed_points >= 10:
                return "B"
            return "B-"
        elif self.skor_dasar == 60:
            if self.speed_points >= 15:
                return "C+"
            return "C"
        return "D"

    def get_final_result(self) -> dict:
        akurasi = round((self.benar_count / self.total_dijawab) * 100, 1) if self.total_dijawab > 0 else 0.0
        rata_waktu = round(sum(self.waktu_per_soal) / len(self.waktu_per_soal), 2) if self.waktu_per_soal else 0.0
        tanggal_main = datetime.now().strftime("%d %b %Y")
        total_skor = self.skor_dasar + self.speed_points

        hasil_akhir = {
            "username": self.username,
            "level": self.level,
            "skor_dasar": self.skor_dasar,
            "speed_points": self.speed_points,
            "score": total_skor,
            "grade": self._tentukan_grade(),
            "date": tanggal_main,
            "mission_date": tanggal_main,
            "akurasi": akurasi,
            "rata_rata_waktu": rata_waktu,
            "max_streak": self.max_streak,
            "soal_salah": self.soal_salah
        }

        data_lama = self.get_leaderboard(limit=0)
        data_lama.append(hasil_akhir)
        with open(self.leaderboard_file, "w", encoding="utf-8") as file:
            json.dump(data_lama, file, indent=2)

        return hasil_akhir

    def get_leaderboard(self, level_filter="all", limit=10) -> list:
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