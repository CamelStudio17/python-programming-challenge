import json
import time
import tkinter as tk
from tkinter import messagebox
from quiz_engine import QuizEngine


class ProgrammingChallengeApp:

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("PyChallenge | Python Programming Game")
        self.root.geometry("1200x750")
        self.root.minsize(950, 650)
        self.root.configure(bg="#0b1020")

        # ==============================
        # THEME COLORS
        # ==============================
        self.bg = "#0b1020"
        self.sidebar = "#10182b"
        self.panel = "#151f35"
        self.panel2 = "#1b2942"
        self.blue = "#3b82f6"
        self.purple = "#8b5cf6"
        self.green = "#22c55e"
        self.white = "#f8fafc"
        self.muted = "#94a3b8"
        self.border = "#263650"

        # ==============================
        # GAME ENGINE & STATE
        # ==============================
        self.engine = QuizEngine()
        self.username = ""
        self.level = "noob"
        self.selected_level = tk.StringVar(value="noob")

        self.current_question = None
        self.question_start_time = 0.0
        self.timer_id = None
        self.is_playing = False

        self.show_dashboard()

    # ==============================
    # HELPER FUNCTIONS
    # ==============================
    def stop_timer(self):
        self.is_playing = False
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

    def clear_screen(self):
        self.stop_timer()
        for widget in self.root.winfo_children():
            widget.destroy()

    def make_label(
        self, parent, text, size=11,
        color=None, bold=False, bg=None,
        wraplength=0, justify="left"
    ):
        return tk.Label(
            parent,
            text=text,
            font=("Segoe UI", size, "bold" if bold else "normal"),
            fg=color or self.white,
            bg=bg or self.bg,
            wraplength=wraplength,
            justify=justify
        )

    def make_button(
        self, parent, text, command,
        color=None, width=15
    ):
        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 10, "bold"),
            bg=color or self.blue,
            fg="white",
            activebackground=self.purple,
            activeforeground="white",
            relief="flat",
            bd=0,
            cursor="hand2",
            width=width,
            padx=12,
            pady=10
        )

    def make_card(self, parent, bg=None):
        return tk.Frame(
            parent,
            bg=bg or self.panel,
            highlightbackground=self.border,
            highlightthickness=1
        )

    # ==============================
    # SIDEBAR
    # ==============================
    def create_sidebar(self):
        sidebar = tk.Frame(self.root, bg=self.sidebar, width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        logo = tk.Frame(sidebar, bg=self.sidebar)
        logo.pack(fill="x", padx=22, pady=28)

        self.make_label(
            logo, "PyChallenge", 20,
            self.blue, True, self.sidebar
        ).pack(anchor="w")

        self.make_label(
            logo, "PYTHON LEARNING GAME", 8,
            self.muted, True, self.sidebar
        ).pack(anchor="w", pady=5)

        self.make_label(
            sidebar, "MENU", 9,
            self.muted, True, self.sidebar
        ).pack(anchor="w", padx=22, pady=(25, 10))

        menus = [
            ("▦   Dashboard", self.show_dashboard),
            ("⌨   Coding Arena", self.open_arena_from_menu),
            ("★   Leaderboard", self.show_leaderboard),
        ]

        for title, command in menus:
            btn = tk.Button(
                sidebar,
                text=title,
                command=command,
                font=("Segoe UI", 11),
                bg=self.sidebar,
                fg=self.white,
                activebackground=self.panel2,
                activeforeground=self.blue,
                anchor="w",
                relief="flat",
                bd=0,
                cursor="hand2",
                padx=22,
                pady=13
            )
            btn.pack(fill="x")

        bottom = tk.Frame(sidebar, bg=self.sidebar)
        bottom.pack(side="bottom", fill="x", padx=18, pady=25)

        self.make_label(
            bottom, f"PLAYER: {self.username or 'Guest'}", 9,
            self.green, True, self.sidebar
        ).pack(anchor="w")

        self.make_label(
            bottom, "Alpha Version (v0.1-alpha)", 9,
            self.muted, False, self.sidebar
        ).pack(anchor="w", pady=5)

    def open_arena_from_menu(self):
        if self.current_question is None:
            self.start_game()
        else:
            self.show_quiz_page()

    # ==============================
    # DASHBOARD
    # ==============================
    def show_dashboard(self):
        self.clear_screen()
        self.create_sidebar()

        content = tk.Frame(self.root, bg=self.bg)
        content.pack(side="left", fill="both", expand=True, padx=30, pady=15)

        header = tk.Frame(content, bg=self.bg)
        header.pack(fill="x", pady=(5, 25))

        self.make_label(header, "Overview", 21, self.white, True).pack(side="left")
        self.make_label(
            header, "PYTHON PROGRAMMING CHALLENGE",
            9, self.muted, True
        ).pack(side="right", pady=8)

        # Hero section
        hero = tk.Frame(
            content,
            bg="#182b50",
            highlightbackground="#31558c",
            highlightthickness=1
        )
        hero.pack(fill="x", pady=5)

        hero_inner = tk.Frame(hero, bg="#182b50")
        hero_inner.pack(fill="x", padx=30, pady=28)

        self.make_label(
            hero_inner, "LEVEL UP YOUR CODING SKILLS",
            9, "#93c5fd", True, "#182b50"
        ).pack(anchor="w")

        self.make_label(
            hero_inner, "Think. Code. Conquer.",
            27, self.white, True, "#182b50"
        ).pack(anchor="w", pady=(10, 5))

        self.make_label(
            hero_inner,
            "Uji kemampuan Python-mu melalui tantangan menarik dari level pemula hingga hacker.",
            11, "#cbd5e1", False, "#182b50"
        ).pack(anchor="w")

        self.make_button(
            hero_inner,
            "START CHALLENGE  →",
            self.start_game,
            self.blue,
            22
        ).pack(anchor="w", pady=(22, 0))

        # Statistics section
        self.make_label(
            content, "GAME INFORMATION",
            10, self.muted, True
        ).pack(anchor="w", pady=(25, 12))

        stats = tk.Frame(content, bg=self.bg)
        stats.pack(fill="x")

        stat_data = [
            ("24", "TOTAL QUESTIONS", self.blue),
            ("03", "DIFFICULTY LEVELS", self.purple),
            ("05", "QUESTIONS / SESSION", self.green)
        ]

        for number, description, color in stat_data:
            card = self.make_card(stats)
            card.pack(side="left", fill="both", expand=True, padx=(0, 12), ipady=13)

            self.make_label(card, number, 24, color, True, self.panel).pack(anchor="w", padx=18, pady=(12, 3))
            self.make_label(card, description, 8, self.muted, True, self.panel).pack(anchor="w", padx=18, pady=(0, 12))

        # Level selection
        self.make_label(
            content, "CHOOSE YOUR DIFFICULTY",
            10, self.muted, True
        ).pack(anchor="w", pady=(27, 12))

        levels_frame = tk.Frame(content, bg=self.bg)
        levels_frame.pack(fill="x")

        level_data = [
            ("noob", "01", "NOOB", "For beginners", "Multiple choice Python basics", self.green),
            ("pro", "02", "PRO", "Intermediate level", "Debug and fix code output", self.blue),
            ("hacker", "03", "HACKER", "Advanced level", "Build working Python functions", self.purple)
        ]

        for value, number, name, subtitle, desc, color in level_data:
            card = self.make_card(levels_frame)
            card.pack(side="left", fill="both", expand=True, padx=(0, 12), ipady=8)

            tk.Radiobutton(
                card,
                text="SELECT",
                variable=self.selected_level,
                value=value,
                bg=self.panel,
                fg=color,
                selectcolor=self.panel2,
                activebackground=self.panel,
                activeforeground=color,
                font=("Segoe UI", 9, "bold"),
                cursor="hand2"
            ).pack(anchor="e", padx=12, pady=8)

            self.make_label(card, number, 21, color, True, self.panel).pack(anchor="w", padx=16)
            self.make_label(card, name, 14, self.white, True, self.panel).pack(anchor="w", padx=16, pady=(5, 2))
            self.make_label(card, subtitle, 9, color, True, self.panel).pack(anchor="w", padx=16)
            self.make_label(card, desc, 8, self.muted, False, self.panel).pack(anchor="w", padx=16, pady=(5, 15))

        # Game rules
        rules = self.make_card(content)
        rules.pack(fill="x", pady=(22, 5))

        self.make_label(rules, "HOW TO PLAY", 11, self.white, True, self.panel).pack(anchor="w", padx=18, pady=(13, 7))

        rule_text = (
            "• Enter your username and choose one difficulty level.\n"
            "• Complete 5 random questions within 300 seconds.\n"
            "• Correct answer gives +20 seconds, +20 base points, and speed bonus.\n"
            "• Wrong answer reduces one life. You start with 2 lives."
        )
        self.make_label(rules, rule_text, 9, self.muted, False, self.panel).pack(anchor="w", padx=18, pady=(0, 15))

    # ==============================
    # START GAME
    # ==============================
    def launch_session(self):
        self.level = self.selected_level.get()
        try:
            self.current_question = self.engine.start_game(self.username, self.level)
        except Exception as err:
            messagebox.showerror("Error", f"Gagal memuat data soal:\n{err}")
            return

        if not self.current_question:
            messagebox.showwarning("Warning", "Bank soal untuk level ini masih kosong.")
            return

        self.show_quiz_page()

    def start_game(self):
        if not self.username:
            dialog = tk.Toplevel(self.root)
            dialog.title("Player Profile")
            dialog.geometry("360x230")
            dialog.configure(bg=self.panel)
            dialog.resizable(False, False)
            dialog.transient(self.root)
            dialog.grab_set()

            self.make_label(
                dialog, "ENTER YOUR USERNAME",
                13, self.white, True, self.panel
            ).pack(pady=(25, 12))

            entry = tk.Entry(
                dialog,
                font=("Segoe UI", 12),
                bg=self.bg,
                fg=self.white,
                insertbackground="white",
                relief="flat",
                width=25
            )
            entry.pack(ipady=8, padx=25)
            entry.focus_set()

            def save_username(event=None):
                name = entry.get().strip()
                if not name:
                    messagebox.showwarning(
                        "Warning",
                        "Username tidak boleh kosong!",
                        parent=dialog
                    )
                    return

                self.username = name
                dialog.destroy()
                self.launch_session()

            entry.bind("<Return>", save_username)

            self.make_button(
                dialog, "CONTINUE",
                save_username, self.blue, 18
            ).pack(pady=20)
        else:
            self.launch_session()

    # ==============================
    # QUIZ PAGE
    # ==============================
    def show_quiz_page(self):
        self.clear_screen()
        self.create_sidebar()

        content = tk.Frame(self.root, bg=self.bg)
        content.pack(side="left", fill="both", expand=True, padx=25, pady=20)

        # Top information
        top = tk.Frame(content, bg=self.bg)
        top.pack(fill="x", pady=(0, 15))

        self.make_label(top, "CODING ARENA", 20, self.white, True).pack(side="left")
        self.make_label(
            top, f"PLAYER: {self.username}  |  LEVEL: {self.level.upper()}",
            10, self.green, True
        ).pack(side="right")

        # Status cards
        status = tk.Frame(content, bg=self.bg)
        status.pack(fill="x", pady=(0, 15))

        self.stat_labels = {}
        status_items = [
            ("question", "QUESTION", "1 / 5", self.blue),
            ("time", "TIME LEFT", f"{self.engine.sisa_waktu}s", "#facc15"),
            ("lives", "LIVES", str(self.engine.nyawa), "#fb7185"),
            ("score", "SCORE", str(self.engine.skor_dasar), self.green)
        ]

        for key, title, value, color in status_items:
            card = self.make_card(status)
            card.pack(side="left", fill="both", expand=True, padx=(0, 8), ipady=6)

            self.make_label(card, title, 8, self.muted, True, self.panel).pack(pady=(8, 2))
            lbl = self.make_label(card, value, 15, color, True, self.panel)
            lbl.pack(pady=(0, 8))
            self.stat_labels[key] = lbl

        # Question panel
        question_card = self.make_card(content)
        question_card.pack(fill="x", pady=(0, 12))

        self.make_label(
            question_card, "QUESTION / INSTRUCTION",
            10, self.blue, True, self.panel
        ).pack(anchor="w", padx=18, pady=(12, 6))

        self.question_label = self.make_label(
            question_card, "", 11, self.white, False, self.panel, wraplength=860
        )
        self.question_label.pack(anchor="w", padx=18, pady=(0, 10))

        # Container khusus tombol pilihan ganda (untuk level Noob)
        self.options_frame = tk.Frame(question_card, bg=self.panel)
        self.options_frame.pack(fill="x", padx=18, pady=(0, 12))

        # Code editor / Answer box
        editor_title = (
            "YOUR ANSWER (Ketik huruf A / B / C / D atau klik tombol opsi di atas)"
            if self.level == "noob"
            else "YOUR PYTHON CODE (Edit kode di bawah lalu klik SUBMIT ANSWER)"
        )
        self.make_label(content, editor_title, 10, self.muted, True).pack(anchor="w", pady=(4, 6))

        editor_frame = tk.Frame(
            content,
            bg="#080d19",
            highlightbackground=self.border,
            highlightthickness=1
        )
        editor_frame.pack(fill="both", expand=True)

        self.answer_entry = tk.Text(
            editor_frame,
            font=("Consolas", 12),
            bg="#080d19",
            fg="#dbeafe",
            insertbackground="white",
            selectbackground="#334155",
            relief="flat",
            padx=15,
            pady=12,
            wrap="none",
            height=8
        )
        self.answer_entry.pack(fill="both", expand=True, padx=5, pady=5)

        # Output panel
        output = self.make_card(content)
        output.pack(fill="x", pady=10)

        self.make_label(output, "CONSOLE OUTPUT", 9, self.green, True, self.panel).pack(anchor="w", padx=15, pady=(8, 4))

        self.output_label = self.make_label(
            output, "Siap memeriksa jawabanmu...",
            9, self.muted, False, self.panel, wraplength=860
        )
        self.output_label.pack(anchor="w", padx=15, pady=(0, 10))

        # Submit button
        self.make_button(
            content,
            "SUBMIT ANSWER  →",
            self.submit_answer,
            self.blue,
            22
        ).pack(anchor="e", pady=4)

        self.load_question_to_ui()
        self.is_playing = True
        self.update_timer()

    def select_noob_option(self, letter):
        self.answer_entry.delete("1.0", "end")
        self.answer_entry.insert("1.0", letter)

    def load_question_to_ui(self):
        if not self.current_question:
            return

        total_q = len(self.engine.soal_terpilih)
        current_num = self.engine.index_soal + 1

        self.stat_labels["question"].config(text=f"{current_num} / {total_q}")
        self.stat_labels["time"].config(text=f"{self.engine.sisa_waktu}s")
        self.stat_labels["lives"].config(text=str(self.engine.nyawa))
        self.stat_labels["score"].config(text=str(self.engine.skor_dasar))

        self.question_label.config(text=self.current_question.get("question", ""))

        # Bersihkan opsi lama
        for w in self.options_frame.winfo_children():
            w.destroy()

        self.answer_entry.delete("1.0", "end")

        if self.level == "noob":
            options = self.current_question.get("options", [])
            for opt in options:
                huruf = opt.split(".")[0].strip() if "." in opt else opt[:1]
                btn = tk.Button(
                    self.options_frame,
                    text=opt,
                    command=lambda h=huruf: self.select_noob_option(h),
                    font=("Segoe UI", 10),
                    bg=self.panel2,
                    fg=self.white,
                    activebackground=self.blue,
                    activeforeground="white",
                    relief="flat",
                    anchor="w",
                    padx=12,
                    pady=6,
                    cursor="hand2"
                )
                btn.pack(fill="x", pady=3)
        else:
            starter = self.current_question.get("starter_code", "")
            self.answer_entry.insert("1.0", starter)

        self.question_start_time = time.time()

    def update_timer(self):
        if not self.is_playing:
            return

        self.engine.sisa_waktu -= 1
        if self.engine.sisa_waktu < 0:
            self.engine.sisa_waktu = 0

        if "time" in self.stat_labels:
            self.stat_labels["time"].config(text=f"{self.engine.sisa_waktu}s")

        if self.engine.sisa_waktu <= 0:
            self.stop_timer()
            self.finish_game("Waktu Habis!")
            return

        self.timer_id = self.root.after(1000, self.update_timer)

    # ==============================
    # SUBMIT ANSWER
    # ==============================
    def submit_answer(self):
        if not self.current_question:
            return

        answer = self.answer_entry.get("1.0", "end-1c").strip()
        if not answer:
            messagebox.showwarning("Warning", "Silakan masukkan jawaban terlebih dahulu!")
            return

        time_taken = round(time.time() - self.question_start_time, 2)
        result = self.engine.submit_answer(answer, time_taken)

        # Update status angka
        self.stat_labels["time"].config(text=f"{result['sisa_waktu']}s")
        self.stat_labels["lives"].config(text=str(result["nyawa"]))
        self.stat_labels["score"].config(text=str(result["skor_dasar"]))

        if result["is_correct"]:
            status_text = (
                f"[BENAR] +20 Skor | +20 Detik | +{result['bonus_speed']} Poin Kecepatan\n"
                f"{result['message']}"
            )
            self.output_label.config(text=status_text, fg=self.green)
        else:
            status_text = f"[SALAH] Nyawa berkurang 1!\n{result['message']}"
            self.output_label.config(text=status_text, fg="#fb7185")

        if result["game_over"]:
            self.stop_timer()
            reason = "Sesi Selesai!" if result["nyawa"] > 0 else "Game Over! Nyawa Habis."
            self.finish_game(reason)
        else:
            self.current_question = result["next_question"]
            self.load_question_to_ui()

    def finish_game(self, title_reason):
        final = self.engine.get_final_result()
        self.current_question = None

        ringkasan = (
            f"{title_reason}\n\n"
            f"Player       : {final['username']}\n"
            f"Level        : {final['level'].upper()}\n"
            f"Skor Dasar   : {final['skor_dasar']}\n"
            f"Speed Points : {final['speed_points']}\n"
            f"Predikat     : {final['grade']}"
        )
        messagebox.showinfo("Hasil Akhir Permainan", ringkasan)
        self.show_leaderboard()

    # ==============================
    # LEADERBOARD PAGE
    # ==============================
    def show_leaderboard(self):
        self.clear_screen()
        self.create_sidebar()

        content = tk.Frame(self.root, bg=self.bg)
        content.pack(side="left", fill="both", expand=True, padx=30, pady=25)

        self.make_label(content, "LEADERBOARD", 23, self.white, True).pack(anchor="w", pady=(5, 6))
        self.make_label(
            content, "Top players and their achievements",
            10, self.muted
        ).pack(anchor="w", pady=(0, 20))

        card = self.make_card(content)
        card.pack(fill="both", expand=True, pady=5)

        # Header tabel
        header_row = tk.Frame(card, bg=self.panel2)
        header_row.pack(fill="x", padx=15, pady=(15, 8))

        cols = [("RANK", 8), ("USERNAME", 22), ("LEVEL", 12), ("BASE SCORE", 14), ("SPEED PTS", 14), ("GRADE", 10)]
        for col_name, col_w in cols:
            tk.Label(
                header_row,
                text=col_name,
                width=col_w,
                anchor="w",
                font=("Segoe UI", 9, "bold"),
                fg=self.blue,
                bg=self.panel2,
                pady=8,
                padx=8
            ).pack(side="left")

        # Muat data dari data/leaderboard.json
        try:
            with open("data/leaderboard.json", "r", encoding="utf-8") as f:
                records = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            records = []

        # Urutkan dari total poin tertinggi
        records.sort(
            key=lambda x: (x.get("skor_dasar", 0) + x.get("speed_points", 0), x.get("skor_dasar", 0)),
            reverse=True
        )

        if not records:
            self.make_label(
                card, "Belum ada riwayat skor. Selesaikan satu sesi permainan untuk masuk ke peringkat!",
                10, self.muted, False, self.panel
            ).pack(anchor="w", padx=20, pady=20)
        else:
            for idx, item in enumerate(records[:10], start=1):
                row = tk.Frame(card, bg=self.panel)
                row.pack(fill="x", padx=15, pady=2)

                row_values = [
                    (f"#{idx}", 8, self.white),
                    (item.get("username", "-"), 22, self.white),
                    (item.get("level", "-").upper(), 12, self.purple),
                    (str(item.get("skor_dasar", 0)), 14, self.green),
                    (str(item.get("speed_points", 0)), 14, "#facc15"),
                    (item.get("grade", "-"), 10, self.blue),
                ]

                for val, col_w, col_color in row_values:
                    tk.Label(
                        row,
                        text=val,
                        width=col_w,
                        anchor="w",
                        font=("Segoe UI", 10, "bold" if col_w in (8, 10) else "normal"),
                        fg=col_color,
                        bg=self.panel,
                        pady=6,
                        padx=8
                    ).pack(side="left")

        self.make_button(
            content, "BACK TO DASHBOARD",
            self.show_dashboard,
            self.blue, 22
        ).pack(anchor="w", pady=15)

    # ==============================
    # RUN APPLICATION
    # ==============================
    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = ProgrammingChallengeApp()
    app.run()