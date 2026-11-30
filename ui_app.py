import tkinter as tk
from tkinter import messagebox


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
        # PLAYER DATA
        # ==============================

        self.username = ""
        self.level = "noob"
        self.selected_level = tk.StringVar(value="noob")

        self.show_dashboard()

    # ==============================
    # HELPER FUNCTIONS
    # ==============================

    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def make_label(
        self, parent, text, size=11,
        color=None, bold=False, bg=None
    ):
        return tk.Label(
            parent,
            text=text,
            font=("Segoe UI", size, "bold" if bold else "normal"),
            fg=color or self.white,
            bg=bg or self.bg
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

        sidebar = tk.Frame(
            self.root,
            bg=self.sidebar,
            width=220
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Logo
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

        # Navigation
        self.make_label(
            sidebar, "MENU", 9,
            self.muted, True, self.sidebar
        ).pack(anchor="w", padx=22, pady=(25, 10))

        menus = [
            ("▦   Dashboard", self.show_dashboard),
            ("⌨   Coding Arena", self.show_quiz_page),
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

        # Bottom information
        bottom = tk.Frame(sidebar, bg=self.sidebar)
        bottom.pack(side="bottom", fill="x", padx=18, pady=25)

        self.make_label(
            bottom, "PYTHON CHALLENGE", 9,
            self.blue, True, self.sidebar
        ).pack(anchor="w")

        self.make_label(
            bottom, "Version 1.0", 9,
            self.muted, False, self.sidebar
        ).pack(anchor="w", pady=5)

    # ==============================
    # HEADER
    # ==============================

    def create_header(self):

        header = tk.Frame(self.root, bg=self.bg, height=75)
        header.pack(fill="x", padx=30, pady=(20, 5))

        left = tk.Frame(header, bg=self.bg)
        left.pack(side="left")

        self.make_label(
            left, "Dashboard", 19,
            self.white, True
        ).pack(anchor="w")

        self.make_label(
            left, "Welcome to your programming challenge",
            9, self.muted
        ).pack(anchor="w")

        right = tk.Frame(header, bg=self.bg)
        right.pack(side="right")

        self.make_label(
            right, "● ONLINE", 9,
            self.green, True
        ).pack(side="left", padx=15)

        profile = tk.Frame(right, bg=self.panel, padx=12, pady=8)
        profile.pack(side="left")

        self.make_label(
            profile, "👤 " + (self.username or "Guest"),
            10, self.white, True, self.panel
        ).pack()

    # ==============================
    # DASHBOARD
    # ==============================

    def show_dashboard(self):

        self.clear_screen()

        self.create_sidebar()

        content = tk.Frame(self.root, bg=self.bg)
        content.pack(
            side="left",
            fill="both",
            expand=True,
            padx=30,
            pady=15
        )

        # Header
        header = tk.Frame(content, bg=self.bg)
        header.pack(fill="x", pady=(5, 25))

        self.make_label(
            header, "Overview", 21,
            self.white, True
        ).pack(side="left")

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
            hero_inner,
            "LEVEL UP YOUR CODING SKILLS",
            9, "#93c5fd", True, "#182b50"
        ).pack(anchor="w")

        self.make_label(
            hero_inner,
            "Think. Code. Conquer.",
            27, self.white, True, "#182b50"
        ).pack(anchor="w", pady=(10, 5))

        self.make_label(
            hero_inner,
            "Uji kemampuan Python-mu melalui tantangan",
            11, "#cbd5e1", False, "#182b50"
        ).pack(anchor="w")

        self.make_label(
            hero_inner,
            "menarik dari level pemula hingga hacker.",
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
            ("30", "TOTAL QUESTIONS", self.blue),
            ("03", "DIFFICULTY LEVELS", self.purple),
            ("05", "QUESTIONS / SESSION", self.green)
        ]

        for number, description, color in stat_data:

            card = self.make_card(stats)
            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=(0, 12),
                ipady=13
            )

            self.make_label(
                card, number, 24,
                color, True, self.panel
            ).pack(anchor="w", padx=18, pady=(12, 3))

            self.make_label(
                card, description, 8,
                self.muted, True, self.panel
            ).pack(anchor="w", padx=18, pady=(0, 12))

        # Level selection
        self.make_label(
            content, "CHOOSE YOUR DIFFICULTY",
            10, self.muted, True
        ).pack(anchor="w", pady=(27, 12))

        levels_frame = tk.Frame(content, bg=self.bg)
        levels_frame.pack(fill="x")

        level_data = [
            (
                "noob", "01", "NOOB",
                "For beginners",
                "Learn Python fundamentals",
                self.green
            ),
            (
                "pro", "02", "PRO",
                "Intermediate level",
                "Debug and solve code",
                self.blue
            ),
            (
                "hacker", "03", "HACKER",
                "Advanced level",
                "Build your own functions",
                self.purple
            )
        ]

        for value, number, name, subtitle, desc, color in level_data:

            card = self.make_card(levels_frame)
            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=(0, 12),
                ipady=8
            )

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

            self.make_label(
                card, number, 21,
                color, True, self.panel
            ).pack(anchor="w", padx=16)

            self.make_label(
                card, name, 14,
                self.white, True, self.panel
            ).pack(anchor="w", padx=16, pady=(5, 2))

            self.make_label(
                card, subtitle, 9,
                color, True, self.panel
            ).pack(anchor="w", padx=16)

            self.make_label(
                card, desc, 8,
                self.muted, False, self.panel
            ).pack(anchor="w", padx=16, pady=(5, 15))

        # Game rules
        rules = self.make_card(content)
        rules.pack(fill="x", pady=(22, 5))

        self.make_label(
            rules, "HOW TO PLAY",
            11, self.white, True, self.panel
        ).pack(anchor="w", padx=18, pady=(13, 7))

        rule_text = (
            "• Enter your username and choose one difficulty level.\n"
            "• Complete 5 random questions within 300 seconds.\n"
            "• Correct answer gives +20 seconds and 20 base points.\n"
            "• Wrong answer reduces one life. You start with 2 lives."
        )

        self.make_label(
            rules, rule_text, 9,
            self.muted, False, self.panel
        ).pack(anchor="w", padx=18, pady=(0, 15))

    # ==============================
    # START GAME
    # ==============================

    def start_game(self):

        if not self.username:

            dialog = tk.Toplevel(self.root)
            dialog.title("Player Profile")
            dialog.geometry("350x230")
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

            def save_username():

                name = entry.get().strip()

                if not name:
                    messagebox.showwarning(
                        "Warning",
                        "Username tidak boleh kosong!",
                        parent=dialog
                    )
                    return

                self.username = name
                self.level = self.selected_level.get()

                dialog.destroy()
                self.show_quiz_page()

            self.make_button(
                dialog, "CONTINUE",
                save_username, self.blue, 18
            ).pack(pady=20)

        else:
            self.level = self.selected_level.get()
            self.show_quiz_page()

    # ==============================
    # QUIZ PAGE
    # ==============================

    def show_quiz_page(self):

        self.clear_screen()
        self.create_sidebar()

        content = tk.Frame(self.root, bg=self.bg)
        content.pack(
            side="left",
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )

        # Top information
        top = tk.Frame(content, bg=self.bg)
        top.pack(fill="x", pady=(0, 20))

        self.make_label(
            top, "CODING ARENA", 20,
            self.white, True
        ).pack(side="left")

        self.make_label(
            top, "LEVEL: " + self.level.upper(),
            10, self.green, True
        ).pack(side="right")

        # Status cards
        status = tk.Frame(content, bg=self.bg)
        status.pack(fill="x", pady=(0, 20))

        for title, value, color in [
            ("QUESTION", "Waiting", self.blue),
            ("TIME LEFT", "300s", "#facc15"),
            ("LIVES", "2", "#fb7185"),
            ("SCORE", "0", self.green)
        ]:

            card = self.make_card(status)
            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=(0, 8),
                ipady=8
            )

            self.make_label(
                card, title, 8,
                self.muted, True, self.panel
            ).pack(pady=(10, 3))

            self.make_label(
                card, value, 15,
                color, True, self.panel
            ).pack(pady=(0, 10))

        # Question panel
        question = self.make_card(content)
        question.pack(fill="x", pady=(0, 15))

        self.make_label(
            question, "QUESTION / INSTRUCTION",
            10, self.blue, True, self.panel
        ).pack(anchor="w", padx=18, pady=(15, 8))

        self.make_label(
            question,
            "Soal akan ditampilkan dari QuizEngine di sini.",
            11, self.white, False, self.panel
        ).pack(anchor="w", padx=18, pady=(0, 18))

        # Code editor
        self.make_label(
            content, "YOUR CODE / ANSWER",
            10, self.muted, True
        ).pack(anchor="w", pady=(5, 8))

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
            pady=15,
            wrap="none",
            height=9
        )
        self.answer_entry.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=5
        )

        # Output panel
        output = self.make_card(content)
        output.pack(fill="x", pady=12)

        self.make_label(
            output, "CONSOLE OUTPUT",
            9, self.green, True, self.panel
        ).pack(anchor="w", padx=15, pady=(10, 5))

        self.output_label = self.make_label(
            output, "Waiting for submission...",
            9, self.muted, False, self.panel
        )
        self.output_label.pack(
            anchor="w",
            padx=15,
            pady=(0, 12)
        )

        # Submit button
        self.make_button(
            content,
            "SUBMIT ANSWER  →",
            self.submit_answer,
            self.blue,
            22
        ).pack(anchor="e", pady=5)

        self.make_label(
            content,
            "Backend QuizEngine belum dihubungkan.",
            9, self.muted
        ).pack(anchor="e", pady=5)

    # ==============================
    # SUBMIT ANSWER
    # ==============================

    def submit_answer(self):

        answer = self.answer_entry.get(
            "1.0", "end-1c"
        ).strip()

        if not answer:
            messagebox.showwarning(
                "Warning",
                "Silakan masukkan jawaban terlebih dahulu!"
            )
            return

        messagebox.showinfo(
            "Answer Submitted",
            "Jawaban berhasil diambil oleh frontend.\n"
            "Selanjutnya akan diperiksa oleh QuizEngine."
        )

    # ==============================
    # LEADERBOARD PAGE
    # ==============================

    def show_leaderboard(self):

        self.clear_screen()
        self.create_sidebar()

        content = tk.Frame(self.root, bg=self.bg)
        content.pack(
            side="left",
            fill="both",
            expand=True,
            padx=30,
            pady=25
        )

        self.make_label(
            content, "LEADERBOARD", 23,
            self.white, True
        ).pack(anchor="w", pady=(5, 10))

        self.make_label(
            content,
            "Top players and their achievements",
            10, self.muted
        ).pack(anchor="w", pady=(0, 25))

        card = self.make_card(content)
        card.pack(fill="x", pady=10)

        self.make_label(
            card, "PLAYER RANKING",
            12, self.blue, True, self.panel
        ).pack(anchor="w", padx=20, pady=20)

        self.make_label(
            card,
            "Leaderboard akan menampilkan data dari "
            "data/leaderboard.json setelah backend dihubungkan.",
            10, self.muted, False, self.panel
        ).pack(anchor="w", padx=20, pady=(0, 20))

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