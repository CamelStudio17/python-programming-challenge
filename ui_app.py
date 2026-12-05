import tkinter as tk
from tkinter import messagebox
import time
from datetime import datetime

from quiz_engine import QuizEngine


class ProgrammingChallengeApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("PyChallenge | Perbatasan Kosmik")
        self.root.geometry("1440x900")
        self.root.minsize(1100, 740)
        self.root.configure(bg="#080B18")
        self.root.bind("<F11>", self.toggle_fullscreen)
        self.root.bind("<Escape>", self.exit_fullscreen)
        self.root.bind("<Control-Return>", self.submit_shortcut)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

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

        self.engine = None
        self.username = ""
        self.level = "noob"
        self.selected_level = "noob"
        self.current_question = {}
        self.total_questions = 5
        self.question_number = 1

        self.remaining_time = 300
        self.lives = 2
        self.score = 0
        self.speed_points = 0
        self.correct_answers = 0
        self.streak = 0

        self.question_start_time = 0.0
        self.timer_job = None
        self.transition_job = None
        self.game_active = False
        self.submitting = False
        self.result_saved = False
        self.fullscreen = False

        self.selected_answer = tk.StringVar(value="")
        self.option_buttons = []
        self.answer_editor = None
        self.output_widget = None
        self.feedback_label = None
        self.submit_button = None
        self.test_button = None
        self.hint_button = None
        self.hero_canvas = None
        self.hero_start_button = None
        self.quiz_status_label = None

        self.show_dashboard()

    @property
    def c(self):
        return self.colors

    def run(self):
        self.root.mainloop()

    def on_close(self):
        self.game_active = False
        self.stop_timer()
        self.stop_transition()
        self.root.destroy()

    def toggle_fullscreen(self, event=None):
        self.fullscreen = not self.fullscreen
        self.root.attributes("-fullscreen", self.fullscreen)

    def exit_fullscreen(self, event=None):
        self.fullscreen = False
        self.root.attributes("-fullscreen", False)

    def submit_shortcut(self, event=None):
        if self.game_active and not self.submitting and self.level != "noob":
            self.submit_answer()

    def stop_timer(self):
        if self.timer_job is not None:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None

    def stop_transition(self):
        if self.transition_job is not None:
            self.root.after_cancel(self.transition_job)
            self.transition_job = None

    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def frame(self, parent, color=None, **kwargs):
        return tk.Frame(
            parent,
            bg=color or self.c["background"],
            **kwargs
        )

    def gambar_bentuk_melengkung(self, canvas, lebar, tinggi, warna, radius, border):
        canvas.delete("bentuk_melengkung")

        x1 = 1
        y1 = 1
        x2 = max(x1 + 2, lebar - 1)
        y2 = max(y1 + 2, tinggi - 1)
        radius = max(1, min(radius, (x2 - x1) // 2, (y2 - y1) // 2))
        diameter = radius * 2
        tag = "bentuk_melengkung"

        canvas.create_rectangle(
            x1 + radius, y1, x2 - radius, y2,
            fill=warna, outline="", tags=tag
        )
        canvas.create_rectangle(
            x1, y1 + radius, x2, y2 - radius,
            fill=warna, outline="", tags=tag
        )

        sudut = [
            (x1, y1, x1 + diameter, y1 + diameter, 90),
            (x2 - diameter, y1, x2, y1 + diameter, 0),
            (x2 - diameter, y2 - diameter, x2, y2, 270),
            (x1, y2 - diameter, x1 + diameter, y2, 180)
        ]

        for ax1, ay1, ax2, ay2, mulai in sudut:
            canvas.create_arc(
                ax1, ay1, ax2, ay2,
                start=mulai,
                extent=90,
                style="pieslice",
                fill=warna,
                outline=warna,
                tags=tag
            )

        if border:
            garis_sudut = [
                (x1, y1, x1 + diameter, y1 + diameter, 90),
                (x2 - diameter, y1, x2, y1 + diameter, 0),
                (x2 - diameter, y2 - diameter, x2, y2, 270),
                (x1, y2 - diameter, x1 + diameter, y2, 180)
            ]
            for ax1, ay1, ax2, ay2, mulai in garis_sudut:
                canvas.create_arc(
                    ax1, ay1, ax2, ay2,
                    start=mulai,
                    extent=90,
                    style="arc",
                    outline=border,
                    width=1,
                    tags=tag
                )

            canvas.create_line(
                x1 + radius, y1, x2 - radius, y1,
                fill=border, width=1, tags=tag
            )
            canvas.create_line(
                x1 + radius, y2, x2 - radius, y2,
                fill=border, width=1, tags=tag
            )
            canvas.create_line(
                x1, y1 + radius, x1, y2 - radius,
                fill=border, width=1, tags=tag
            )
            canvas.create_line(
                x2, y1 + radius, x2, y2 - radius,
                fill=border, width=1, tags=tag
            )

        canvas.tag_lower(tag)

    def rounded_panel(
        self,
        parent,
        warna=None,
        radius=18,
        tinggi=180,
        lebar=None,
        border=None
    ):
        warna = warna or self.c["panel"]
        border = border or self.c["border"]
        warna_latar = parent.cget("bg")

        pembungkus = tk.Frame(parent, bg=warna_latar)
        if lebar is not None:
            pembungkus.configure(width=lebar)
            pembungkus.pack_propagate(False)
        if tinggi is not None:
            pembungkus.configure(height=tinggi)

        kanvas = tk.Canvas(
            pembungkus,
            bg=warna_latar,
            highlightthickness=0,
            bd=0
        )
        if tinggi is not None:
            kanvas.configure(height=tinggi)
        if lebar is not None:
            kanvas.configure(width=lebar)
        kanvas.pack(fill="both", expand=True)

        isi = tk.Frame(kanvas, bg=warna)
        isi.pack_propagate(False)
        jendela = kanvas.create_window(
            (radius // 2, radius // 2),
            window=isi,
            anchor="nw"
        )

        def sesuaikan(event):
            inset = max(8, radius // 2)
            lebar_isi = max(1, event.width - (inset * 2))
            tinggi_isi = max(1, event.height - (inset * 2))

            self.gambar_bentuk_melengkung(
                kanvas,
                event.width,
                event.height,
                warna,
                radius,
                border
            )
            kanvas.coords(jendela, inset, inset)
            kanvas.itemconfigure(
                jendela,
                width=lebar_isi,
                height=tinggi_isi
            )
            isi.configure(
                width=lebar_isi,
                height=tinggi_isi
            )

        kanvas.bind("<Configure>", sesuaikan)
        return pembungkus, isi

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
        return tk.Label(parent, text=text, **options)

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

    def buat_sidebar(self, parent, aktif="beranda"):
        sidebar = self.frame(
            parent,
            self.c["sidebar"],
            width=225
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        brand = self.frame(sidebar, self.c["sidebar"])
        brand.pack(fill="x", padx=20, pady=(28, 30))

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
        logo_canvas.create_oval(4, 4, 34, 34, outline=self.c["blue"], width=2)
        logo_canvas.create_oval(9, 9, 29, 29, outline=self.c["purple"], width=2)
        logo_canvas.create_oval(17, 17, 23, 23, fill=self.c["gold"], outline="")
        logo_canvas.create_line(1, 19, 37, 19, fill=self.c["blue"], width=1)

        brand_text = self.frame(logo, self.c["sidebar"])
        brand_text.pack(side="left")
        self.label(brand_text, "PYCHALLENGE", 15, self.c["white"], "bold").pack(anchor="w")
        self.label(brand_text, "PERBATASAN KOSMIK", 7, self.c["blue"], "bold").pack(anchor="w", pady=(3, 0))

        self.label(
            sidebar,
            "PUSAT KENDALI",
            8,
            self.c["muted"],
            "bold"
        ).pack(anchor="w", padx=22, pady=(0, 12))

        navigasi = [
            ("beranda", "◈", "Beranda", self.show_dashboard),
            ("misi", "◎", "Mulai Misi", self.show_start_dialog),
            ("peringkat", "≡", "Papan Peringkat", self.show_leaderboard),
            ("pencapaian", "◇", "Pencapaian", self.show_achievement),
            ("tentang", "ⓘ", "Tentang", self.show_about)
        ]

        for key, simbol, judul, perintah in navigasi:
            terpilih = key == aktif
            tombol = tk.Button(
                sidebar,
                text=f"{simbol}     {judul}",
                command=perintah,
                bg=self.c["panel"] if terpilih else self.c["sidebar"],
                fg=self.c["blue"] if terpilih else self.c["muted"],
                activebackground=self.c["panel2"],
                activeforeground=self.c["white"],
                font=("Segoe UI", 10, "bold" if terpilih else "normal"),
                anchor="w",
                padx=18,
                pady=12,
                relief="flat",
                bd=0,
                cursor="hand2"
            )
            tombol.pack(fill="x", padx=10, pady=3)
            if terpilih:
                tombol.configure(
                    highlightthickness=1,
                    highlightbackground=self.c["purple"]
                )

        self.frame(sidebar, self.c["border"], height=1).pack(
            fill="x",
            padx=20,
            pady=22
        )

        self.label(sidebar, "STATUS GALAKSI", 8, self.c["muted"], "bold").pack(
            anchor="w",
            padx=22
        )

        status = self.frame(sidebar, self.c["sidebar"])
        status.pack(fill="x", padx=22, pady=(10, 0))
        self.label(status, "●", 9, self.c["green"]).pack(side="left")
        self.label(status, "SISTEM AKTIF", 8, self.c["green"], "bold").pack(
            side="left",
            padx=7
        )

        player = self.frame(
            sidebar,
            self.c["panel"],
            padx=13,
            pady=12
        )
        player.pack(side="bottom", fill="x", padx=12, pady=14)
        self.label(player, "PILOT SAAT INI", 7, self.c["muted"], "bold").pack(anchor="w")
        self.label(
            player,
            self.username if self.username else "PILOT TAMU",
            10,
            self.c["white"],
            "bold"
        ).pack(anchor="w", pady=(5, 2))
        self.label(player, "KELAS PENJELAJAH", 7, self.c["blue"]).pack(anchor="w")

        return sidebar

    def gambar_bintang(self, canvas, lebar, tinggi, jumlah=90):
        for indeks in range(jumlah):
            x = (indeks * 137 + 29) % max(1, lebar)
            y = (indeks * 83 + 17) % max(1, tinggi)
            radius = 1 if indeks % 4 else 2
            warna = [self.c["blue"], self.c["white"], self.c["muted"]][indeks % 3]
            canvas.create_oval(
                x - radius,
                y - radius,
                x + radius,
                y + radius,
                fill=warna,
                outline=""
            )

    def gambar_hero(self, event=None):
        canvas = self.hero_canvas
        if canvas is None or not canvas.winfo_exists():
            return

        lebar = max(canvas.winfo_width(), 700)
        tinggi = max(canvas.winfo_height(), 250)
        canvas.delete("all")
        canvas.create_rectangle(0, 0, lebar, tinggi, fill="#10182C", outline="")
        self.gambar_bintang(canvas, lebar, tinggi, 100)

        canvas.create_oval(
            lebar * 0.56, tinggi * 0.10,
            lebar * 1.05, tinggi * 1.28,
            fill="#172B55", outline=""
        )
        canvas.create_oval(
            lebar * 0.61, tinggi * 0.19,
            lebar * 1.00, tinggi * 1.16,
            fill="#263A72", outline=""
        )
        canvas.create_oval(
            lebar * 0.67, tinggi * 0.27,
            lebar * 0.94, tinggi * 0.93,
            fill="#394D94", outline=""
        )
        canvas.create_oval(
            lebar * 0.70, tinggi * 0.28,
            lebar * 0.81, tinggi * 0.49,
            fill="#5364A8", outline=""
        )
        canvas.create_oval(
            lebar * 0.57, tinggi * 0.42,
            lebar * 1.02, tinggi * 0.76,
            outline=self.c["purple"], width=3
        )
        canvas.create_oval(
            lebar * 0.54, tinggi * 0.38,
            lebar * 1.05, tinggi * 0.80,
            outline=self.c["blue"], width=1
        )
        canvas.create_oval(
            lebar * 0.06, tinggi * 0.80,
            lebar * 0.25, tinggi * 1.22,
            fill="#202B57", outline=""
        )

        canvas.create_text(
            35, 36,
            text="MISI BARU TERSEDIA",
            fill=self.c["gold"],
            font=("Segoe UI", 9, "bold"),
            anchor="w"
        )
        canvas.create_text(
            35, 81,
            text="JELAJAHI SEMESTA",
            fill=self.c["white"],
            font=("Segoe UI", 27, "bold"),
            anchor="w"
        )
        canvas.create_text(
            35, 120,
            text="PYTHON",
            fill=self.c["blue"],
            font=("Segoe UI", 27, "bold"),
            anchor="w"
        )
        canvas.create_text(
            37, 161,
            text="Racik kode, taklukkan tantangan, dan jelajahi galaksi pemrograman.",
            fill=self.c["muted"],
            font=("Segoe UI", 10),
            anchor="w"
        )
        canvas.create_text(
            37, 181,
            text="Buktikan kemampuanmu dan jadilah penjelajah kode terbaik.",
            fill=self.c["muted"],
            font=("Segoe UI", 10),
            anchor="w"
        )
        canvas.create_window(
            112,
            tinggi - 37,
            window=self.hero_start_button,
            width=190,
            height=38
        )
        canvas.create_text(
            lebar - 25,
            tinggi - 17,
            text="SEKTOR 07  /  PERBATASAN GALAKSI",
            fill=self.c["muted"],
            font=("Consolas", 8),
            anchor="e"
        )

    def show_dashboard(self):
        self.game_active = False
        self.submitting = False
        self.stop_timer()
        self.stop_transition()
        self.clear_screen()

        main = self.frame(self.root)
        main.pack(fill="both", expand=True)
        self.buat_sidebar(main, "beranda")

        content = self.frame(main)
        content.pack(
            side="left",
            fill="both",
            expand=True,
            padx=28,
            pady=18
        )

        topbar = self.frame(content)
        topbar.pack(fill="x", pady=(0, 12))
        heading = self.frame(topbar)
        heading.pack(side="left")

        self.label(
            heading,
            "PUSAT MISI / PUSAT KENDALI",
            8,
            self.c["muted"],
            "bold"
        ).pack(anchor="w")
        self.label(
            heading,
            "Selamat Datang, Penjelajah",
            22,
            self.c["white"],
            "bold"
        ).pack(anchor="w", pady=(3, 0))

        right_top = self.frame(topbar)
        right_top.pack(side="right")
        self.label(
            right_top,
            "● GALAKSI TERHUBUNG",
            9,
            self.c["green"],
            "bold"
        ).pack(side="left", padx=(0, 16))
        self.button(
            right_top,
            "LAYAR PENUH",
            self.toggle_fullscreen,
            self.c["panel2"],
            self.c["white"],
            pady=8
        ).pack(side="right")

        hero_outer, hero_container = self.rounded_panel(
            content,
            self.c["panel"],
            radius=20,
            tinggi=270,
            border=self.c["border"]
        )
        hero_outer.pack(fill="x", pady=(0, 13))
        self.hero_canvas = tk.Canvas(
            hero_container,
            height=250,
            bg=self.c["sidebar"],
            highlightthickness=0
        )
        self.hero_canvas.pack(fill="both", expand=True)
        self.hero_start_button = self.button(
            self.hero_canvas,
            "MULAI MISI  →",
            self.show_start_dialog,
            self.c["purple"],
            self.c["white"],
            pady=8
        )
        self.hero_canvas.bind("<Configure>", self.gambar_hero)

        selector_header = self.frame(content)
        selector_header.pack(fill="x", pady=(0, 8))
        self.label(
            selector_header,
            "PILIH TUJUANMU",
            10,
            self.c["white"],
            "bold"
        ).pack(side="left")
        self.label(
            selector_header,
            "TIGA DUNIA  /  TIGA TANTANGAN",
            8,
            self.c["muted"],
            "bold"
        ).pack(side="right")

        destinations = self.frame(content)
        destinations.pack(fill="x", pady=(0, 12))
        self.create_planet_card(
            destinations,
            "noob",
            "PLANET NOVA",
            "PEMULA",
            "Pelajari dasar Python dan logika pemrograman.",
            "#51D6A0",
            "N"
        )
        self.create_planet_card(
            destinations,
            "pro",
            "PLANET ORION",
            "MENENGAH",
            "Tantang pemahaman sintaks, perulangan, dan logika.",
            "#38BDF8",
            "O"
        )
        self.create_planet_card(
            destinations,
            "hacker",
            "PLANET ABYSS",
            "LANJUTAN",
            "Selesaikan algoritma dan tantangan fungsi Python.",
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
        selected = self.selected_level == level
        background = self.c["panel2"] if selected else self.c["panel"]
        card_outer, card = self.rounded_panel(
            parent,
            background,
            radius=18,
            tinggi=178,
            border=color if selected else self.c["border"]
        )
        card_outer.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 11)
        )

        top = self.frame(card, background)
        top.pack(fill="x", padx=15, pady=(9, 2))
        planet_canvas = tk.Canvas(
            top,
            width=48,
            height=48,
            bg=background,
            highlightthickness=0
        )
        planet_canvas.pack(side="left")
        planet_canvas.create_oval(4, 4, 44, 44, outline=color, width=2)
        planet_canvas.create_oval(9, 9, 39, 39, fill=color, outline="")
        planet_canvas.create_oval(15, 13, 24, 22, fill="#FFFFFF", outline="")
        planet_canvas.create_text(
            24, 29,
            text=symbol,
            fill="#10182C",
            font=("Segoe UI", 12, "bold")
        )

        planet_text = self.frame(top, background)
        planet_text.pack(side="left", padx=10)
        self.label(planet_text, planet, 8, color, "bold").pack(anchor="w")
        self.label(
            planet_text,
            level.upper(),
            16,
            self.c["white"],
            "bold"
        ).pack(anchor="w", pady=(3, 0))

        self.label(card, difficulty, 7, color, "bold").pack(
            anchor="w",
            padx=16,
            pady=(2, 4)
        )
        self.label(
            card,
            description,
            9,
            self.c["muted"],
            wraplength=250,
            justify="left"
        ).pack(anchor="w", padx=16, pady=(0, 7))

        teks_tombol = "DIPILIH  ✓" if selected else "PILIH PLANET  →"
        self.button(
            card,
            teks_tombol,
            lambda value=level: self.select_level(value),
            color if selected else self.c["panel"],
            "#080B18" if selected else color,
            font=("Segoe UI", 8, "bold"),
            padx=10,
            pady=7
        ).pack(anchor="w", padx=15, pady=(0, 9))

    def select_level(self, level):
        self.selected_level = level
        self.show_dashboard()

    def load_leaderboard(self):
        return QuizEngine().get_leaderboard(limit=0)

    def total_skor_pemain(self, data):
        return data.get("skor_dasar", 0) + data.get("speed_points", 0)

    def create_mission_info(self, parent):
        panel_outer, panel = self.rounded_panel(
            parent,
            self.c["panel"],
            radius=16,
            tinggi=174
        )
        panel_outer.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 10)
        )
        panel.configure(padx=16, pady=11)
        self.label(
            panel,
            "PARAMETER MISI",
            9,
            self.c["blue"],
            "bold"
        ).pack(anchor="w", pady=(0, 8))

        info = [
            ("JUMLAH SOAL", "05"),
            ("DURASI MISI", "05:00"),
            ("NYAWA AWAL", "02"),
            ("JAWABAN BENAR", "+20 DETIK"),
            ("JAWABAN SALAH", "-1 NYAWA")
        ]
        for judul, nilai in info:
            row = self.frame(panel, self.c["panel"])
            row.pack(fill="x", pady=2)
            self.label(row, judul, 8, self.c["muted"], "bold").pack(side="left")
            self.label(row, nilai, 8, self.c["white"], "bold").pack(side="right")

    def create_player_status(self, parent):
        panel_outer, panel = self.rounded_panel(
            parent,
            self.c["panel"],
            radius=16,
            tinggi=174,
            lebar=290
        )
        panel_outer.pack(side="right", fill="y")
        panel.configure(padx=16, pady=11)
        self.label(panel, "PROFIL PILOT", 9, self.c["blue"], "bold").pack(
            anchor="w",
            pady=(0, 8)
        )

        entries = self.load_leaderboard()
        milik_pemain = [
            item for item in entries
            if item.get("username", "") == self.username and self.username
        ]
        total_skor = sum(self.total_skor_pemain(item) for item in milik_pemain)
        jumlah_misi = len(milik_pemain)
        peringkat = "-"

        if milik_pemain:
            skor_terbaik = max(self.total_skor_pemain(item) for item in milik_pemain)
            for nomor, item in enumerate(entries, start=1):
                if (
                    item.get("username", "") == self.username
                    and self.total_skor_pemain(item) == skor_terbaik
                ):
                    peringkat = f"#{nomor}"
                    break

        profil = [
            ("NAMA PENGGUNA", self.username or "PILOT TAMU"),
            ("PERINGKAT", peringkat),
            ("TOTAL SKOR", str(total_skor)),
            ("MISI SELESAI", str(jumlah_misi))
        ]
        for judul, nilai in profil:
            row = self.frame(panel, self.c["panel"])
            row.pack(fill="x", pady=3)
            self.label(row, judul, 7, self.c["muted"], "bold").pack(side="left")
            self.label(
                row,
                nilai,
                8,
                self.c["gold"] if judul == "PERINGKAT" else self.c["white"],
                "bold"
            ).pack(side="right")

    def show_start_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Mulai Misi")
        dialog.geometry("470x510")
        dialog.resizable(False, False)
        dialog.configure(bg=self.c["sidebar"])
        dialog.transient(self.root)
        dialog.grab_set()

        content = self.frame(dialog, self.c["sidebar"])
        content.pack(fill="both", expand=True, padx=28, pady=25)
        self.label(content, "INISIASI MISI", 9, self.c["gold"], "bold").pack(anchor="w")
        self.label(
            content,
            "Siapkan diri untuk peluncuran",
            21,
            self.c["white"],
            "bold"
        ).pack(anchor="w", pady=(5, 24))

        self.label(
            content,
            "IDENTITAS PILOT",
            8,
            self.c["muted"],
            "bold"
        ).pack(anchor="w", pady=(0, 7))
        username_entry = self.entry(content)
        username_entry.pack(fill="x", ipady=12)
        username_entry.focus_set()

        self.label(
            content,
            "PILIH TUJUAN MISI",
            8,
            self.c["muted"],
            "bold"
        ).pack(anchor="w", pady=(22, 10))

        level_var = tk.StringVar(value=self.selected_level)
        options = [
            ("noob", "PLANET NOVA — PEMULA", self.c["green"]),
            ("pro", "PLANET ORION — MENENGAH", self.c["blue"]),
            ("hacker", "PLANET ABYSS — LANJUTAN", self.c["purple"])
        ]
        for value, title, color in options:
            row = self.frame(content, self.c["panel"])
            row.pack(fill="x", pady=4)
            tk.Radiobutton(
                row,
                text=title,
                variable=level_var,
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
                    "Identitas Pilot",
                    "Masukkan nama pengguna terlebih dahulu.",
                    parent=dialog
                )
                return
            if len(username) > 20:
                messagebox.showwarning(
                    "Identitas Pilot",
                    "Nama pengguna maksimal 20 karakter.",
                    parent=dialog
                )
                return

            self.username = username
            self.level = level_var.get()
            self.selected_level = self.level
            dialog.destroy()
            self.start_game()

        self.button(
            content,
            "MULAI MISI  →",
            launch,
            self.c["purple"],
            self.c["white"]
        ).pack(fill="x", pady=(20, 0))

    def start_game(self):
        self.stop_timer()
        self.stop_transition()
        self.engine = QuizEngine()

        self.remaining_time = 300
        self.lives = 2
        self.score = 0
        self.speed_points = 0
        self.correct_answers = 0
        self.streak = 0
        self.question_number = 1
        self.submitting = False
        self.result_saved = False

        try:
            soal_pertama = self.engine.start_game(
                self.username,
                self.level
            )
        except (FileNotFoundError, ValueError) as error:
            messagebox.showerror("Gagal Memulai Misi", str(error))
            self.show_dashboard()
            return

        if not self.engine.soal_terpilih or not soal_pertama:
            messagebox.showerror(
                "Soal Tidak Tersedia",
                f"Belum ada soal untuk level {self.level.upper()}."
            )
            self.show_dashboard()
            return

        self.total_questions = len(self.engine.soal_terpilih)
        self.current_question = soal_pertama
        self.sync_engine_state()
        self.game_active = True
        self.question_start_time = time.monotonic()
        self.show_quiz_page()
        self.schedule_timer()

    def sync_engine_state(self):
        if self.engine is None:
            return
        self.remaining_time = max(0, self.engine.sisa_waktu)
        self.lives = max(0, self.engine.nyawa)
        self.score = self.engine.skor_dasar
        self.speed_points = self.engine.speed_points
        self.correct_answers = self.engine.benar_count
        self.streak = self.engine.streak

    def format_waktu(self, detik):
        detik = max(0, int(detik))
        menit = detik // 60
        sisa_detik = detik % 60
        return f"{menit:02d}:{sisa_detik:02d}"

    def show_quiz_page(self):
        self.clear_screen()
        self.option_buttons = []
        self.answer_editor = None
        self.output_widget = None
        self.feedback_label = None
        self.submit_button = None
        self.test_button = None
        self.hint_button = None

        outer = self.frame(self.root)
        outer.pack(fill="both", expand=True)

        header = self.frame(outer, self.c["sidebar"], height=72)
        header.pack(fill="x")
        header.pack_propagate(False)

        brand = self.frame(header, self.c["sidebar"])
        brand.pack(side="left", padx=24)
        self.label(brand, "PYCHALLENGE", 15, self.c["white"], "bold").pack(
            anchor="w",
            pady=(12, 0)
        )
        self.label(
            brand,
            "PERBATASAN KOSMIK / ARENA MISI",
            7,
            self.c["blue"],
            "bold"
        ).pack(anchor="w")

        nama_level = {
            "noob": "MISI PEMULA",
            "pro": "MISI MENENGAH",
            "hacker": "MISI LANJUTAN"
        }.get(self.level, self.level.upper())
        self.label(
            header,
            nama_level,
            9,
            self.c["gold"],
            "bold"
        ).pack(side="left", padx=28)

        self.timer_label = self.label(
            header,
            self.format_waktu(self.remaining_time),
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
            "SKOR  0",
            9,
            self.c["white"],
            "bold"
        )
        self.score_label.pack(side="right", padx=18)

        content = self.frame(outer)
        content.pack(fill="both", expand=True, padx=22, pady=16)

        status = self.frame(content)
        status.pack(fill="x", pady=(0, 10))
        self.label(
            status,
            "MISI SEDANG BERLANGSUNG",
            8,
            self.c["muted"],
            "bold"
        ).pack(side="left")
        self.quiz_status_label = self.label(
            status,
            f"SOAL {self.question_number:02d} / {self.total_questions:02d}",
            8,
            self.c["blue"],
            "bold"
        )
        self.quiz_status_label.pack(side="right")

        progress_bg = self.frame(content, self.c["panel2"], height=4)
        progress_bg.pack(fill="x", pady=(0, 14))
        progress_fill = self.frame(progress_bg, self.c["blue"], height=4)
        progress_fill.place(
            relwidth=min(self.question_number / max(1, self.total_questions), 1),
            relheight=1
        )
        self.progress_fill = progress_fill

        workspace = self.frame(content)
        workspace.pack(fill="both", expand=True)

        left_outer, left = self.rounded_panel(
            workspace,
            self.c["panel"],
            radius=18,
            tinggi=500
        )
        left_outer.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 11)
        )

        right_outer, right = self.rounded_panel(
            workspace,
            self.c["panel"],
            radius=18,
            tinggi=500,
            lebar=420
        )
        right_outer.pack(side="right", fill="both")

        self.build_question_panel(left)
        self.build_answer_panel(right)

        footer = self.frame(outer, self.c["sidebar"], height=64)
        footer.pack(side="bottom", fill="x")
        footer.pack_propagate(False)

        self.label(
            footer,
            "CTRL + ENTER  /  KIRIM JAWABAN",
            8,
            self.c["muted"],
            "bold"
        ).pack(side="left", padx=23, pady=21)

        self.button(
            footer,
            "KELUAR MISI",
            self.confirm_exit,
            self.c["panel2"],
            self.c["white"],
            pady=8
        ).pack(side="left", padx=10, pady=9)

        if self.level != "noob":
            self.submit_button = self.button(
                footer,
                "KIRIM JAWABAN  →",
                self.submit_answer,
                self.c["purple"],
                self.c["white"],
                pady=8
            )
            self.submit_button.pack(side="right", padx=(8, 20), pady=9)

            self.hint_button = self.button(
                footer,
                "PETUNJUK",
                self.use_hint,
                self.c["panel2"],
                self.c["gold"],
                pady=8
            )
            self.hint_button.pack(side="right", padx=4, pady=9)

            self.test_button = self.button(
                footer,
                "UJI KODE",
                self.test_run_code,
                self.c["panel2"],
                self.c["blue"],
                pady=8
            )
            self.test_button.pack(side="right", padx=4, pady=9)
        else:
            self.label(
                footer,
                "PILIH SALAH SATU JAWABAN — JAWABAN AKAN TERKIRIM OTOMATIS",
                8,
                self.c["blue"],
                "bold"
            ).pack(side="right", padx=22, pady=21)

        self.update_status()

    def build_question_panel(self, parent):
        self.label(
            parent,
            "PESAN MASUK / DESKRIPSI SOAL",
            8,
            self.c["blue"],
            "bold"
        ).pack(anchor="w", padx=22, pady=(22, 12))

        self.label(
            parent,
            self.current_question.get("question", "Selesaikan tantangan Python berikut."),
            16,
            self.c["white"],
            "bold",
            wraplength=570,
            justify="left"
        ).pack(anchor="w", padx=22, pady=(0, 14))

        if self.level == "hacker":
            function_name = self.current_question.get("function_name", "")
            cases = self.current_question.get("test_cases", [])
            meta = self.frame(parent, self.c["panel"])
            meta.pack(anchor="w", padx=22, pady=(4, 10))
            self.label(
                meta,
                f"NAMA FUNGSI: {function_name}",
                9,
                self.c["gold"],
                "bold"
            ).pack(side="left", padx=(0, 16))
            self.label(
                meta,
                f"JUMLAH PENGUJIAN: {len(cases)}",
                9,
                self.c["muted"],
                "bold"
            ).pack(side="left")

        if self.level == "noob":
            instruksi = "Pilih jawaban yang menurutmu paling tepat pada panel sebelah kanan."
        elif self.level == "pro":
            instruksi = "Perbaiki kode awal sampai hasil keluaran sesuai dengan target soal."
        else:
            instruksi = "Lengkapi fungsi dan pastikan setiap pengujian menghasilkan nilai yang benar."

        info = self.frame(parent, self.c["panel2"], padx=15, pady=13)
        info.pack(fill="x", padx=22, pady=(12, 0))
        self.label(
            info,
            "ARAHAN MISI",
            8,
            self.c["gold"],
            "bold"
        ).pack(anchor="w", pady=(0, 5))
        self.label(
            info,
            instruksi,
            9,
            self.c["muted"],
            wraplength=530,
            justify="left"
        ).pack(anchor="w")

        bottom = self.frame(parent, self.c["panel"])
        bottom.pack(side="bottom", fill="x", padx=22, pady=18)
        self.label(
            bottom,
            f"TUJUAN: {self.level.upper()}",
            8,
            self.c["muted"],
            "bold"
        ).pack(side="left")
        self.label(
            bottom,
            f"PILOT: {self.username}",
            8,
            self.c["muted"],
            "bold"
        ).pack(side="right")

    def build_answer_panel(self, parent):
        top = self.frame(parent, self.c["panel"])
        top.pack(fill="x", padx=17, pady=(17, 10))
        self.label(
            top,
            "RUANG JAWABAN",
            10,
            self.c["white"],
            "bold"
        ).pack(anchor="w")

        subjudul = {
            "noob": "Pilih satu jawaban",
            "pro": "Tulis dan uji kode Python-mu",
            "hacker": "Lengkapi fungsi Python-mu"
        }.get(self.level, "Jawaban pemain")
        self.label(top, subjudul, 8, self.c["muted"]).pack(anchor="w", pady=(3, 0))

        area_jawaban = self.frame(parent, self.c["panel"])
        area_jawaban.pack(
            fill="both",
            expand=True,
            padx=17,
            pady=(0, 10)
        )

        if self.level == "noob":
            self.build_multiple_choice(area_jawaban)
            self.feedback_label = self.label(
                parent,
                "Pilih salah satu jawaban untuk mengirim secara otomatis.",
                9,
                self.c["muted"],
                wraplength=365,
                justify="left"
            )
            self.feedback_label.pack(
                fill="x",
                padx=20,
                pady=(0, 18),
                anchor="w"
            )
        else:
            self.build_code_editor(area_jawaban)
            console_header = self.frame(parent, self.c["panel"])
            console_header.pack(fill="x", padx=17, pady=(0, 6))
            self.label(
                console_header,
                "KONSOL HASIL",
                8,
                self.c["blue"],
                "bold"
            ).pack(side="left")
            self.label(
                console_header,
                "KELUARAN SISTEM",
                7,
                self.c["muted"]
            ).pack(side="right")

            console_frame = self.frame(parent, self.c["panel3"])
            console_frame.pack(fill="x", padx=17, pady=(0, 16))
            console_scroll = tk.Scrollbar(console_frame, orient="vertical")
            console_scroll.pack(side="right", fill="y")
            self.output_widget = tk.Text(
                console_frame,
                height=6,
                bg=self.c["panel3"],
                fg=self.c["muted"],
                font=("Consolas", 9),
                relief="flat",
                bd=0,
                padx=11,
                pady=9,
                wrap="word",
                state="disabled",
                yscrollcommand=console_scroll.set
            )
            self.output_widget.pack(side="left", fill="both", expand=True)
            console_scroll.configure(command=self.output_widget.yview)

    def build_multiple_choice(self, parent):
        options = self.current_question.get("options", [])
        if not isinstance(options, list) or not options:
            self.label(
                parent,
                "Pilihan jawaban tidak ditemukan pada data soal.",
                9,
                self.c["red"]
            ).pack(anchor="w", padx=12, pady=15)
            return

        for indeks, option_text in enumerate(options):
            warna = self.c["blue"] if indeks == 0 else self.c["panel2"]
            tombol = tk.Button(
                parent,
                text=str(option_text),
                command=lambda jawaban=str(option_text): self.pilih_jawaban_noob(jawaban),
                bg=self.c["panel2"],
                fg=self.c["white"],
                activebackground=self.c["blue"],
                activeforeground=self.c["background"],
                font=("Segoe UI", 10, "bold"),
                anchor="w",
                justify="left",
                wraplength=340,
                padx=16,
                pady=15,
                relief="flat",
                bd=0,
                cursor="hand2"
            )
            tombol.pack(fill="x", padx=8, pady=5)
            tombol.bind(
                "<Enter>",
                lambda event, w=tombol: w.configure(bg="#2B3C60")
            )
            tombol.bind(
                "<Leave>",
                lambda event, w=tombol: w.configure(bg=self.c["panel2"])
            )
            self.option_buttons.append(tombol)

    def pilih_jawaban_noob(self, jawaban):
        if not self.game_active or self.submitting:
            return
        self.selected_answer.set(jawaban)
        self.submit_answer()

    def build_code_editor(self, parent):
        starter_code = self.current_question.get("starter_code", "")
        self.label(
            parent,
            "EDITOR PYTHON 3",
            8,
            self.c["blue"],
            "bold"
        ).pack(anchor="w", padx=10, pady=(10, 8))

        editor_frame = self.frame(parent, self.c["panel3"])
        editor_frame.pack(
            fill="both",
            expand=True,
            padx=9,
            pady=(0, 9)
        )

        vertical = tk.Scrollbar(editor_frame, orient="vertical")
        horizontal = tk.Scrollbar(editor_frame, orient="horizontal")
        vertical.pack(side="right", fill="y")
        horizontal.pack(side="bottom", fill="x")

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
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )
        self.answer_editor.pack(side="left", fill="both", expand=True)
        vertical.configure(command=self.answer_editor.yview)
        horizontal.configure(command=self.answer_editor.xview)
        self.answer_editor.insert("1.0", starter_code)
        self.answer_editor.focus_set()

    def update_status(self):
        if hasattr(self, "timer_label") and self.timer_label.winfo_exists():
            self.timer_label.configure(
                text=self.format_waktu(self.remaining_time),
                fg=self.c["red"] if self.remaining_time <= 30 else self.c["green"]
            )
        if hasattr(self, "lives_label") and self.lives_label.winfo_exists():
            self.lives_label.configure(text="♥  " * max(0, int(self.lives)))
        if hasattr(self, "score_label") and self.score_label.winfo_exists():
            self.score_label.configure(text=f"SKOR  {self.score + self.speed_points}")
        if self.quiz_status_label is not None and self.quiz_status_label.winfo_exists():
            self.quiz_status_label.configure(
                text=f"SOAL {self.question_number:02d} / {self.total_questions:02d}"
            )
        if hasattr(self, "progress_fill") and self.progress_fill.winfo_exists():
            self.progress_fill.place(
                relwidth=min(self.question_number / max(1, self.total_questions), 1),
                relheight=1
            )

    def schedule_timer(self):
        if self.game_active and self.timer_job is None:
            self.timer_job = self.root.after(1000, self.timer_tick)

    def timer_tick(self):
        self.timer_job = None
        if not self.game_active:
            return

        if self.engine is not None:
            self.engine.sisa_waktu = max(0, self.engine.sisa_waktu - 1)
            self.sync_engine_state()

        self.update_status()
        if self.remaining_time <= 0:
            self.finish_game()
            return
        self.schedule_timer()

    def ambil_jawaban(self):
        if self.level == "noob":
            return self.selected_answer.get().strip()
        if self.answer_editor is not None:
            return self.answer_editor.get("1.0", "end-1c").strip()
        return ""

    def nonaktifkan_pilihan(self):
        for tombol in self.option_buttons:
            tombol.configure(state="disabled")

    def submit_answer(self):
        if not self.game_active or self.submitting:
            return

        jawaban = self.ambil_jawaban()
        if not jawaban:
            messagebox.showwarning(
                "Jawaban Kosong",
                "Pilih atau tulis jawaban terlebih dahulu."
            )
            return

        self.submitting = True
        self.nonaktifkan_pilihan()

        if self.submit_button is not None:
            self.submit_button.configure(
                state="disabled",
                text="MEMERIKSA..."
            )
        if self.test_button is not None:
            self.test_button.configure(state="disabled")
        if self.hint_button is not None:
            self.hint_button.configure(state="disabled")

        waktu_pengerjaan = max(
            0.0,
            time.monotonic() - self.question_start_time
        )
        hasil = self.engine.submit_answer(jawaban, waktu_pengerjaan)
        self.process_answer_result(hasil)

    def process_answer_result(self, hasil):
        if not isinstance(hasil, dict):
            hasil = {}

        self.sync_engine_state()
        benar = bool(hasil.get("is_correct", False))
        pesan = str(hasil.get("message", "Jawaban telah diperiksa."))
        keluaran = str(hasil.get("output", ""))
        bonus = hasil.get("bonus_speed", 0)
        combo = hasil.get("combo_bonus", 0)

        detail = pesan
        if benar and bonus:
            detail += f"\nBonus kecepatan: +{bonus} poin"
        if benar and combo:
            detail += f"\nBonus kombo: +{combo} poin"
        if benar and hasil.get("streak", 0) > 1:
            detail += f"\nRentetan benar: {hasil['streak']} kali"
        if keluaran and self.level != "noob":
            detail += "\n\nKeluaran:\n" + keluaran

        warna = self.c["green"] if benar else self.c["red"]

        if self.level == "noob":
            if self.feedback_label is not None and self.feedback_label.winfo_exists():
                self.feedback_label.configure(
                    text=detail,
                    fg=warna
                )
        else:
            self.tampilkan_konsol(detail, warna)

        self.update_status()

        game_over = bool(hasil.get("game_over", False))
        soal_berikutnya = hasil.get("next_question")
        if game_over or not soal_berikutnya:
            self.transition_job = self.root.after(1800, self.finish_game)
            return

        jeda = 1000 if self.level == "noob" else 1800
        self.transition_job = self.root.after(
            jeda,
            lambda soal=soal_berikutnya: self.advance_question(soal)
        )

    def advance_question(self, soal):
        self.transition_job = None
        if not self.game_active:
            return
        self.current_question = soal
        self.question_number = self.engine.index_soal + 1
        self.selected_answer.set("")
        self.submitting = False
        self.question_start_time = time.monotonic()
        self.sync_engine_state()
        self.show_quiz_page()

    def tampilkan_konsol(self, teks, warna=None):
        if self.output_widget is None or not self.output_widget.winfo_exists():
            return
        self.output_widget.configure(state="normal")
        self.output_widget.delete("1.0", "end")
        self.output_widget.insert("1.0", str(teks))
        self.output_widget.configure(
            state="disabled",
            fg=warna or self.c["muted"]
        )

    def test_run_code(self):
        if not self.game_active or self.level == "noob" or self.submitting:
            return
        kode = self.ambil_jawaban()
        hasil = self.engine.test_run_code(kode)
        berhasil = bool(hasil.get("success", False))
        keluaran = str(hasil.get("output", "Tidak ada keluaran."))
        judul = "UJI KODE BERHASIL" if berhasil else "UJI KODE GAGAL"
        warna = self.c["green"] if berhasil else self.c["red"]
        self.tampilkan_konsol(f"{judul}\n\n{keluaran}", warna)

    def use_hint(self):
        if not self.game_active or self.level == "noob" or self.submitting:
            return
        hasil = self.engine.use_hint()
        self.sync_engine_state()
        berhasil = bool(hasil.get("success", False))
        petunjuk = str(hasil.get("hint", "Petunjuk tidak tersedia."))
        warna = self.c["gold"] if berhasil else self.c["red"]
        judul = "PETUNJUK MISI" if berhasil else "PETUNJUK TIDAK TERSEDIA"
        self.tampilkan_konsol(f"{judul}\n\n{petunjuk}", warna)
        self.update_status()

    def confirm_exit(self):
        yakin = messagebox.askyesno(
            "Keluar dari Misi",
            "Apakah kamu yakin ingin meninggalkan misi ini?\nHasil permainan belum akan disimpan."
        )
        if yakin:
            self.game_active = False
            self.stop_timer()
            self.stop_transition()
            self.show_dashboard()

    def finish_game(self):
        self.transition_job = None
        if self.result_saved:
            return

        self.game_active = False
        self.submitting = False
        self.stop_timer()
        self.sync_engine_state()

        hasil_akhir = self.engine.get_final_result()
        self.result_saved = True

        total_skor = hasil_akhir.get("skor_dasar", 0) + hasil_akhir.get("speed_points", 0)
        nilai = hasil_akhir.get("grade", "D")
        self.show_result_page(total_skor, nilai, hasil_akhir)

    def show_result_page(self, total_skor, nilai, hasil):
        self.clear_screen()
        main = self.frame(self.root)
        main.pack(fill="both", expand=True)
        self.buat_sidebar(main, "beranda")

        content = self.frame(main)
        content.pack(
            side="left",
            fill="both",
            expand=True,
            padx=40,
            pady=28
        )

        self.label(
            content,
            "LAPORAN MISI / DEBRIEFING",
            9,
            self.c["muted"],
            "bold"
        ).pack(anchor="w")
        self.label(
            content,
            "Misi Telah Diselesaikan",
            26,
            self.c["white"],
            "bold"
        ).pack(anchor="w", pady=(5, 19))

        panel_outer, panel = self.rounded_panel(
            content,
            self.c["panel"],
            radius=20,
            tinggi=270
        )
        panel_outer.pack(fill="x")
        self.label(
            panel,
            "TOTAL SKOR AKHIR",
            9,
            self.c["gold"],
            "bold"
        ).pack(pady=(25, 4))
        self.label(
            panel,
            str(total_skor),
            56,
            self.c["white"],
            "bold"
        ).pack()
        self.label(
            panel,
            "POIN",
            8,
            self.c["muted"],
            "bold"
        ).pack(pady=(0, 20))

        stats = self.frame(panel, self.c["panel"])
        stats.pack(fill="x", padx=22, pady=(0, 22))
        data_statistik = [
            ("PILOT", hasil.get("username", self.username)),
            ("LEVEL", hasil.get("level", self.level).upper()),
            ("NILAI", nilai),
            ("AKURASI", f"{hasil.get('akurasi', 0)}%"),
            ("KOMBO TERBAIK", str(hasil.get("max_streak", 0)))
        ]

        for judul, nilai_stat in data_statistik:
            blok = self.frame(stats, self.c["panel2"])
            blok.pack(side="left", fill="both", expand=True, padx=4)
            self.label(blok, judul, 7, self.c["muted"], "bold").pack(pady=(12, 5))
            self.label(blok, str(nilai_stat), 11, self.c["white"], "bold").pack(pady=(0, 12))

        rincian_outer, rincian = self.rounded_panel(
            content,
            self.c["panel"],
            radius=15,
            tinggi=88
        )
        rincian_outer.pack(fill="x", pady=(14, 0))
        rincian.configure(padx=17, pady=12)
        self.label(
            rincian,
            f"Skor dasar: {hasil.get('skor_dasar', 0)}    |    Poin kecepatan: {hasil.get('speed_points', 0)}    |    Rata-rata waktu: {hasil.get('rata_rata_waktu', 0)} detik",
            9,
            self.c["muted"]
        ).pack(anchor="w")

        salah = hasil.get("soal_salah", [])
        teks_salah = ", ".join(str(item) for item in salah) if salah else "Tidak ada"
        self.label(
            rincian,
            f"Soal yang salah: {teks_salah}",
            9,
            self.c["muted"]
        ).pack(anchor="w", pady=(7, 0))

        actions = self.frame(content)
        actions.pack(fill="x", pady=20)
        self.button(
            actions,
            "KEMBALI KE BERANDA",
            self.show_dashboard
        ).pack(side="left")
        self.button(
            actions,
            "LIHAT PAPAN PERINGKAT",
            self.show_leaderboard,
            self.c["panel2"],
            self.c["white"]
        ).pack(side="left", padx=10)

    def show_leaderboard(self):
        self.game_active = False
        self.stop_timer()
        self.stop_transition()
        self.clear_screen()

        main = self.frame(self.root)
        main.pack(fill="both", expand=True)
        self.buat_sidebar(main, "peringkat")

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
            "PERINGKAT GALAKSI / DATABASE PILOT",
            8,
            self.c["muted"],
            "bold"
        ).pack(anchor="w")
        self.label(
            content,
            "Papan Peringkat",
            25,
            self.c["white"],
            "bold"
        ).pack(anchor="w", pady=(4, 18))

        table_outer, table_frame = self.rounded_panel(
            content,
            self.c["panel"],
            radius=18,
            tinggi=520
        )
        table_outer.pack(fill="both", expand=True)
        table_canvas = tk.Canvas(
            table_frame,
            bg=self.c["panel"],
            highlightthickness=0
        )
        scrollbar = tk.Scrollbar(
            table_frame,
            orient="vertical",
            command=table_canvas.yview
        )
        scrollbar.pack(side="right", fill="y")
        table_canvas.pack(side="left", fill="both", expand=True)
        table_canvas.configure(yscrollcommand=scrollbar.set)

        table = self.frame(table_canvas, self.c["panel"])
        window_id = table_canvas.create_window(
            (0, 0),
            window=table,
            anchor="nw"
        )
        table.bind(
            "<Configure>",
            lambda event: table_canvas.configure(scrollregion=table_canvas.bbox("all"))
        )
        table_canvas.bind(
            "<Configure>",
            lambda event: table_canvas.itemconfigure(window_id, width=event.width)
        )

        judul_kolom = [
            ("PERINGKAT", 0.10),
            ("NAMA PILOT", 0.27),
            ("PLANET", 0.16),
            ("SKOR DASAR", 0.15),
            ("POIN KECEPATAN", 0.17),
            ("NILAI", 0.10)
        ]
        for kolom, (judul, bobot) in enumerate(judul_kolom):
            table.grid_columnconfigure(kolom, weight=1)
            tk.Label(
                table,
                text=judul,
                bg=self.c["panel2"],
                fg=self.c["blue"],
                font=("Segoe UI", 8, "bold"),
                padx=8,
                pady=12
            ).grid(row=0, column=kolom, sticky="nsew", padx=2, pady=2)

        entries = self.load_leaderboard()
        for nomor, item in enumerate(entries, start=1):
            warna_baris = self.c["panel"] if nomor % 2 else self.c["panel2"]
            values = [
                f"#{nomor}",
                item.get("username", "Tanpa Nama"),
                str(item.get("level", "-")).upper(),
                str(item.get("skor_dasar", 0)),
                str(item.get("speed_points", 0)),
                str(item.get("grade", "-"))
            ]
            for kolom, nilai in enumerate(values):
                tk.Label(
                    table,
                    text=nilai,
                    bg=warna_baris,
                    fg=self.c["gold"] if kolom == 0 else self.c["white"],
                    font=("Segoe UI", 9, "bold" if kolom == 0 else "normal"),
                    padx=8,
                    pady=12,
                    anchor="center"
                ).grid(row=nomor, column=kolom, sticky="nsew", padx=2, pady=2)

        if not entries:
            self.label(
                content,
                "Belum ada catatan misi.",
                10,
                self.c["muted"]
            ).pack(anchor="w", pady=12)

        self.button(
            content,
            "KEMBALI KE BERANDA",
            self.show_dashboard,
            self.c["panel2"],
            self.c["white"]
        ).pack(anchor="w", pady=17)

    def show_achievement(self):
        self.game_active = False
        self.stop_timer()
        self.stop_transition()
        self.clear_screen()

        main = self.frame(self.root)
        main.pack(fill="both", expand=True)
        self.buat_sidebar(main, "pencapaian")

        content = self.frame(main)
        content.pack(
            side="left",
            fill="both",
            expand=True,
            padx=35,
            pady=28
        )
        self.label(
            content,
            "CATATAN PILOT / PENCAPAIAN MISI",
            8,
            self.c["muted"],
            "bold"
        ).pack(anchor="w")
        self.label(
            content,
            "Pencapaian",
            25,
            self.c["white"],
            "bold"
        ).pack(anchor="w", pady=(5, 18))

        entries = [
            item for item in self.load_leaderboard()
            if item.get("username", "") == self.username and self.username
        ]
        total_misi = len(entries)
        total_skor = sum(self.total_skor_pemain(item) for item in entries)

        pencapaian = [
            ("KONTAK PERTAMA", "Selesaikan misi pertamamu.", total_misi >= 1),
            ("PENJELAJAH GALAKSI", "Selesaikan lima misi.", total_misi >= 5),
            ("PENGUMPUL BINTANG", "Kumpulkan 100 poin total.", total_skor >= 100),
            ("LEGENDA KOSMIK", "Kumpulkan 500 poin total.", total_skor >= 500)
        ]

        for judul, deskripsi, terbuka in pencapaian:
            card_outer, card = self.rounded_panel(
                content,
                self.c["panel"],
                radius=15,
                tinggi=86
            )
            card_outer.pack(fill="x", pady=6)
            card.configure(padx=20, pady=12)
            warna = self.c["gold"] if terbuka else self.c["muted"]
            self.label(card, "◆" if terbuka else "◇", 20, warna, "bold").pack(
                side="left",
                padx=(0, 18)
            )
            detail = self.frame(card, self.c["panel"])
            detail.pack(side="left")
            self.label(detail, judul, 10, warna, "bold").pack(anchor="w")
            self.label(detail, deskripsi, 9, self.c["muted"]).pack(
                anchor="w",
                pady=(4, 0)
            )
            self.label(
                card,
                "TERBUKA" if terbuka else "TERKUNCI",
                8,
                warna,
                "bold"
            ).pack(side="right")

        self.button(
            content,
            "KEMBALI KE BERANDA",
            self.show_dashboard,
            self.c["panel2"],
            self.c["white"]
        ).pack(anchor="w", pady=20)

    def show_about(self):
        self.game_active = False
        self.stop_timer()
        self.stop_transition()
        self.clear_screen()

        main = self.frame(self.root)
        main.pack(fill="both", expand=True)
        self.buat_sidebar(main, "tentang")

        content = self.frame(main)
        content.pack(
            side="left",
            fill="both",
            expand=True,
            padx=38,
            pady=30
        )
        self.label(
            content,
            "INFORMASI PROYEK / ARSIP GALAKSI",
            8,
            self.c["muted"],
            "bold"
        ).pack(anchor="w")
        self.label(
            content,
            "Tentang PyChallenge",
            26,
            self.c["white"],
            "bold"
        ).pack(anchor="w", pady=(5, 20))

        panel_outer, panel = self.rounded_panel(
            content,
            self.c["panel"],
            radius=18,
            tinggi=350
        )
        panel_outer.pack(fill="x")
        self.label(
            panel,
            "PERBATASAN KOSMIK",
            20,
            self.c["blue"],
            "bold"
        ).pack(anchor="w", padx=24, pady=(24, 12))

        deskripsi = (
            "PyChallenge adalah permainan tantangan pemrograman Python "
            "yang mengajak pemain menjelajahi dunia pemrograman. Pemain "
            "mengunjungi berbagai planet, menyelesaikan misi kode, dan "
            "mengembangkan kemampuan Python."
        )
        self.label(
            panel,
            deskripsi,
            10,
            self.c["white"],
            wraplength=760,
            justify="left"
        ).pack(anchor="w", padx=24, pady=(0, 23))
        self.label(
            panel,
            "FITUR PERMAINAN",
            9,
            self.c["gold"],
            "bold"
        ).pack(anchor="w", padx=24, pady=(0, 9))

        fitur = [
            "Tiga tingkat kesulitan: Noob, Pro, dan Hacker.",
            "Lima soal acak dalam setiap sesi permainan.",
            "Sistem hitung mundur dan nyawa.",
            "Skor dasar, poin kecepatan, dan bonus kombo.",
            "Papan peringkat dan pencapaian pemain."
        ]
        for item in fitur:
            self.label(
                panel,
                f"—  {item}",
                9,
                self.c["muted"]
            ).pack(anchor="w", padx=24, pady=5)

        self.button(
            content,
            "KEMBALI KE BERANDA",
            self.show_dashboard,
            self.c["panel2"],
            self.c["white"]
        ).pack(anchor="w", pady=20)


if __name__ == "__main__":
    app = ProgrammingChallengeApp()
    app.run()
