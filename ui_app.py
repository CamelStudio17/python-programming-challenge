import json
import time
import tkinter as tk
from tkinter import messagebox
from quiz_engine import QuizEngine


class ProgrammingChallengeApp:
    APP_VERSION = "Alpha Version (v0.2-alpha)"

    def __init__(self):
        self.root = tk.Tk()
        self.root.title(f"PyChallenge | Python Programming Game {self.APP_VERSION}")
        self.root.configure(bg="#0b1020")

        # Fullscreen saat aplikasi dibuka.
        self.root.attributes("-fullscreen", True)
        self.root.bind("<Escape>", self.exit_fullscreen)
        self.root.bind("<F11>", self.toggle_fullscreen)

        # Theme colors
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
        self.red = "#fb7185"

        # Game engine & state
        self.engine = QuizEngine()
        self.username = ""
        self.level = "noob"
        self.selected_level = tk.StringVar(value="noob")
        self.current_question = None
        self.question_start_time = 0.0
        self.timer_id = None
        self.is_playing = False

        self.show_dashboard()

    # =========================================================
    # WINDOW / SCROLL HELPERS
    # =========================================================
    def toggle_fullscreen(self, event=None):
        current = bool(self.root.attributes("-fullscreen"))
        self.root.attributes("-fullscreen", not current)

    def exit_fullscreen(self, event=None):
        self.root.attributes("-fullscreen", False)

    def create_scrollable_content(self, padx=25, pady=20):
        """Area konten yang bisa di-scroll; sidebar tetap diam."""
        wrapper = tk.Frame(self.root, bg=self.bg)
        wrapper.pack(side="left", fill="both", expand=True)

        canvas = tk.Canvas(
            wrapper,
            bg=self.bg,
            highlightthickness=0,
            borderwidth=0
        )
        scrollbar = tk.Scrollbar(
            wrapper,
            orient="vertical",
            command=canvas.yview
        )
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        content = tk.Frame(canvas, bg=self.bg)
        window_id = canvas.create_window(
            (padx, pady),
            window=content,
            anchor="nw"
        )

        def update_scroll_region(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def fit_content_width(event):
            canvas.itemconfigure(
                window_id,
                width=max(1, event.width - (2 * padx))
            )

        content.bind("<Configure>", update_scroll_region)
        canvas.bind("<Configure>", fit_content_width)

        # Mouse wheel Windows / macOS.
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        # Mouse wheel Linux.
        def on_linux_up(event):
            canvas.yview_scroll(-1, "units")

        def on_linux_down(event):
            canvas.yview_scroll(1, "units")

        def bind_mousewheel(event=None):
            canvas.bind_all("<MouseWheel>", on_mousewheel)
            canvas.bind_all("<Button-4>", on_linux_up)
            canvas.bind_all("<Button-5>", on_linux_down)

        def unbind_mousewheel(event=None):
            canvas.unbind_all("<MouseWheel>")
            canvas.unbind_all("<Button-4>")
            canvas.unbind_all("<Button-5>")

        canvas.bind("<Enter>", bind_mousewheel)
        canvas.bind("<Leave>", unbind_mousewheel)

        return content

    # =========================================================
    # GENERAL HELPERS
    # =========================================================
    def stop_timer(self):
        self.is_playing = False
        if self.timer_id is not None:
            try:
                self.root.after_cancel(self.timer_id)
            except tk.TclError:
                pass
            self.timer_id = None

    def clear_screen(self):
        self.stop_timer()
        for widget in self.root.winfo_children():
            widget.destroy()

    def make_label(
        self, parent, text, size=11, color=None, bold=False,
        bg=None, wraplength=0, justify="left"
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

    def make_button(self, parent, text, command, color=None, width=15):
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

    # =========================================================
    # SIDEBAR
    # =========================================================
    def create_sidebar(self):
        sidebar = tk.Frame(self.root, bg=self.sidebar, width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        logo = tk.Frame(sidebar, bg=self.sidebar)
        logo.pack(fill="x", padx=22, pady=28)

        self.make_label(
            logo, "PyChallenge", 20, self.blue, True, self.sidebar
        ).pack(anchor="w")
        self.make_label(
            logo, "PYTHON LEARNING GAME", 8,
            self.muted, True, self.sidebar
        ).pack(anchor="w", pady=5)

        self.make_label(
            sidebar, "MENU", 9, self.muted, True, self.sidebar
        ).pack(anchor="w", padx=22, pady=(25, 10))

        menus = [
            ("▦   Dashboard", self.show_dashboard),
            ("⌨   Coding Arena", self.open_arena_from_menu),
            ("★   Leaderboard", self.show_leaderboard),
        ]

        for title, command in menus:
            tk.Button(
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
            ).pack(fill="x")

        bottom = tk.Frame(sidebar, bg=self.sidebar)
        bottom.pack(side="bottom", fill="x", padx=18, pady=20)

        self.make_label(
            bottom, f"PLAYER: {self.username or 'Guest'}",
            9, self.green, True, self.sidebar
        ).pack(anchor="w")
        self.make_label(
            bottom, f"PyChallenge {self.APP_VERSION}",
            9, self.muted, False, self.sidebar
        ).pack(anchor="w", pady=5)
        self.make_label(
            bottom, "F11: Fullscreen | Esc: Exit",
            8, self.muted, False, self.sidebar
        ).pack(anchor="w")

    def open_arena_from_menu(self):
        if self.current_question is None:
            self.start_game()
        else:
            self.show_quiz_page()

    # =========================================================
    # DASHBOARD
    # =========================================================
    def show_dashboard(self):
        self.clear_screen()
        self.create_sidebar()
        content = self.create_scrollable_content(padx=30, pady=18)

        header = tk.Frame(content, bg=self.bg)
        header.pack(fill="x", pady=(5, 25))
        self.make_label(
            header, "Overview", 21, self.white, True
        ).pack(side="left")
        self.make_label(
            header, f"PYTHON PROGRAMMING CHALLENGE  {self.APP_VERSION}",
            9, self.muted, True
        ).pack(side="right", pady=8)

        hero = tk.Frame(
            content, bg="#182b50",
            highlightbackground="#31558c", highlightthickness=1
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
            11, "#cbd5e1", False, "#182b50", wraplength=850
        ).pack(anchor="w")

        self.make_button(
            hero_inner, "START CHALLENGE  →",
            self.start_game, self.blue, 22
        ).pack(anchor="w", pady=(22, 0))

        self.make_label(
            content, "GAME INFORMATION", 10, self.muted, True
        ).pack(anchor="w", pady=(25, 12))

        stats = tk.Frame(content, bg=self.bg)
        stats.pack(fill="x")
        stat_data = [
            ("30", "TOTAL QUESTIONS", self.blue),
            ("03", "DIFFICULTY LEVELS", self.purple),
            ("05", "QUESTIONS / SESSION", self.green)
        ]
        for number, description, color in stat_data:
            card = self.make_card(stats)
            card.pack(
                side="left", fill="both", expand=True,
                padx=(0, 12), ipady=13
            )
            self.make_label(
                card, number, 24, color, True, self.panel
            ).pack(anchor="w", padx=18, pady=(12, 3))
            self.make_label(
                card, description, 8, self.muted, True, self.panel
            ).pack(anchor="w", padx=18, pady=(0, 12))

        self.make_label(
            content, "CHOOSE YOUR DIFFICULTY",
            10, self.muted, True
        ).pack(anchor="w", pady=(27, 12))

        levels_frame = tk.Frame(content, bg=self.bg)
        levels_frame.pack(fill="x")
        level_data = [
            ("noob", "01", "NOOB", "For beginners",
             "Multiple choice Python basics", self.green),
            ("pro", "02", "PRO", "Intermediate level",
             "Debug and fix code output", self.blue),
            ("hacker", "03", "HACKER", "Advanced level",
             "Build working Python functions", self.purple)
        ]

        for value, number, name, subtitle, desc, color in level_data:
            card = self.make_card(levels_frame)
            card.pack(
                side="left", fill="both", expand=True,
                padx=(0, 12), ipady=8
            )
            tk.Radiobutton(
                card, text="SELECT",
                variable=self.selected_level, value=value,
                bg=self.panel, fg=color, selectcolor=self.panel2,
                activebackground=self.panel, activeforeground=color,
                font=("Segoe UI", 9, "bold"), cursor="hand2"
            ).pack(anchor="e", padx=12, pady=8)

            self.make_label(
                card, number, 21, color, True, self.panel
            ).pack(anchor="w", padx=16)
            self.make_label(
                card, name, 14, self.white, True, self.panel
            ).pack(anchor="w", padx=16, pady=(5, 2))
            self.make_label(
                card, subtitle, 9, color, True, self.panel
            ).pack(anchor="w", padx=16)
            self.make_label(
                card, desc, 8, self.muted, False, self.panel,
                wraplength=220
            ).pack(anchor="w", padx=16, pady=(5, 15))

        rules = self.make_card(content)
        rules.pack(fill="x", pady=(22, 5))
        self.make_label(
            rules, "HOW TO PLAY", 11, self.white, True, self.panel
        ).pack(anchor="w", padx=18, pady=(13, 7))
        rule_text = (
            "• Enter your username and choose one difficulty level.\n"
            "• Complete 5 random questions within 300 seconds.\n"
            "• Correct answer gives +20 seconds, +20 base points, and speed bonus.\n"
            "• Wrong answer reduces one life. You start with 2 lives.\n"
            "• Use F11 to toggle fullscreen and Esc to exit fullscreen."
        )
        self.make_label(
            rules, rule_text, 9, self.muted, False, self.panel,
            wraplength=900
        ).pack(anchor="w", padx=18, pady=(0, 15))

    # =========================================================
    # START GAME
    # =========================================================
    def launch_session(self):
        self.level = self.selected_level.get()
        try:
            self.current_question = self.engine.start_game(
                self.username, self.level
            )
        except Exception as err:
            messagebox.showerror(
                "Error", f"Gagal memulai permainan:\n{err}"
            )
            return

        if not self.current_question:
            messagebox.showwarning(
                "Warning", "Bank soal untuk level ini masih kosong."
            )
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
                dialog, font=("Segoe UI", 12),
                bg=self.bg, fg=self.white,
                insertbackground="white", relief="flat", width=25
            )
            entry.pack(ipady=8, padx=25)
            entry.focus_set()

            def save_username(event=None):
                name = entry.get().strip()
                if not name:
                    messagebox.showwarning(
                        "Warning", "Username tidak boleh kosong!",
                        parent=dialog
                    )
                    return
                self.username = name
                dialog.destroy()
                self.launch_session()

            entry.bind("<Return>", save_username)
            self.make_button(
                dialog, "CONTINUE", save_username, self.blue, 18
            ).pack(pady=20)
        else:
            self.launch_session()

    # =========================================================
    # QUIZ PAGE
    # =========================================================
    def show_quiz_page(self):
        self.clear_screen()
        self.create_sidebar()
        content = self.create_scrollable_content(padx=25, pady=20)

        top = tk.Frame(content, bg=self.bg)
        top.pack(fill="x", pady=(0, 15))
        self.make_label(
            top, "CODING ARENA", 20, self.white, True
        ).pack(side="left")
        self.make_label(
            top, f"PLAYER: {self.username}  |  LEVEL: {self.level.upper()}",
            10, self.green, True
        ).pack(side="right")

        status = tk.Frame(content, bg=self.bg)
        status.pack(fill="x", pady=(0, 15))
        self.stat_labels = {}

        status_items = [
            ("question", "QUESTION", "1 / 5", self.blue),
            ("time", "TIME LEFT", f"{self.engine.sisa_waktu}s", "#facc15"),
            ("lives", "LIVES", str(self.engine.nyawa), self.red),
            ("score", "SCORE", str(self.engine.skor_dasar), self.green)
        ]
        for key, title, value, color in status_items:
            card = self.make_card(status)
            card.pack(
                side="left", fill="both", expand=True,
                padx=(0, 8), ipady=6
            )
            self.make_label(
                card, title, 8, self.muted, True, self.panel
            ).pack(pady=(8, 2))
            lbl = self.make_label(
                card, value, 15, color, True, self.panel
            )
            lbl.pack(pady=(0, 8))
            self.stat_labels[key] = lbl

        question_card = self.make_card(content)
        question_card.pack(fill="x", pady=(0, 12))
        self.make_label(
            question_card, "QUESTION / INSTRUCTION",
            10, self.blue, True, self.panel
        ).pack(anchor="w", padx=18, pady=(12, 6))

        self.question_label = self.make_label(
            question_card, "", 11, self.white, False,
            self.panel, wraplength=1000
        )
        self.question_label.pack(anchor="w", padx=18, pady=(0, 10))

        self.options_frame = tk.Frame(question_card, bg=self.panel)
        self.options_frame.pack(fill="x", padx=18, pady=(0, 12))

        editor_title = (
            "YOUR ANSWER (Pilih opsi atau ketik A / B / C / D)"
            if self.level == "noob"
            else "YOUR PYTHON CODE (Edit kode lalu klik SUBMIT ANSWER)"
        )
        self.make_label(
            content, editor_title, 10, self.muted, True
        ).pack(anchor="w", pady=(4, 6))

        editor_frame = tk.Frame(
            content, bg="#080d19",
            highlightbackground=self.border, highlightthickness=1
        )
        editor_frame.pack(fill="x")

        self.answer_entry = tk.Text(
            editor_frame, font=("Consolas", 12),
            bg="#080d19", fg="#dbeafe",
            insertbackground="white", selectbackground="#334155",
            relief="flat", padx=15, pady=12,
            wrap="word", height=7
        )
        self.answer_entry.pack(fill="x", expand=True, padx=5, pady=5)

        # Tombol diletakkan tepat setelah kotak jawaban agar mudah ditemukan.
        action_row = tk.Frame(content, bg=self.bg)
        action_row.pack(fill="x", pady=(10, 5))
        self.make_button(
            action_row, "CLEAR ANSWER",
            self.clear_answer, "#475569", 16
        ).pack(side="left")
        self.make_button(
            action_row, "SUBMIT ANSWER  →",
            self.submit_answer, self.blue, 22
        ).pack(side="right")

        output = self.make_card(content)
        output.pack(fill="x", pady=10)
        self.make_label(
            output, "CONSOLE OUTPUT", 9,
            self.green, True, self.panel
        ).pack(anchor="w", padx=15, pady=(8, 4))
        self.output_label = self.make_label(
            output, "Siap memeriksa jawabanmu...",
            9, self.muted, False, self.panel, wraplength=1000
        )
        self.output_label.pack(anchor="w", padx=15, pady=(0, 10))

        self.make_label(
            content, f"PyChallenge {self.APP_VERSION}  •  Semoga berhasil!",
            8, self.muted
        ).pack(anchor="center", pady=(8, 15))

        self.load_question_to_ui()
        self.is_playing = True
        self.update_timer()

    def clear_answer(self):
        self.answer_entry.delete("1.0", "end")

    def select_noob_option(self, letter):
        self.answer_entry.delete("1.0", "end")
        self.answer_entry.insert("1.0", letter)

    def get_noob_options(self):
        """Mendukung options berbentuk list maupun dictionary."""
        options = self.current_question.get("options", [])

        if isinstance(options, dict):
            return [
                f"{key}. {value}"
                for key, value in options.items()
            ]

        if isinstance(options, list):
            formatted = []
            for index, option in enumerate(options):
                if isinstance(option, dict):
                    letter = option.get(
                        "key", option.get("label", chr(65 + index))
                    )
                    value = option.get(
                        "text", option.get("value", str(option))
                    )
                    formatted.append(f"{letter}. {value}")
                else:
                    formatted.append(str(option))
            return formatted

        return []

    def load_question_to_ui(self):
        if not self.current_question:
            return

        total_q = len(self.engine.soal_terpilih)
        current_num = self.engine.index_soal + 1

        self.stat_labels["question"].config(
            text=f"{current_num} / {total_q}"
        )
        self.stat_labels["time"].config(
            text=f"{self.engine.sisa_waktu}s"
        )
        self.stat_labels["lives"].config(text=str(self.engine.nyawa))
        self.stat_labels["score"].config(text=str(self.engine.skor_dasar))

        self.question_label.config(
            text=self.current_question.get("question", "Soal tidak memiliki teks.")
        )

        for widget in self.options_frame.winfo_children():
            widget.destroy()
        self.answer_entry.delete("1.0", "end")

        if self.level == "noob":
            options = self.get_noob_options()
            for opt in options:
                letter = opt.split(".", 1)[0].strip()
                if len(letter) != 1 or not letter.isalpha():
                    letter = opt[:1].upper()

                tk.Button(
                    self.options_frame,
                    text=opt,
                    command=lambda h=letter: self.select_noob_option(h),
                    font=("Segoe UI", 10),
                    bg=self.panel2,
                    fg=self.white,
                    activebackground=self.blue,
                    activeforeground="white",
                    relief="flat",
                    anchor="w",
                    padx=12,
                    pady=8,
                    cursor="hand2"
                ).pack(fill="x", pady=3)
        else:
            starter = self.current_question.get("starter_code", "")
            self.answer_entry.insert("1.0", starter)

        self.question_start_time = time.time()

    # =========================================================
    # TIMER
    # =========================================================
    def update_timer(self):
        if not self.is_playing:
            return

        self.engine.sisa_waktu = max(0, self.engine.sisa_waktu - 1)
        self.stat_labels["time"].config(
            text=f"{self.engine.sisa_waktu}s"
        )

        if self.engine.sisa_waktu <= 0:
            self.stop_timer()
            self.finish_game("Waktu Habis!")
            return

        self.timer_id = self.root.after(1000, self.update_timer)

    # =========================================================
    # SUBMIT ANSWER
    # =========================================================
    def submit_answer(self):
        if not self.current_question:
            return

        answer = self.answer_entry.get("1.0", "end-1c").strip()
        if not answer:
            messagebox.showwarning(
                "Jawaban Kosong",
                "Pilih salah satu opsi A/B/C/D atau masukkan kode jawaban."
            )
            return

        # Level Noob menerima huruf opsi saja.
        if self.level == "noob":
            answer = answer.upper()
            if answer not in ("A", "B", "C", "D"):
                messagebox.showwarning(
                    "Format Jawaban",
                    "Untuk level Noob, masukkan huruf A, B, C, atau D."
                )
                return

        time_taken = round(time.time() - self.question_start_time, 2)

        try:
            result = self.engine.submit_answer(answer, time_taken)
        except Exception as err:
            messagebox.showerror(
                "Submit Error", f"Gagal memeriksa jawaban:\n{err}"
            )
            return

        self.stat_labels["time"].config(
            text=f"{result['sisa_waktu']}s"
        )
        self.stat_labels["lives"].config(text=str(result["nyawa"]))
        self.stat_labels["score"].config(text=str(result["skor_dasar"]))

        if result["is_correct"]:
            status_text = (
                f"[BENAR] +20 Skor | +20 Detik | "
                f"+{result.get('bonus_speed', 0)} Poin Kecepatan\n"
                f"{result.get('message', '')}"
            )
            self.output_label.config(text=status_text, fg=self.green)
        else:
            status_text = (
                f"[SALAH] Nyawa berkurang 1!\n"
                f"{result.get('message', '')}"
            )
            self.output_label.config(text=status_text, fg=self.red)

        if result["game_over"]:
            self.stop_timer()
            reason = (
                "Sesi Selesai!" if result["nyawa"] > 0
                else "Game Over! Nyawa Habis."
            )
            self.finish_game(reason)
        else:
            self.current_question = result["next_question"]
            self.load_question_to_ui()

    def finish_game(self, title_reason):
        self.stop_timer()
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

    # =========================================================
    # LEADERBOARD
    # =========================================================
    def show_leaderboard(self):
        self.clear_screen()
        self.create_sidebar()
        content = self.create_scrollable_content(padx=30, pady=25)

        self.make_label(
            content, "LEADERBOARD", 23, self.white, True
        ).pack(anchor="w", pady=(5, 6))
        self.make_label(
            content, "Top players and their achievements",
            10, self.muted
        ).pack(anchor="w", pady=(0, 20))

        card = self.make_card(content)
        card.pack(fill="both", expand=True, pady=5)

        header_row = tk.Frame(card, bg=self.panel2)
        header_row.pack(fill="x", padx=15, pady=(15, 8))
        cols = [
            ("RANK", 8), ("USERNAME", 22), ("LEVEL", 12),
            ("BASE SCORE", 14), ("SPEED PTS", 14), ("GRADE", 10)
        ]
        for col_name, col_width in cols:
            tk.Label(
                header_row, text=col_name, width=col_width,
                anchor="w", font=("Segoe UI", 9, "bold"),
                fg=self.blue, bg=self.panel2, pady=8, padx=8
            ).pack(side="left")

        try:
            with open("data/leaderboard.json", "r", encoding="utf-8") as file:
                records = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            records = []

        if not isinstance(records, list):
            records = []

        records.sort(
            key=lambda item: (
                item.get("skor_dasar", 0) + item.get("speed_points", 0),
                item.get("skor_dasar", 0)
            ),
            reverse=True
        )

        if not records:
            self.make_label(
                card,
                "Belum ada riwayat skor. Selesaikan satu sesi permainan untuk masuk ke peringkat!",
                10, self.muted, False, self.panel, wraplength=900
            ).pack(anchor="w", padx=20, pady=20)
        else:
            for idx, item in enumerate(records[:10], start=1):
                row = tk.Frame(card, bg=self.panel)
                row.pack(fill="x", padx=15, pady=2)
                row_values = [
                    (f"#{idx}", 8, self.white),
                    (item.get("username", "-"), 22, self.white),
                    (str(item.get("level", "-")).upper(), 12, self.purple),
                    (str(item.get("skor_dasar", 0)), 14, self.green),
                    (str(item.get("speed_points", 0)), 14, "#facc15"),
                    (item.get("grade", "-"), 10, self.blue)
                ]
                for value, col_width, color in row_values:
                    tk.Label(
                        row, text=value, width=col_width,
                        anchor="w", font=("Segoe UI", 10),
                        fg=color, bg=self.panel, pady=6, padx=8
                    ).pack(side="left")

        self.make_button(
            content, "BACK TO DASHBOARD",
            self.show_dashboard, self.blue, 22
        ).pack(anchor="w", pady=15)

    # =========================================================
    # RUN
    # =========================================================
    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = ProgrammingChallengeApp()
    app.run()
