import json
import random
from auto_grader import grade_answer


class QuizEngine:
    def __init__(self, question_file="data/questions.json", leaderboard_file="data/leaderboard.json"):
        self.question_file = question_file
        self.leaderboard_file = leaderboard_file

        # Status permainan awal
        self.username = ""
        self.level = "noob"
        self.soal_terpilih = []
        self.index_soal = 0
        self.skor_dasar = 0
        self.speed_points = 0
        self.nyawa = 2
        self.sisa_waktu = 300  # 5 menit = 300 detik

    def start_game(self, username: str, level: str) -> dict:
        """Memulai sesi baru, mengacak 5 soal dari JSON, dan mereset skor/nyawa/waktu."""
        self.username = username.strip() or "Player"
        self.level = level.lower().strip()
        self.index_soal = 0
        self.skor_dasar = 0
        self.speed_points = 0
        self.nyawa = 2
        self.sisa_waktu = 300

        with open(self.question_file, "r", encoding="utf-8") as file:
            semua_soal = json.load(file)

        daftar_soal = semua_soal.get(self.level, [])
        jumlah_ambil = min(5, len(daftar_soal))
        self.soal_terpilih = random.sample(daftar_soal, jumlah_ambil)

        return self.soal_terpilih[0] if self.soal_terpilih else {}

    def _hitung_poin_kecepatan(self, time_taken: float) -> int:
        """Menghitung bonus poin kecepatan sesuai pengali batas waktu tiap level."""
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
        """Memeriksa jawaban lewat auto_grader, memperbarui skor/nyawa/waktu, dan lanjut soal."""
        soal_sekarang = self.soal_terpilih[self.index_soal]
        hasil_cek = grade_answer(self.level, soal_sekarang, user_answer)

        bonus_speed = 0
        if hasil_cek["is_correct"]:
            self.skor_dasar += 20
            self.sisa_waktu += 20
            bonus_speed = self._hitung_poin_kecepatan(time_taken)
            self.speed_points += bonus_speed
        else:
            self.nyawa -= 1

        self.index_soal += 1
        game_over = (self.nyawa <= 0) or (self.sisa_waktu <= 0) or (self.index_soal >= len(self.soal_terpilih))
        soal_berikutnya = None if game_over else self.soal_terpilih[self.index_soal]

        return {
            "is_correct": hasil_cek["is_correct"],
            "output": hasil_cek["output"],
            "message": hasil_cek["message"],
            "bonus_speed": bonus_speed,
            "skor_dasar": self.skor_dasar,
            "speed_points": self.speed_points,
            "nyawa": self.nyawa,
            "sisa_waktu": self.sisa_waktu,
            "game_over": game_over,
            "next_question": soal_berikutnya
        }

    def _tentukan_grade(self) -> str:
        """Menentukan predikat S, A+ sampai D dari kombinasi skor dasar dan poin kecepatan."""
        if self.skor_dasar == 100:
            if self.speed_points == 50:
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
        """Mengembalikan rekap akhir dan menyimpannya ke data/leaderboard.json."""
        hasil_akhir = {
            "username": self.username,
            "level": self.level,
            "skor_dasar": self.skor_dasar,
            "speed_points": self.speed_points,
            "grade": self._tentukan_grade()
        }

        try:
            with open(self.leaderboard_file, "r", encoding="utf-8") as file:
                data_lama = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            data_lama = []

        data_lama.append(hasil_akhir)
        with open(self.leaderboard_file, "w", encoding="utf-8") as file:
            json.dump(data_lama, file, indent=2)

        return hasil_akhir


if __name__ == "__main__":
    engine = QuizEngine()
    engine.username = "Abner"
    engine.level = "noob"
    engine.soal_terpilih = [
        {"id": f"N{i}", "question": "Tes", "options": ["A. 1"], "answer": "A"}
        for i in range(1, 6)
    ]

    for _ in range(5):
        engine.submit_answer("A", time_taken=4.0)

    print("Hasil Akhir:", engine.get_final_result())