import tkinter as tk
from tkinter import messagebox
import json
import random
import time
from datetime import datetime

from quiz_engine import QuizEngine
from auto_grader import grade_answer


class ProgrammingChallengeApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("PyChallenge | Cosmic Frontier")
        self.root.geometry("1440x900")
        self.root.minsize(1100, 740)
        self.root.configure(bg="#080B18")

        self.root.bind("<F11>", self.toggle_fullscreen)
        self.root.bind("<Escape>", self.exit_fullscreen)
        self.root.bind("<Control-Return>", self.submit_shortcut)

        self.colors = {
            "background": "#080B18",
            "sidebar": "#10182C",
            "panel": "#151F38",
            "panel2": "#1C2945",
            "panel3": "#0C1224",
            "purple": "#8B5CF6",
            "blue": "#38BDF8",
            "white": "#F3F5FF",
            "muted": "#A0AEC7",
            "gold": "#F5C96A",
            "green": "#51D6A0",
            "red": "#F16F83",
            "border": "#293653"
        }

        self.questions_path = "data/questions.json"
        self.leaderboard_path = "data/leaderboard.json"

        self.engine = None
        self.backend_mode = False

        self.username = ""
        self.level = "noob"
        self.selected_level = "noob"

        self.questions = []
        self.current_question = {}

        self.question_index = 0
        self.question_number = 1
        self.total_questions = 5

        self.remaining_time = 300
        self.lives = 2
        self.score = 0
        self.speed_points = 0
        self.correct_answers = 0

        self.question_start_time = 0
        self.timer_job = None
        self.game_active = False
        self.submitting = False
        self.result_saved = False

        self.selected_answer = tk.StringVar(value="")

        self.answer_editor = None
        self.output_widget = None
        self.submit_button = None
        self.hero_canvas = None
        self.hero_start_button = None

        self.fullscreen = False

        self.show_dashboard()

    @property
    def c(self):
        return self.colors

    def toggle_fullscreen(self, event=None):
        self.fullscreen = not self.fullscreen
        self.root.attributes("-fullscreen", self.fullscreen)

    def exit_fullscreen(self, event=None):
        self.fullscreen = False
        self.root.attributes("-fullscreen", False)

    def submit_shortcut(self, event=None):
        if self.game_active and not self.submitting:
            self.submit_answer()

    def run(self):
        self.root.mainloop()

    def stop_timer(self):
        if self.timer_job is not None:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None

    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def frame(self, parent, color=None, **kwargs):
        return tk.Frame(
            parent,
            bg=color or self.c["background"],
            **kwargs
        )

    def label(
        self,
        parent,
        text,
        size=10,
        color=None,
        weight="normal",
        **kwargs
    ):
        options = {
            "bg": parent.cget("bg"),
            "fg": color or self.c["white"],
            "font": ("Segoe UI", size, weight)
        }

        options.update(kwargs)

        return tk.Label(
            parent,
            text=text,
            **options
        )

    def button(
        self,
        parent,
        text,
        command,
        color=None,
        text_color=None,
        **kwargs
    ):
        options = {
            "bg": color or self.c["purple"],
            "fg": text_color or self.c["white"],
            "activebackground": self.c["blue"],
            "activeforeground": self.c["background"],
            "font": ("Segoe UI", 10, "bold"),
            "relief": "flat",
            "bd": 0,
            "padx": 18,
            "pady": 11,
            "cursor": "hand2"
        }

        options.update(kwargs)

        return tk.Button(
            parent,
            text=text,
            command=command,
            **options
        )

    def entry(self, parent, **kwargs):
        return tk.Entry(
            parent,
            bg=self.c["panel3"],
            fg=self.c["white"],
            insertbackground=self.c["blue"],
            font=("Segoe UI", 12),
            relief="flat",
            bd=0,
            **kwargs
        )

    def create_sidebar(self, parent, active="dashboard"):
        sidebar = self.frame(
            parent,
            self.c["sidebar"],
            width=225
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        brand = self.frame(sidebar, self.c["sidebar"])
        brand.pack(fill="x", padx=22, pady=(30, 32))

        logo = self.frame(brand, self.c["sidebar"])
        logo.pack(anchor="w")

        logo_canvas = tk.Canvas(
            logo,
            width=38,
            height=38,
            bg=self.c["sidebar"],
            highlightthickness=0
        )
        logo_canvas.pack(side="left", padx=(0, 9))

        logo_canvas.create_oval(
            4, 4, 34, 34,
            outline=self.c["blue"],
            width=2
        )
        logo_canvas.create_oval(
            9, 9, 29, 29,
            outline=self.c["purple"],
            width=2
        )
        logo_canvas.create_oval(
            17, 17, 23, 23,
            fill=self.c["gold"],
            outline=""
        )
        logo_canvas.create_line(
            1, 19, 37, 19,
            fill=self.c["blue"],
            width=1
        )

        brand_text = self.frame(logo, self.c["sidebar"])
        brand_text.pack(side="left")

        self.label(
            brand_text,
            "PYCHALLENGE",
            15,
            self.c["white"],
            "bold"
        ).pack(anchor="w")

        self.label(
            brand_text,
            "COSMIC FRONTIER",
            7,
            self.c["blue"],
            "bold"
        ).pack(anchor="w", pady=(3, 0))

        self.label(
            sidebar,
            "COMMAND CENTER",
            8,
            self.c["muted"],
            "bold"
        ).pack(anchor="w", padx=22, pady=(0, 12))

        navigation = [
            ("dashboard", "◈", "Dashboard", self.show_dashboard),
            ("mission", "◎", "Start Mission", self.show_start_dialog),
            ("leaderboard", "≡", "Leaderboard", self.show_leaderboard),
            ("achievement", "◇", "Achievement", self.show_achievement),
            ("about", "ⓘ", "About", self.show_about)
        ]

        for key, symbol, title, command in navigation:
            selected = key == active

            nav_button = tk.Button(
                sidebar,
                text=f"{symbol}     {title}",
                command=command,
                bg=self.c["panel"] if selected else self.c["sidebar"],
                fg=self.c["blue"] if selected else self.c["muted"],
                activebackground=self.c["panel2"],
                activeforeground=self.c["white"],
                font=(
                    "Segoe UI",
                    10,
                    "bold" if selected else "normal"
                ),
                anchor="w",
                padx=18,
                pady=13,
                relief="flat",
                bd=0,
                cursor="hand2"
            )
            nav_button.pack(fill="x", padx=10, pady=3)

            if selected:
                nav_button.configure(
                    highlightthickness=1,
                    highlightbackground=self.c["purple"]
                )

        self.frame(
            sidebar,
            self.c["border"],
            height=1
        ).pack(fill="x", padx=20, pady=24)

        self.label(
            sidebar,
            "GALAXY STATUS",
            8,
            self.c["muted"],
            "bold"
        ).pack(anchor="w", padx=22)

        status = self.frame(sidebar, self.c["sidebar"])
        status.pack(fill="x", padx=22, pady=(12, 0))

        self.label(
            status,
            "●",
            9,
            self.c["green"]
        ).pack(side="left")

        self.label(
            status,
            "SYSTEM ONLINE",
            8,
            self.c["green"],
            "bold"
        ).pack(side="left", padx=7)

        player = self.frame(
            sidebar,
            self.c["panel"],
            padx=13,
            pady=13
        )
        player.pack(side="bottom", fill="x", padx=12, pady=15)

        self.label(
            player,
            "CURRENT PILOT",
            7,
            self.c["muted"],
            "bold"
        ).pack(anchor="w")

        self.label(
            player,
            self.username if self.username else "GUEST PILOT",
            10,
            self.c["white"],
            "bold"
        ).pack(anchor="w", pady=(5, 2))

        self.label(
            player,
            "EXPLORER CLASS",
            7,
            self.c["blue"]
        ).pack(anchor="w")

        return sidebar

    def draw_stars(self, canvas, width, height, count=90):
        for index in range(count):
            x = (index * 137 + 29) % max(1, width)
            y = (index * 83 + 17) % max(1, height)
            radius = 1 if index % 4 else 2

            if index % 3 == 0:
                color = self.c["blue"]
            elif index % 3 == 1:
                color = self.c["white"]
            else:
                color = self.c["muted"]

            canvas.create_oval(
                x - radius,
                y - radius,
                x + radius,
                y + radius,
                fill=color,
                outline=""
            )

    def draw_hero(self, event=None):
        canvas = self.hero_canvas

        if canvas is None:
            return

        width = max(canvas.winfo_width(), 700)
        height = max(canvas.winfo_height(), 260)

        canvas.delete("all")

        canvas.create_rectangle(
            0, 0, width, height,
            fill="#10182C",
            outline=""
        )

        self.draw_stars(canvas, width, height, 100)

        canvas.create_oval(
            width * 0.56,
            height * 0.12,
            width * 1.05,
            height * 1.28,
            fill="#172B55",
            outline=""
        )

        canvas.create_oval(
            width * 0.61,
            height * 0.20,
            width * 1.00,
            height * 1.16,
            fill="#263A72",
            outline=""
        )

        canvas.create_oval(
            width * 0.67,
            height * 0.27,
            width * 0.94,
            height * 0.93,
            fill="#394D94",
            outline=""
        )

        canvas.create_oval(
            width * 0.70,
            height * 0.28,
            width * 0.81,
            height * 0.49,
            fill="#5364A8",
            outline=""
        )

        canvas.create_oval(
            width * 0.57,
            height * 0.42,
            width * 1.02,
            height * 0.76,
            outline=self.c["purple"],
            width=3
        )

        canvas.create_oval(
            width * 0.54,
            height * 0.38,
            width * 1.05,
            height * 0.80,
            outline=self.c["blue"],
            width=1
        )

        canvas.create_oval(
            width * 0.06,
            height * 0.80,
            width * 0.25,
            height * 1.22,
            fill="#202B57",
            outline=""
        )

        canvas.create_text(
            35,
            38,
            text="NEW MISSION AVAILABLE",
            fill=self.c["gold"],
            font=("Segoe UI", 9, "bold"),
            anchor="w"
        )

        canvas.create_text(
            35,
            85,
            text="EXPLORE THE",
            fill=self.c["white"],
            font=("Segoe UI", 27, "bold"),
            anchor="w"
        )

        canvas.create_text(
            35,
            124,
            text="UNIVERSE OF PYTHON",
            fill=self.c["blue"],
            font=("Segoe UI", 27, "bold"),
            anchor="w"
        )

        canvas.create_text(
            37,
            166,
            text="Code your way through the galaxy.",
            fill=self.c["muted"],
            font=("Segoe UI", 10),
            anchor="w"
        )

        canvas.create_text(
            37,
            185,
            text="Complete missions. Become a legendary coder.",
            fill=self.c["muted"],
            font=("Segoe UI", 10),
            anchor="w"
        )

        canvas.create_window(
            112,
            height - 39,
            window=self.hero_start_button,
            width=190,
            height=38
        )

        canvas.create_text(
            width - 25,
            height - 18,
            text="SECTOR 07  /  GALAXY FRONTIER",
            fill=self.c["muted"],
            font=("Consolas", 8),
            anchor="e"
        )

    def show_dashboard(self):
        self.game_active = False
        self.submitting = False
        self.stop_timer()
        self.clear_screen()

        main = self.frame(self.root)
        main.pack(fill="both", expand=True)

        self.create_sidebar(main, "dashboard")

        content = self.frame(main)
        content.pack(
            side="left",
            fill="both",
            expand=True,
            padx=28,
            pady=20
        )

        topbar = self.frame(content)
        topbar.pack(fill="x", pady=(0, 14))

        heading = self.frame(topbar)
        heading.pack(side="left")

        self.label(
            heading,
            "MISSION CONTROL / COMMAND CENTER",
            8,
            self.c["muted"],
            "bold"
        ).pack(anchor="w")

        self.label(
            heading,
            "Welcome, Explorer",
            22,
            self.c["white"],
            "bold"
        ).pack(anchor="w", pady=(3, 0))

        right_top = self.frame(topbar)
        right_top.pack(side="right")

        self.label(
            right_top,
            "● GALAXY ONLINE",
            9,
            self.c["green"],
            "bold"
        ).pack(side="left", padx=(0, 18))

        self.button(
            right_top,
            "FULLSCREEN",
            self.toggle_fullscreen,
            self.c["panel2"],
            self.c["white"],
            pady=8
        ).pack(side="right")

        hero_container = self.frame(content, self.c["panel"])
        hero_container.pack(fill="x", pady=(0, 14))

        self.hero_canvas = tk.Canvas(
            hero_container,
            height=260,
            bg=self.c["sidebar"],
            highlightthickness=0
        )
        self.hero_canvas.pack(fill="x", expand=True)

        self.hero_start_button = self.button(
            self.hero_canvas,
            "START MISSION  →",
            self.show_start_dialog,
            self.c["purple"],
            self.c["white"],
            pady=8
        )

        self.hero_canvas.bind(
            "<Configure>",
            self.draw_hero
        )

        selector_header = self.frame(content)
        selector_header.pack(fill="x", pady=(0, 8))

        self.label(
            selector_header,
            "SELECT YOUR DESTINATION",
            10,
            self.c["white"],
            "bold"
        ).pack(side="left")

        self.label(
            selector_header,
            "THREE WORLDS  /  THREE CHALLENGES",
            8,
            self.c["muted"],
            "bold"
        ).pack(side="right")

        destinations = self.frame(content)
        destinations.pack(fill="x", pady=(0, 13))

        self.create_planet_card(
            destinations,
            "NOOB",
            "PLANET NOVA",
            "BEGINNER",
            "Explore Python fundamentals and basic logic.",
            "#51D6A0",
            "N"
        )

        self.create_planet_card(
            destinations,
            "PRO",
            "PLANET ORION",
            "INTERMEDIATE",
            "Navigate syntax, loops, and logic challenges.",
            "#38BDF8",
            "O"
        )

        self.create_planet_card(
            destinations,
            "HACKER",
            "PLANET ABYSS",
            "ADVANCED",
            "Solve algorithms and advanced coding missions.",
            "#A78BFA",
            "A"
        )

        bottom = self.frame(content)
        bottom.pack(fill="both", expand=True)

        self.create_mission_info(bottom)
        self.create_player_status(bottom)

    def create_planet_card(
        self,
        parent,
        level,
        planet,
        difficulty,
        description,
        color,
        symbol
    ):
        selected = self.selected_level == level.lower()

        card = self.frame(
            parent,
            self.c["panel2"] if selected else self.c["panel"],
            highlightthickness=1,
            highlightbackground=(
                color if selected else self.c["border"]
            )
        )
        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 11)
        )

        top = self.frame(card, card.cget("bg"))
        top.pack(fill="x", padx=15, pady=(10, 3))

        planet_canvas = tk.Canvas(
            top,
            width=48,
            height=48,
            bg=card.cget("bg"),
            highlightthickness=0
        )
        planet_canvas.pack(side="left")

        planet_canvas.create_oval(
            4, 4, 44, 44,
            outline=color,
            width=2
        )
        planet_canvas.create_oval(
            9, 9, 39, 39,
            fill=color,
            outline=""
        )
        planet_canvas.create_oval(
            15, 13, 24, 22,
            fill="#FFFFFF",
            outline=""
        )
        planet_canvas.create_text(
            24,
            29,
            text=symbol,
            fill="#10182C",
            font=("Segoe UI", 12, "bold")
        )

        planet_text = self.frame(top, card.cget("bg"))
        planet_text.pack(side="left", padx=10)

        self.label(
            planet_text,
            planet,
            8,
            color,
            "bold"
        ).pack(anchor="w")

        self.label(
            planet_text,
            level,
            16,
            self.c["white"],
            "bold"
        ).pack(anchor="w", pady=(3, 0))

        self.label(
            card,
            difficulty,
            7,
            color,
            "bold"
        ).pack(anchor="w", padx=16, pady=(3, 4))

        self.label(
            card,
            description,
            9,
            self.c["muted"],
            wraplength=250,
            justify="left"
        ).pack(anchor="w", padx=16, pady=(0, 7))

        selected_text = (
            "SELECTED  ✓"
            if selected
            else "SELECT DESTINATION  →"
        )

        self.button(
            card,
            selected_text,
            lambda value=level.lower(): self.select_level(value),
            color if selected else self.c["panel"],
            "#080B18" if selected else color,
            font=("Segoe UI", 8, "bold"),
            padx=10,
            pady=7
        ).pack(anchor="w", padx=15, pady=(0, 10))

    def select_level(self, level):
        self.selected_level = level
        self.show_dashboard()

    def create_mission_info(self, parent):
        panel = self.frame(
            parent,
            self.c["panel"],
            padx=16,
            pady=12
        )
        panel.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 10)
        )

        self.label(
            panel,
            "MISSION PARAMETERS",
            9,
            self.c["blue"],
            "bold"
        ).pack(anchor="w", pady=(0, 9))

        information = [
            ("TOTAL QUESTIONS", "05"),
            ("MISSION DURATION", "05:00"),
            ("STARTING LIVES", "02"),
            ("CORRECT ANSWER", "+20 SEC"),
            ("WRONG ANSWER", "-1 LIFE")
        ]

        for title, value in information:
            row = self.frame(panel, self.c["panel"])
            row.pack(fill="x", pady=2)

            self.label(
                row,
                title,
                8,
                self.c["muted"],
                "bold"
            ).pack(side="left")

            self.label(
                row,
                value,
                8,
                self.c["white"],
                "bold"
            ).pack(side="right")

    def create_player_status(self, parent):
        panel = self.frame(
            parent,
            self.c["panel"],
            width=270,
            padx=16,
            pady=12
        )
        panel.pack(side="right", fill="both")
        panel.pack_propagate(False)

        self.label(
            panel,
            "PILOT PROFILE",
            9,
            self.c["blue"],
            "bold"
        ).pack(anchor="w", pady=(0, 9))

        entries = self.load_leaderboard()

        player_entries = [
            item for item in entries
            if item.get(
                "username",
                item.get("name", "")
            ) == self.username and self.username
        ]

        total_score = sum(
            self.number_from_entry(item)
            for item in player_entries
        )

        missions = len(player_entries)

        ranked = sorted(
            entries,
            key=self.number_from_entry,
            reverse=True
        )

        rank = "-"

        if player_entries:
            best_entry = max(
                player_entries,
                key=self.number_from_entry
            )

            best_score = self.number_from_entry(best_entry)

            for index, item in enumerate(ranked, start=1):
                if (
                    self.number_from_entry(item) == best_score
                    and item.get(
                        "username",
                        item.get("name", "")
                    ) == self.username
                ):
                    rank = f"#{index}"
                    break

        profile_data = [
            ("USERNAME", self.username or "GUEST PILOT"),
            ("CURRENT RANK", rank),
            ("TOTAL SCORE", str(total_score)),
            ("MISSIONS COMPLETED", str(missions))
        ]

        for title, value in profile_data:
            row = self.frame(panel, self.c["panel"])
            row.pack(fill="x", pady=3)

            self.label(
                row,
                title,
                7,
                self.c["muted"],
                "bold"
            ).pack(side="left")

            self.label(
                row,
                value,
                8,
                self.c["gold"] if title == "CURRENT RANK" else self.c["white"],
                "bold"
            ).pack(side="right")

    def show_start_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Launch Mission")
        dialog.geometry("470x510")
        dialog.resizable(False, False)
        dialog.configure(bg=self.c["sidebar"])
        dialog.transient(self.root)
        dialog.grab_set()

        content = self.frame(dialog, self.c["sidebar"])
        content.pack(fill="both", expand=True, padx=28, pady=25)

        self.label(
            content,
            "MISSION INITIATION",
            9,
            self.c["gold"],
            "bold"
        ).pack(anchor="w")

        self.label(
            content,
            "Prepare for launch",
            24,
            self.c["white"],
            "bold"
        ).pack(anchor="w", pady=(5, 25))

        self.label(
            content,
            "PILOT IDENTIFICATION",
            8,
            self.c["muted"],
            "bold"
        ).pack(anchor="w", pady=(0, 7))

        username_entry = self.entry(content)
        username_entry.pack(fill="x", ipady=12)
        username_entry.focus_set()

        self.label(
            content,
            "MISSION DESTINATION",
            8,
            self.c["muted"],
            "bold"
        ).pack(anchor="w", pady=(22, 10))

        selected_level = tk.StringVar(
            value=self.selected_level
        )

        level_options = [
            ("noob", "PLANET NOVA", self.c["green"]),
            ("pro", "PLANET ORION", self.c["blue"]),
            ("hacker", "PLANET ABYSS", self.c["purple"])
        ]

        for value, title, color in level_options:
            row = self.frame(content, self.c["panel"])
            row.pack(fill="x", pady=4)

            tk.Radiobutton(
                row,
                text=title,
                variable=selected_level,
                value=value,
                bg=self.c["panel"],
                fg=color,
                selectcolor=self.c["panel3"],
                activebackground=self.c["panel"],
                activeforeground=color,
                font=("Segoe UI", 9, "bold"),
                anchor="w",
                padx=12,
                pady=10
            ).pack(fill="x")

        def launch():
            username = username_entry.get().strip()

            if not username:
                messagebox.showwarning(
                    "Pilot Identification",
                    "Please enter your username.",
                    parent=dialog
                )
                return

            if len(username) > 20:
                messagebox.showwarning(
                    "Pilot Identification",
                    "Username must be 20 characters or less.",
                    parent=dialog
                )
                return

            self.username = username
            self.level = selected_level.get()
            self.selected_level = self.level

            dialog.destroy()
            self.start_game()

        self.button(
            content,
            "INITIATE LAUNCH  →",
            launch,
            self.c["purple"],
            self.c["white"]
        ).pack(fill="x", pady=(20, 0))

    def load_questions(self):
        with open(
            self.questions_path,
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)

        level_questions = data.get(self.level)

        if not isinstance(level_questions, list):
            raise ValueError(
                f"Questions for {self.level.upper()} were not found."
            )

        if len(level_questions) < self.total_questions:
            raise ValueError(
                f"Level {self.level.upper()} requires at least "
                f"{self.total_questions} questions."
            )

        selected = random.sample(
            level_questions,
            self.total_questions
        )

        if not all(
            isinstance(question, dict)
            for question in selected
        ):
            raise ValueError("Invalid question data.")

        return selected

    def start_game(self):
        self.stop_timer()

        self.remaining_time = 300
        self.lives = 2
        self.score = 0
        self.speed_points = 0
        self.correct_answers = 0
        self.question_index = 0
        self.question_number = 1
        self.submitting = False
        self.result_saved = False
        self.backend_mode = False

        self.engine = QuizEngine()

        try:
            self.questions = self.load_questions()
        except (FileNotFoundError, json.JSONDecodeError, ValueError) as error:
            messagebox.showerror(
                "Mission Error",
                str(error)
            )
            self.show_dashboard()
            return

        result = self.engine.start_game(
            self.username,
            self.level
        )

        backend_question = self.extract_question(result)

        if backend_question is None:
            backend_question = self.get_engine_question()

        if backend_question is not None:
            self.current_question = backend_question
            self.backend_mode = True
        else:
            self.current_question = self.questions[0]
            self.backend_mode = False

        self.remaining_time = self.read_number(
            result,
            ["time_left", "sisa_waktu"],
            300
        )

        self.lives = self.read_number(
            result,
            ["lives", "nyawa"],
            2
        )

        self.score = self.read_number(
            result,
            ["score_dasar", "skor_dasar"],
            0
        )

        self.game_active = True
        self.question_start_time = time.monotonic()

        self.show_quiz_page()
        self.schedule_timer()

    def read_number(self, data, keys, default=None):
        if isinstance(data, dict):
            for key in keys:
                value = data.get(key)

                if isinstance(value, (int, float)):
                    return value

        return default

    def extract_question(self, data):
        if not isinstance(data, dict):
            return None

        for key in [
            "question",
            "current_question",
            "next_question",
            "question_data",
            "soal",
            "current_soal"
        ]:
            value = data.get(key)

            if isinstance(value, dict):
                return value

        question_keys = [
            "question_text",
            "prompt",
            "starter_code",
            "options",
            "test_cases"
        ]

        if any(key in data for key in question_keys):
            return data

        return None

    def get_engine_question(self):
        if self.engine is None:
            return None

        for attribute in [
            "current_question",
            "question",
            "soal_sekarang"
        ]:
            value = getattr(
                self.engine,
                attribute,
                None
            )

            if isinstance(value, dict):
                return value

        selected = getattr(
            self.engine,
            "soal_terpilih",
            None
        )

        index = getattr(
            self.engine,
            "index_soal",
            None
        )

        if isinstance(selected, list) and selected:
            if isinstance(index, int):
                if 0 <= index < len(selected):
                    if isinstance(selected[index], dict):
                        return selected[index]

                if 1 <= index <= len(selected):
                    if isinstance(selected[index - 1], dict):
                        return selected[index - 1]

        return None

    def question_text(self):
        for key in [
            "question",
            "question_text",
            "prompt",
            "soal",
            "description"
        ]:
            value = self.current_question.get(key)

            if isinstance(value, str) and value.strip():
                return value

        return "Complete the Python programming challenge."

    def show_quiz_page(self):
        self.clear_screen()

        outer = self.frame(self.root)
        outer.pack(fill="both", expand=True)

        header = self.frame(
            outer,
            self.c["sidebar"],
            height=72
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        brand = self.frame(header, self.c["sidebar"])
        brand.pack(side="left", padx=24)

        self.label(
            brand,
            "PYCHALLENGE",
            15,
            self.c["white"],
            "bold"
        ).pack(anchor="w", pady=(13, 0))

        self.label(
            brand,
            "COSMIC FRONTIER / MISSION ARENA",
            7,
            self.c["blue"],
            "bold"
        ).pack(anchor="w")

        self.label(
            header,
            self.level.upper() + " MISSION",
            9,
            self.c["gold"],
            "bold"
        ).pack(side="left", padx=30)

        self.timer_label = self.label(
            header,
            "05:00",
            16,
            self.c["green"],
            "bold"
        )
        self.timer_label.pack(side="right", padx=22)

        self.lives_label = self.label(
            header,
            "♥  ♥",
            14,
            self.c["red"],
            "bold"
        )
        self.lives_label.pack(side="right", padx=18)

        self.score_label = self.label(
            header,
            "SCORE  0",
            9,
            self.c["white"],
            "bold"
        )
        self.score_label.pack(side="right", padx=18)

        content = self.frame(outer)
        content.pack(
            fill="both",
            expand=True,
            padx=24,
            pady=18
        )

        status = self.frame(content)
        status.pack(fill="x", pady=(0, 12))

        self.label(
            status,
            "MISSION IN PROGRESS",
            8,
            self.c["muted"],
            "bold"
        ).pack(side="left")

        self.progress_label = self.label(
            status,
            f"QUESTION {self.question_number:02d} / {self.total_questions:02d}",
            8,
            self.c["blue"],
            "bold"
        )
        self.progress_label.pack(side="right")

        progress_bg = self.frame(
            content,
            self.c["panel2"],
            height=4
        )
        progress_bg.pack(fill="x", pady=(0, 15))

        self.progress_fill = self.frame(
            progress_bg,
            self.c["blue"],
            height=4
        )
        self.progress_fill.place(
            relwidth=self.question_number / self.total_questions,
            relheight=1
        )

        workspace = self.frame(content)
        workspace.pack(fill="both", expand=True)

        left = self.frame(
            workspace,
            self.c["panel"],
            highlightthickness=1,
            highlightbackground=self.c["border"]
        )
        left.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 12)
        )

        right = self.frame(
            workspace,
            self.c["panel"],
            width=430,
            highlightthickness=1,
            highlightbackground=self.c["border"]
        )
        right.pack(side="right", fill="both")
        right.pack_propagate(False)

        self.build_question_panel(left)
        self.build_answer_panel(right)

        footer = self.frame(
            outer,
            self.c["sidebar"],
            height=65
        )
        footer.pack(side="bottom", fill="x")
        footer.pack_propagate(False)

        self.label(
            footer,
            "CTRL + ENTER  /  SUBMIT ANSWER",
            8,
            self.c["muted"],
            "bold"
        ).pack(side="left", padx=24, pady=22)

        self.button(
            footer,
            "EXIT MISSION",
            self.confirm_exit,
            self.c["panel2"],
            self.c["white"],
            pady=9
        ).pack(side="right", padx=(8, 22), pady=10)

        self.submit_button = self.button(
            footer,
            "SUBMIT ANSWER  →",
            self.submit_answer,
            self.c["purple"],
            self.c["white"],
            width=19,
            pady=9
        )
        self.submit_button.pack(side="right", pady=10)

        self.update_status()

    def build_question_panel(self, parent):
        self.label(
            parent,
            "TRANSMISSION / PROBLEM STATEMENT",
            8,
            self.c["blue"],
            "bold"
        ).pack(anchor="w", padx=23, pady=(22, 12))

        self.label(
            parent,
            self.question_text(),
            16,
            self.c["white"],
            "bold",
            wraplength=560,
            justify="left"
        ).pack(anchor="w", padx=23, pady=(0, 15))

        extra = self.current_question.get(
            "instruction",
            self.current_question.get("description", "")
        )

        if extra and extra != self.question_text():
            self.label(
                parent,
                str(extra),
                10,
                self.c["muted"],
                wraplength=560,
                justify="left"
            ).pack(anchor="w", padx=23, pady=(0, 14))

        code = self.current_question.get(
            "code",
            self.current_question.get("example_code", "")
        )

        if code:
            self.label(
                parent,
                "CODE REFERENCE",
                8,
                self.c["muted"],
                "bold"
            ).pack(anchor="w", padx=23, pady=(12, 8))

            code_box = tk.Text(
                parent,
                height=8,
                bg=self.c["panel3"],
                fg=self.c["blue"],
                font=("Consolas", 10),
                relief="flat",
                bd=0,
                padx=15,
                pady=13,
                wrap="none"
            )
            code_box.pack(fill="x", padx=23)
            code_box.insert("1.0", str(code))
            code_box.configure(state="disabled")

        instruction = (
            "SELECT AN ANSWER IN THE MISSION PANEL."
            if self.level == "noob"
            else "WRITE YOUR SOLUTION IN THE CODE EDITOR."
        )

        self.label(
            parent,
            instruction,
            8,
            self.c["muted"],
            "bold"
        ).pack(anchor="w", padx=23, pady=(25, 10))

        footer = self.frame(parent, self.c["panel"])
        footer.pack(side="bottom", fill="x", padx=23, pady=18)

        self.label(
            footer,
            f"DESTINATION: {self.level.upper()}",
            8,
            self.c["muted"],
            "bold"
        ).pack(side="left")

        self.label(
            footer,
            f"PILOT: {self.username}",
            8,
            self.c["muted"],
            "bold"
        ).pack(side="right")

    def build_answer_panel(self, parent):
        top = self.frame(parent, self.c["panel"])
        top.pack(fill="x", padx=18, pady=(18, 12))

        self.label(
            top,
            "MISSION RESPONSE",
            10,
            self.c["white"],
            "bold"
        ).pack(anchor="w")

        self.label(
            top,
            "Submit your solution",
            8,
            self.c["muted"]
        ).pack(anchor="w", pady=(3, 0))

        answer_area = self.frame(parent, self.c["panel"])
        answer_area.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=(0, 12)
        )

        self.answer_editor = None

        if self.level == "noob":
            self.build_multiple_choice(answer_area)
        else:
            self.build_code_editor(answer_area)

        console_header = self.frame(parent, self.c["panel"])
        console_header.pack(fill="x", padx=18, pady=(0, 7))

        self.label(
            console_header,
            "MISSION CONSOLE",
            8,
            self.c["blue"],
            "bold"
        ).pack(side="left")

        self.label(
            console_header,
            "SYSTEM OUTPUT",
            7,
            self.c["muted"]
        ).pack(side="right")

        self.output_widget = tk.Text(
            parent,
            height=5,
            bg=self.c["panel3"],
            fg=self.c["muted"],
            font=("Consolas", 9),
            relief="flat",
            bd=0,
            padx=12,
            pady=10,
            wrap="word",
            state="disabled"
        )
        self.output_widget.pack(
            fill="x",
            padx=18,
            pady=(0, 17)
        )

    def build_multiple_choice(self, parent):
        options = self.current_question.get(
            "options",
            self.current_question.get(
                "choices",
                self.current_question.get("pilihan", {})
            )
        )

        if isinstance(options, list):
            options = {
                chr(65 + index): value
                for index, value in enumerate(options)
            }

        if not isinstance(options, dict) or not options:
            self.label(
                parent,
                "Answer choices were not found.",
                10,
                self.c["red"]
            ).pack(anchor="w", padx=12, pady=15)
            return

        for key, value in options.items():
            tk.Radiobutton(
                parent,
                text=f"{key}.   {value}",
                variable=self.selected_answer,
                value=str(key),
                bg=self.c["panel"],
                fg=self.c["white"],
                selectcolor=self.c["panel3"],
                activebackground=self.c["panel"],
                activeforeground=self.c["blue"],
                font=("Segoe UI", 10),
                anchor="w",
                justify="left",
                wraplength=350,
                padx=12,
                pady=12,
                highlightthickness=0
            ).pack(fill="x", pady=4)

    def build_code_editor(self, parent):
        starter_code = self.current_question.get(
            "starter_code",
            self.current_question.get("code", "")
        )

        self.label(
            parent,
            "PYTHON 3 / CODE EDITOR",
            8,
            self.c["blue"],
            "bold"
        ).pack(anchor="w", padx=10, pady=(10, 8))

        editor_frame = self.frame(parent, self.c["panel3"])
        editor_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(0, 10)
        )

        editor_scroll = tk.Scrollbar(
            editor_frame,
            orient="vertical"
        )
        editor_scroll.pack(side="right", fill="y")

        self.answer_editor = tk.Text(
            editor_frame,
            bg=self.c["panel3"],
            fg=self.c["white"],
            insertbackground=self.c["blue"],
            selectbackground=self.c["purple"],
            selectforeground=self.c["white"],
            font=("Consolas", 10),
            relief="flat",
            bd=0,
            padx=12,
            pady=12,
            wrap="none",
            undo=True,
            yscrollcommand=editor_scroll.set
        )
        self.answer_editor.pack(
            side="left",
            fill="both",
            expand=True
        )

        editor_scroll.configure(
            command=self.answer_editor.yview
        )

        self.answer_editor.insert(
            "1.0",
            str(starter_code)
        )

        self.answer_editor.focus_set()

    def update_status(self):
        minutes = max(0, int(self.remaining_time)) // 60
        seconds = max(0, int(self.remaining_time)) % 60

        if hasattr(self, "timer_label"):
            self.timer_label.configure(
                text=f"{minutes:02d}:{seconds:02d}",
                fg=(
                    self.c["red"]
                    if self.remaining_time <= 30
                    else self.c["green"]
                )
            )

        if hasattr(self, "lives_label"):
            self.lives_label.configure(
                text="♥  " * max(0, int(self.lives))
            )

        if hasattr(self, "score_label"):
            self.score_label.configure(
                text=f"SCORE  {self.score + self.speed_points}"
            )

        if hasattr(self, "progress_label"):
            self.progress_label.configure(
                text=(
                    f"QUESTION {self.question_number:02d} / "
                    f"{self.total_questions:02d}"
                )
            )

        if hasattr(self, "progress_fill"):
            self.progress_fill.place(
                relwidth=min(
                    self.question_number / self.total_questions,
                    1
                ),
                relheight=1
            )

    def schedule_timer(self):
        if self.game_active and self.timer_job is None:
            self.timer_job = self.root.after(
                1000,
                self.timer_tick
            )

    def timer_tick(self):
        self.timer_job = None

        if not self.game_active:
            return

        self.remaining_time = max(
            0,
            self.remaining_time - 1
        )

        self.update_status()

        if self.remaining_time <= 0:
            self.finish_game()
            return

        self.schedule_timer()

    def get_user_answer(self):
        if self.level == "noob":
            return self.selected_answer.get().strip()

        if self.answer_editor is not None:
            return self.answer_editor.get(
                "1.0",
                "end-1c"
            ).strip()

        return ""

    def submit_answer(self):
        if not self.game_active or self.submitting:
            return

        answer = self.get_user_answer()

        if not answer:
            messagebox.showwarning(
                "Mission Response",
                "Please select or enter your answer."
            )
            return

        self.submitting = True

        if self.submit_button is not None:
            self.submit_button.configure(
                state="disabled",
                text="PROCESSING..."
            )

        time_taken = max(
            0,
            time.monotonic() - self.question_start_time
        )

        if self.backend_mode:
            result = self.engine.submit_answer(
                answer,
                time_taken
            )

            self.process_backend_result(
                result,
                time_taken
            )

        else:
            result = grade_answer(
                self.level,
                self.current_question,
                answer
            )

            self.process_local_result(
                result,
                time_taken
            )

    def apply_score(self, is_correct, time_taken, result):
        if not isinstance(result, dict):
            result = {}

        bonus = 0

        if time_taken <= 5:
            bonus = 10
        elif time_taken <= 10:
            bonus = 6
        elif time_taken <= 20:
            bonus = 3

        multiplier = {
            "noob": 1,
            "pro": 3,
            "hacker": 6
        }.get(self.level, 1)

        if is_correct:
            self.correct_answers += 1

        if self.backend_mode:
            backend_score = self.read_number(
                result,
                ["score_dasar", "skor_dasar"],
                None
            )

            backend_speed = self.read_number(
                result,
                ["speed_points"],
                None
            )

            backend_bonus = self.read_number(
                result,
                ["bonus_speed"],
                None
            )

            backend_time = self.read_number(
                result,
                ["time_left", "sisa_waktu"],
                None
            )

            backend_lives = self.read_number(
                result,
                ["lives", "nyawa"],
                None
            )

            if backend_score is not None:
                self.score = backend_score
            elif is_correct:
                self.score += 20

            if backend_speed is not None:
                self.speed_points = backend_speed
            elif backend_bonus is not None:
                self.speed_points += backend_bonus
            elif is_correct:
                self.speed_points += bonus * multiplier

            if backend_time is not None:
                self.remaining_time = backend_time
            elif is_correct:
                self.remaining_time += 20

            if backend_lives is not None:
                self.lives = backend_lives
            elif not is_correct:
                self.lives -= 1

        else:
            if is_correct:
                self.score += 20
                self.speed_points += bonus * multiplier
                self.remaining_time += 20
            else:
                self.lives -= 1

        self.remaining_time = max(0, self.remaining_time)
        self.lives = max(0, self.lives)

    def process_backend_result(self, result, time_taken):
        if not isinstance(result, dict):
            result = {}

        is_correct = result.get("is_correct")

        if is_correct is None:
            status = str(
                result.get("status", "")
            ).lower()

            is_correct = status in [
                "correct",
                "benar",
                "success"
            ]

        is_correct = bool(is_correct)

        self.apply_score(
            is_correct,
            time_taken,
            result
        )

        message = str(
            result.get(
                "message",
                "Correct answer." if is_correct else "Incorrect answer."
            )
        )

        output = str(result.get("output", ""))

        self.display_output(
            message + ("\n\n" + output if output else ""),
            self.c["green"] if is_correct else self.c["red"]
        )

        self.update_status()

        status = str(result.get("status", "")).lower()
        game_over = bool(result.get("game_over", False))

        if status == "game_over":
            game_over = True

        if self.lives <= 0 or self.remaining_time <= 0:
            game_over = True

        if game_over:
            self.root.after(900, self.finish_game)
            return

        next_question = self.extract_question(result)

        if next_question is None:
            next_question = self.get_engine_question()

        self.question_index += 1

        self.question_number = self.read_number(
            result,
            ["question_number"],
            self.question_number + 1
        )

        if self.question_number > self.total_questions:
            self.root.after(900, self.finish_game)
            return

        if next_question is not None:
            self.current_question = next_question

        elif self.question_index < len(self.questions):
            self.current_question = self.questions[
                self.question_index
            ]
            self.backend_mode = False

        else:
            self.root.after(900, self.finish_game)
            return

        self.root.after(900, self.show_next_question)

    def process_local_result(self, result, time_taken):
        if not isinstance(result, dict):
            result = {}

        is_correct = bool(
            result.get("is_correct", False)
        )

        self.apply_score(
            is_correct,
            time_taken,
            result
        )

        message = str(
            result.get(
                "message",
                "Correct answer." if is_correct else "Incorrect answer."
            )
        )

        output = str(result.get("output", ""))

        self.display_output(
            message + ("\n\n" + output if output else ""),
            self.c["green"] if is_correct else self.c["red"]
        )

        self.update_status()

        if self.lives <= 0 or self.remaining_time <= 0:
            self.root.after(900, self.finish_game)
            return

        self.question_index += 1
        self.question_number += 1

        if self.question_index >= self.total_questions:
            self.root.after(900, self.finish_game)
            return

        self.current_question = self.questions[
            self.question_index
        ]

        self.root.after(900, self.show_next_question)

    def display_output(self, text, color=None):
        if self.output_widget is None:
            return

        self.output_widget.configure(state="normal")
        self.output_widget.delete("1.0", "end")
        self.output_widget.insert("1.0", str(text))
        self.output_widget.configure(
            state="disabled",
            fg=color or self.c["muted"]
        )

    def show_next_question(self):
        if not self.game_active:
            return

        self.submitting = False
        self.selected_answer.set("")
        self.question_start_time = time.monotonic()

        self.answer_editor = None
        self.output_widget = None
        self.submit_button = None

        self.show_quiz_page()

    def confirm_exit(self):
        answer = messagebox.askyesno(
            "Abort Mission",
            "Are you sure you want to leave this mission?"
        )

        if answer:
            self.game_active = False
            self.stop_timer()
            self.show_dashboard()

    def calculate_grade(self, score, backend_result=None):
        if isinstance(backend_result, dict):
            grade = backend_result.get(
                "grade",
                backend_result.get("rank")
            )

            if grade:
                return str(grade)

        if score >= 90:
            return "A"
        if score >= 80:
            return "B"
        if score >= 70:
            return "C"
        if score >= 60:
            return "D"

        return "E"

    def finish_game(self):
        if not self.game_active:
            return

        self.game_active = False
        self.submitting = False
        self.stop_timer()

        backend_result = {}

        if self.backend_mode:
            backend_result = self.engine.get_final_result()

            if not isinstance(backend_result, dict):
                backend_result = {}

        final_score = self.score + self.speed_points

        backend_final_score = self.read_number(
            backend_result,
            ["final_score", "total_score", "skor_akhir"],
            None
        )

        if backend_final_score is not None:
            final_score = backend_final_score

        grade = self.calculate_grade(
            final_score,
            backend_result
        )

        if not self.backend_mode:
            self.save_local_result(
                final_score,
                grade
            )

        self.show_result_page(
            final_score,
            grade
        )

    def save_local_result(self, final_score, grade):
        if self.result_saved:
            return

        self.result_saved = True

        entries = self.load_leaderboard()

        entries.append({
            "username": self.username,
            "level": self.level,
            "score": final_score,
            "grade": grade,
            "date": datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        })

        with open(
            self.leaderboard_path,
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                entries,
                file,
                indent=4,
                ensure_ascii=False
            )

    def show_result_page(self, final_score, grade):
        self.clear_screen()

        main = self.frame(self.root)
        main.pack(fill="both", expand=True)

        self.create_sidebar(main, "dashboard")

        content = self.frame(main)
        content.pack(
            side="left",
            fill="both",
            expand=True,
            padx=40,
            pady=30
        )

        self.label(
            content,
            "MISSION REPORT / DEBRIEFING",
            9,
            self.c["muted"],
            "bold"
        ).pack(anchor="w")

        self.label(
            content,
            "Mission completed",
            27,
            self.c["white"],
            "bold"
        ).pack(anchor="w", pady=(5, 20))

        panel = self.frame(content, self.c["panel"])
        panel.pack(fill="x")

        self.label(
            panel,
            "FINAL MISSION SCORE",
            9,
            self.c["gold"],
            "bold"
        ).pack(pady=(30, 5))

        self.label(
            panel,
            str(final_score),
            60,
            self.c["white"],
            "bold"
        ).pack()

        self.label(
            panel,
            "POINTS",
            8,
            self.c["muted"],
            "bold"
        ).pack(pady=(0, 25))

        stats = self.frame(panel, self.c["panel"])
        stats.pack(fill="x", padx=25, pady=(0, 25))

        stat_data = [
            ("PILOT", self.username),
            ("PLANET", self.level.upper()),
            ("GRADE", grade),
            ("CORRECT", str(self.correct_answers)),
            ("LIVES LEFT", str(max(0, self.lives)))
        ]

        for title, value in stat_data:
            block = self.frame(stats, self.c["panel2"])
            block.pack(
                side="left",
                fill="both",
                expand=True,
                padx=5
            )

            self.label(
                block,
                title,
                7,
                self.c["muted"],
                "bold"
            ).pack(pady=(14, 6))

            self.label(
                block,
                value,
                12,
                self.c["white"],
                "bold"
            ).pack(pady=(0, 14))

        actions = self.frame(content)
        actions.pack(fill="x", pady=22)

        self.button(
            actions,
            "RETURN TO COMMAND CENTER",
            self.show_dashboard
        ).pack(side="left")

        self.button(
            actions,
            "VIEW LEADERBOARD",
            self.show_leaderboard,
            self.c["panel2"],
            self.c["white"]
        ).pack(side="left", padx=10)

    def number_from_entry(self, entry):
        for key in [
            "score",
            "final_score",
            "total_score",
            "skor",
            "skor_akhir"
        ]:
            value = entry.get(key)

            if isinstance(value, (int, float)):
                return value

        return 0

    def load_leaderboard(self):
        try:
            with open(
                self.leaderboard_path,
                "r",
                encoding="utf-8"
            ) as file:
                data = json.load(file)

            if isinstance(data, list):
                return data

            if isinstance(data, dict):
                return data.get("leaderboard", [])

        except (FileNotFoundError, json.JSONDecodeError):
            return []

        return []

    def show_leaderboard(self):
        self.game_active = False
        self.stop_timer()
        self.clear_screen()

        main = self.frame(self.root)
        main.pack(fill="both", expand=True)

        self.create_sidebar(main, "leaderboard")

        content = self.frame(main)
        content.pack(
            side="left",
            fill="both",
            expand=True,
            padx=32,
            pady=27
        )

        self.label(
            content,
            "GALAXY RANKING / PILOT DATABASE",
            8,
            self.c["muted"],
            "bold"
        ).pack(anchor="w")

        self.label(
            content,
            "Leaderboard",
            25,
            self.c["white"],
            "bold"
        ).pack(anchor="w", pady=(4, 20))

        table_frame = self.frame(content, self.c["panel"])
        table_frame.pack(fill="both", expand=True)

        table = tk.Frame(
            table_frame,
            bg=self.c["panel"]
        )
        table.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        headers = [
            ("RANK", 8),
            ("PILOT", 22),
            ("PLANET", 15),
            ("SCORE", 12),
            ("GRADE", 10),
            ("MISSION DATE", 20)
        ]

        for column, (title, width) in enumerate(headers):
            self.label(
                table,
                title,
                8,
                self.c["blue"],
                "bold",
                width=width,
                anchor="center",
                bg=self.c["panel2"],
                pady=12
            ).grid(
                row=0,
                column=column,
                sticky="nsew",
                padx=2,
                pady=2
            )

            table.grid_columnconfigure(
                column,
                weight=1
            )

        entries = sorted(
            self.load_leaderboard(),
            key=self.number_from_entry,
            reverse=True
        )

        for row_number, item in enumerate(entries, start=1):
            values = [
                f"#{row_number}",
                item.get("username", item.get("name", "Unknown")),
                str(item.get("level", "-")).upper(),
                str(self.number_from_entry(item)),
                str(item.get("grade", "-")),
                str(item.get("date", "-"))
            ]

            row_color = (
                self.c["panel"]
                if row_number % 2
                else self.c["panel2"]
            )

            for column, value in enumerate(values):
                self.label(
                    table,
                    value,
                    9,
                    self.c["gold"] if column == 0 else self.c["white"],
                    "bold" if column == 0 else "normal",
                    width=headers[column][1],
                    bg=row_color,
                    pady=12,
                    anchor="center"
                ).grid(
                    row=row_number,
                    column=column,
                    sticky="nsew",
                    padx=2,
                    pady=2
                )

        if not entries:
            self.label(
                content,
                "No mission records available yet.",
                10,
                self.c["muted"]
            ).pack(anchor="w", pady=15)

        self.button(
            content,
            "RETURN TO COMMAND CENTER",
            self.show_dashboard,
            self.c["panel2"],
            self.c["white"]
        ).pack(anchor="w", pady=18)

    def show_achievement(self):
        self.game_active = False
        self.stop_timer()
        self.clear_screen()

        main = self.frame(self.root)
        main.pack(fill="both", expand=True)

        self.create_sidebar(main, "achievement")

        content = self.frame(main)
        content.pack(
            side="left",
            fill="both",
            expand=True,
            padx=35,
            pady=30
        )

        self.label(
            content,
            "PILOT RECORD / MILESTONES",
            8,
            self.c["muted"],
            "bold"
        ).pack(anchor="w")

        self.label(
            content,
            "Achievements",
            25,
            self.c["white"],
            "bold"
        ).pack(anchor="w", pady=(5, 20))

        entries = [
            item for item in self.load_leaderboard()
            if item.get(
                "username",
                item.get("name", "")
            ) == self.username
        ]

        total_missions = len(entries)

        total_score = sum(
            self.number_from_entry(item)
            for item in entries
        )

        achievements = [
            (
                "FIRST CONTACT",
                "Complete your first mission.",
                total_missions >= 1
            ),
            (
                "GALAXY EXPLORER",
                "Complete five missions.",
                total_missions >= 5
            ),
            (
                "STAR COLLECTOR",
                "Reach 100 total score.",
                total_score >= 100
            ),
            (
                "COSMIC LEGEND",
                "Reach 500 total score.",
                total_score >= 500
            )
        ]

        for title, description, unlocked in achievements:
            card = self.frame(
                content,
                self.c["panel"],
                padx=20,
                pady=18
            )
            card.pack(fill="x", pady=6)

            status_color = (
                self.c["gold"]
                if unlocked
                else self.c["muted"]
            )

            self.label(
                card,
                "◆" if unlocked else "◇",
                20,
                status_color,
                "bold"
            ).pack(side="left", padx=(0, 18))

            details = self.frame(card, self.c["panel"])
            details.pack(side="left")

            self.label(
                details,
                title,
                10,
                status_color,
                "bold"
            ).pack(anchor="w")

            self.label(
                details,
                description,
                9,
                self.c["muted"]
            ).pack(anchor="w", pady=(4, 0))

            self.label(
                card,
                "UNLOCKED" if unlocked else "LOCKED",
                8,
                status_color,
                "bold"
            ).pack(side="right")

        self.button(
            content,
            "RETURN TO COMMAND CENTER",
            self.show_dashboard,
            self.c["panel2"],
            self.c["white"]
        ).pack(anchor="w", pady=20)

    def show_about(self):
        self.game_active = False
        self.stop_timer()
        self.clear_screen()

        main = self.frame(self.root)
        main.pack(fill="both", expand=True)

        self.create_sidebar(main, "about")

        content = self.frame(main)
        content.pack(
            side="left",
            fill="both",
            expand=True,
            padx=38,
            pady=32
        )

        self.label(
            content,
            "PROJECT INFORMATION / GALAXY ARCHIVE",
            8,
            self.c["muted"],
            "bold"
        ).pack(anchor="w")

        self.label(
            content,
            "About PyChallenge",
            26,
            self.c["white"],
            "bold"
        ).pack(anchor="w", pady=(5, 23))

        panel = self.frame(content, self.c["panel"])
        panel.pack(fill="x")

        self.label(
            panel,
            "COSMIC FRONTIER",
            20,
            self.c["blue"],
            "bold"
        ).pack(anchor="w", padx=24, pady=(25, 12))

        description = (
            "PyChallenge is a Python programming challenge game "
            "designed as a journey through the universe of programming. "
            "Players explore different planets, solve coding missions, "
            "and improve their Python skills."
        )

        self.label(
            panel,
            description,
            10,
            self.c["white"],
            wraplength=750,
            justify="left"
        ).pack(anchor="w", padx=24, pady=(0, 24))

        self.label(
            panel,
            "MISSION FEATURES",
            9,
            self.c["gold"],
            "bold"
        ).pack(anchor="w", padx=24, pady=(0, 10))

        features = [
            "Three destinations: Planet Nova, Planet Orion, and Planet Abyss.",
            "Five randomized programming questions per mission.",
            "Countdown timer and life system.",
            "Points and speed bonuses.",
            "Leaderboard and player achievements."
        ]

        for feature in features:
            self.label(
                panel,
                f"—  {feature}",
                9,
                self.c["muted"]
            ).pack(anchor="w", padx=24, pady=5)

        self.button(
            content,
            "RETURN TO COMMAND CENTER",
            self.show_dashboard,
            self.c["panel2"],
            self.c["white"]
        ).pack(anchor="w", pady=20)


if __name__ == "__main__":
    app = ProgrammingChallengeApp()
    app.run()