import tkinter as tk
from tkinter import messagebox
import tkinter.font as tkfont
import time

from quiz_engine import QuizEngine


THEMES = {
    "dark": {
        "name": "dark",
        "background": "#070B16",
        "sidebar": "#0D1326",
        "panel": "#131C33",
        "panel2": "#1B2642",
        "panel3": "#0A1020",
        "hover": "#243356",
        "purple": "#7C5CFF",
        "purple_hover": "#9075FF",
        "blue": "#38BDF8",
        "blue_hover": "#67CEFA",
        "white": "#F1F5FF",
        "muted": "#8E9DBB",
        "gold": "#F4C15D",
        "green": "#3DD598",
        "red": "#F0657D",
        "border": "#243252",
        "hero_bg": "#0E162B",
        "hero_ring1": "#192B54",
        "hero_ring2": "#253B70",
        "hero_ring3": "#374F8F",
        "hero_highlight": "#5269A8",
        "btn_text_dark": "#070B16"
    },
    "light": {
        "name": "light",
        "background": "#EEF2FA",
        "sidebar": "#E3EAF7",
        "panel": "#FFFFFF",
        "panel2": "#EDF2FC",
        "panel3": "#F6F8FD",
        "hover": "#DCE5F7",
        "purple": "#6D4AFF",
        "purple_hover": "#5A38EB",
        "blue": "#0284C7",
        "blue_hover": "#0369A1",
        "white": "#141D35",
        "muted": "#5C6B89",
        "gold": "#C98A1C",
        "green": "#159A68",
        "red": "#DC3D59",
        "border": "#CFD9EC",
        "hero_bg": "#15203B",
        "hero_ring1": "#1F3463",
        "hero_ring2": "#2E4782",
        "hero_ring3": "#4360A3",
        "hero_highlight": "#6480BF",
        "btn_text_dark": "#FFFFFF"
    }
}


def draw_smooth_rounded_rect(canvas, x1, y1, x2, y2, radius, fill, outline="", width=1, tag="shape"):
    canvas.delete(tag)
    w = max(2, x2 - x1)
    h = max(2, y2 - y1)
    r = max(1, min(radius, w / 2, h / 2))

    points = [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1
    ]
    canvas.create_polygon(
        points,
        smooth=True,
        splinesteps=16,
        fill=fill,
        outline=outline if outline else "",
        width=width if outline else 0,
        tags=tag
    )
    canvas.tag_lower(tag)


class RoundedButton(tk.Canvas):
    def __init__(
        self,
        parent,
        text,
        command=None,
        bg_color="#7C5CFF",
        hover_color="#9075FF",
        fg_color="#FFFFFF",
        border_color="",
        radius=12,
        padx=18,
        pady=9,
        font=("Segoe UI", 9, "bold"),
        width=None,
        height=None,
        anchor="center"
    ):
        self.parent_bg = parent.cget("bg")
        super().__init__(
            parent,
            bg=self.parent_bg,
            highlightthickness=0,
            bd=0,
            cursor="hand2"
        )
        self._text = text
        self._command = command
        self._bg_color = bg_color
        self._hover_color = hover_color
        self._fg_color = fg_color
        self._border_color = border_color
        self._radius = radius
        self._font = font
        self._anchor = anchor
        self._state = "normal"
        self._hovered = False
        self._padx = padx
        self._pady = pady

        font_obj = tkfont.Font(font=font)
        req_w = font_obj.measure(text) + (padx * 2)
        req_h = font_obj.metrics("linespace") + (pady * 2)

        self.configure(
            width=width if width is not None else req_w,
            height=height if height is not None else req_h
        )

        self.bind("<Configure>", self._redraw)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonRelease-1>", self._on_click)

    def _redraw(self, event=None):
        w = self.winfo_width()
        h = self.winfo_height()
        if w <= 2 or h <= 2:
            w = int(self.cget("width"))
            h = int(self.cget("height"))

        self.delete("all")
        if self._state == "disabled":
            fill = self._bg_color
            fg = "#7A869F"
        else:
            fill = self._hover_color if self._hovered else self._bg_color
            fg = self._fg_color

        draw_smooth_rounded_rect(
            self, 1, 1, w - 1, h - 1,
            radius=self._radius,
            fill=fill,
            outline=self._border_color,
            width=1,
            tag="btn_bg"
        )

        if self._anchor == "w":
            tx = self._padx
            t_anchor = "w"
        else:
            tx = w / 2
            t_anchor = "center"

        self.create_text(
            tx, h / 2,
            text=self._text,
            fill=fg,
            font=self._font,
            anchor=t_anchor,
            tags="btn_text"
        )

    def _on_enter(self, event=None):
        if self._state == "normal":
            self._hovered = True
            self._redraw()

    def _on_leave(self, event=None):
        if self._hovered:
            self._hovered = False
            self._redraw()

    def _on_click(self, event=None):
        if self._state == "normal" and callable(self._command):
            self._command()

    def set_text(self, text):
        self._text = text
        self._redraw()

    def set_state(self, state):
        self._state = state
        self.configure(cursor="hand2" if state == "normal" else "arrow")
        if state != "normal":
            self._hovered = False
        self._redraw()

    def set_colors(self, bg_color=None, hover_color=None, fg_color=None, border_color=None):
        if bg_color is not None:
            self._bg_color = bg_color
        if hover_color is not None:
            self._hover_color = hover_color
        if fg_color is not None:
            self._fg_color = fg_color
        if border_color is not None:
            self._border_color = border_color
        self._redraw()


class ProgrammingChallengeApp:
    MAX_HINTS = 3

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("PyChallenge | Perbatasan Kosmik")
        self.root.geometry("1440x900")
        self.root.minsize(1140, 740)
        self.root.bind("<F11>", self.toggle_fullscreen)
        self.root.bind("<Escape>", self.exit_fullscreen)
        self.root.bind("<Control-Return>", self.submit_shortcut)
        self.root.bind("<Control-KP_Enter>", self.submit_shortcut)
        self.root.bind("<F5>", self.test_run_shortcut)
        for nomor in range(1, 5):
            self.root.bind(
                f"<KeyPress-{nomor}>",
                lambda _e, idx=nomor - 1: self.pilih_angka_noob(idx)
            )
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.theme_mode = "dark"
        self.colors = dict(THEMES[self.theme_mode])
        self.root.configure(bg=self.c["background"])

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
        self.hints_used = 0

        self.question_start_time = 0.0
        self.timer_job = None
        self.transition_job = None
        self.game_active = False
        self.submitting = False
        self.result_saved = False
        self.fullscreen = False
        self.current_page = "dashboard"
        self.leaderboard_filter = "all"
        self.last_result = None

        self.selected_answer = tk.StringVar(value="")
        self.option_buttons = []
        self.answer_editor = None
        self.cursor_label = None
        self.output_widget = None
        self.submit_button = None
        self.test_button = None
        self.hint_button = None
        self.reset_button = None
        self.action_bar = None
        self.hint_banner_container = None
        self.active_hint_data = None
        self.hero_canvas = None
        self.hero_start_button = None
        self.quiz_status_label = None
        self.active_popup = None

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

    def toggle_theme(self):
        self.theme_mode = "light" if self.theme_mode == "dark" else "dark"
        self.colors = dict(THEMES[self.theme_mode])
        self.root.configure(bg=self.c["background"])

        if self.current_page == "dashboard":
            self.show_dashboard()
        elif self.current_page == "quiz":
            saved_code = self.ambil_jawaban() if self.level != "noob" else None
            self.show_quiz_page(preserve_code=saved_code)
        elif self.current_page == "result" and self.last_result is not None:
            self.show_result_page(*self.last_result)
        elif self.current_page == "leaderboard":
            self.show_leaderboard()
        elif self.current_page == "achievement":
            self.show_achievement()
        elif self.current_page == "about":
            self.show_about()

    def toggle_fullscreen(self, event=None):
        self.fullscreen = not self.fullscreen
        self.root.attributes("-fullscreen", self.fullscreen)

    def exit_fullscreen(self, event=None):
        if self.active_popup is not None and self.active_popup.winfo_exists():
            self.active_popup.destroy()
            self.active_popup = None
            return
        self.fullscreen = False
        self.root.attributes("-fullscreen", False)

    def submit_shortcut(self, event=None):
        if self.active_popup is not None and self.active_popup.winfo_exists():
            return "break"
        if self.game_active and not self.submitting:
            self.submit_answer()
        return "break"

    def test_run_shortcut(self, event=None):
        if self.active_popup is not None and self.active_popup.winfo_exists():
            return "break"
        if self.game_active and not self.submitting and self.level != "noob":
            self.test_run_code()
        return "break"

    def pilih_angka_noob(self, indeks):
        if self.active_popup is not None and self.active_popup.winfo_exists():
            return None
        if self.current_page != "quiz" or self.level != "noob":
            return None
        if not self.game_active or self.submitting:
            return None
        if 0 <= indeks < len(self.option_buttons):
            _tombol, opt_str = self.option_buttons[indeks]
            self.pilih_jawaban_noob(opt_str)
            return "break"
        return None

    def stop_timer(self):
        if self.timer_job is not None:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None

    def stop_transition(self):
        if self.transition_job is not None:
            self.root.after_cancel(self.transition_job)
            self.transition_job = None

    def clear_screen(self):
        if self.active_popup is not None and self.active_popup.winfo_exists():
            self.active_popup.destroy()
            self.active_popup = None
        for widget in self.root.winfo_children():
            widget.destroy()

    def frame(self, parent, color=None, **kwargs):
        return tk.Frame(
            parent,
            bg=color or self.c["background"],
            **kwargs
        )

    def rounded_panel(
        self,
        parent,
        warna=None,
        radius=20,
        tinggi=None,
        lebar=None,
        border=None
    ):
        warna = warna or self.c["panel"]
        border = border if border is not None else self.c["border"]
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
            (10, 10),
            window=isi,
            anchor="nw"
        )

        ukuran_terakhir = [0, 0]

        def sesuaikan(event):
            if event.width == ukuran_terakhir[0] and event.height == ukuran_terakhir[1]:
                return
            ukuran_terakhir[0] = event.width
            ukuran_terakhir[1] = event.height

            inset = max(8, int(radius * 0.45))
            lebar_isi = max(1, event.width - (inset * 2))
            tinggi_isi = max(1, event.height - (inset * 2))

            draw_smooth_rounded_rect(
                kanvas,
                1, 1,
                event.width - 1,
                event.height - 1,
                radius=radius,
                fill=warna,
                outline=border,
                width=1,
                tag="panel_bg"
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
        hover_color=None,
        border_color="",
        radius=12,
        padx=18,
        pady=9,
        font=("Segoe UI", 9, "bold"),
        width=None,
        height=None,
        anchor="center"
    ):
        bg = color or self.c["purple"]
        if hover_color is None:
            if bg == self.c["purple"]:
                hover_color = self.c["purple_hover"]
            elif bg == self.c["blue"]:
                hover_color = self.c["blue_hover"]
            else:
                hover_color = self.c["hover"]

        fg = text_color or ("#FFFFFF" if bg == self.c["purple"] else self.c["white"])
        return RoundedButton(
            parent,
            text=text,
            command=command,
            bg_color=bg,
            hover_color=hover_color,
            fg_color=fg,
            border_color=border_color,
            radius=radius,
            padx=padx,
            pady=pady,
            font=font,
            width=width,
            height=height,
            anchor=anchor
        )

    def entry(self, parent, **kwargs):
        return tk.Entry(
            parent,
            bg=self.c["panel3"],
            fg=self.c["white"],
            insertbackground=self.c["blue"],
            font=("Segoe UI", 11),
            relief="flat",
            bd=0,
            **kwargs
        )

    def create_cosmic_popup(self, width, height, title_badge, title_text, accent_color=None):
        if self.active_popup is not None and self.active_popup.winfo_exists():
            self.active_popup.destroy()

        accent = accent_color or self.c["blue"]

        overlay = tk.Frame(self.root, bg=self.c["background"])
        overlay.place(relx=0, rely=0, relwidth=1, relheight=1)
        overlay.lift()
        self.active_popup = overlay

        card = tk.Frame(
            overlay,
            width=width,
            height=height,
            bg=self.c["sidebar"],
            highlightbackground=accent,
            highlightthickness=2,
            bd=0
        )
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)

        body = tk.Frame(card, bg=self.c["sidebar"])
        body.pack(fill="both", expand=True, padx=20, pady=18)

        header = self.frame(body, self.c["sidebar"])
        header.pack(fill="x", pady=(0, 12))

        title_wrap = self.frame(header, self.c["sidebar"])
        title_wrap.pack(side="left", fill="x", expand=True)
        self.label(title_wrap, title_badge, 8, accent, "bold").pack(anchor="w")
        self.label(title_wrap, title_text, 16, self.c["white"], "bold").pack(anchor="w", pady=(2, 0))

        def close_popup():
            if overlay.winfo_exists():
                overlay.destroy()
            if self.active_popup is overlay:
                self.active_popup = None

        close_btn = self.button(
            header,
            "✕",
            close_popup,
            color=self.c["panel2"],
            hover_color=self.c["red"],
            text_color=self.c["white"],
            radius=10,
            padx=10,
            pady=4,
            font=("Segoe UI", 10, "bold"),
            width=34,
            height=34
        )
        close_btn.pack(side="right", anchor="n")

        self.frame(body, self.c["border"], height=1).pack(fill="x", pady=(0, 14))

        return overlay, body, close_popup

    def buat_sidebar(self, parent, aktif="beranda"):
        sidebar = self.frame(
            parent,
            self.c["sidebar"],
            width=232
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        brand = self.frame(sidebar, self.c["sidebar"])
        brand.pack(fill="x", padx=20, pady=(26, 26))

        logo = self.frame(brand, self.c["sidebar"])
        logo.pack(anchor="w")

        logo_canvas = tk.Canvas(
            logo,
            width=38,
            height=38,
            bg=self.c["sidebar"],
            highlightthickness=0
        )
        logo_canvas.pack(side="left", padx=(0, 10))
        logo_canvas.create_oval(4, 4, 34, 34, outline=self.c["blue"], width=2)
        logo_canvas.create_oval(10, 10, 28, 28, outline=self.c["purple"], width=2)
        logo_canvas.create_oval(16, 16, 22, 22, fill=self.c["gold"], outline="")
        logo_canvas.create_line(2, 19, 36, 19, fill=self.c["blue"], width=1)

        brand_text = self.frame(logo, self.c["sidebar"])
        brand_text.pack(side="left")
        self.label(brand_text, "PYCHALLENGE", 14, self.c["white"], "bold").pack(anchor="w")
        self.label(brand_text, "PERBATASAN KOSMIK", 7, self.c["blue"], "bold").pack(anchor="w", pady=(2, 0))

        self.label(
            sidebar,
            "PUSAT KENDALI",
            8,
            self.c["muted"],
            "bold"
        ).pack(anchor="w", padx=22, pady=(0, 10))

        navigasi = [
            ("beranda", "◈", "Beranda", self.show_dashboard),
            ("misi", "◎", "Mulai Misi", self.show_start_dialog),
            ("peringkat", "≡", "Papan Peringkat", self.show_leaderboard),
            ("pencapaian", "◇", "Pencapaian", self.show_achievement),
            ("tentang", "ⓘ", "Tentang", self.show_about)
        ]

        for key, simbol, judul, perintah in navigasi:
            terpilih = key == aktif
            nav_btn = self.button(
                sidebar,
                f"{simbol}    {judul}",
                perintah,
                color=self.c["panel"] if terpilih else self.c["sidebar"],
                hover_color=self.c["panel2"],
                text_color=self.c["blue"] if terpilih else self.c["muted"],
                border_color=self.c["purple"] if terpilih else "",
                radius=12,
                padx=16,
                pady=10,
                font=("Segoe UI", 9, "bold" if terpilih else "normal"),
                width=206,
                height=42,
                anchor="w"
            )
            nav_btn.pack(padx=12, pady=3)

        self.frame(sidebar, self.c["border"], height=1).pack(
            fill="x",
            padx=20,
            pady=18
        )

        mode_text = "☀  MODE TERANG" if self.theme_mode == "dark" else "☾  MODE GELAP"
        self.button(
            sidebar,
            mode_text,
            self.toggle_theme,
            color=self.c["panel"],
            hover_color=self.c["panel2"],
            text_color=self.c["white"],
            border_color=self.c["border"],
            radius=12,
            padx=14,
            pady=9,
            font=("Segoe UI", 8, "bold"),
            width=206,
            height=38
        ).pack(padx=12, pady=(0, 16))

        self.label(sidebar, "STATUS GALAKSI", 8, self.c["muted"], "bold").pack(
            anchor="w",
            padx=22
        )

        status = self.frame(sidebar, self.c["sidebar"])
        status.pack(fill="x", padx=22, pady=(8, 0))
        self.label(status, "●", 9, self.c["green"]).pack(side="left")
        self.label(status, "SISTEM AKTIF", 8, self.c["green"], "bold").pack(
            side="left",
            padx=7
        )

        player_outer, player = self.rounded_panel(
            sidebar,
            self.c["panel"],
            radius=14,
            tinggi=78,
            border=self.c["border"]
        )
        player_outer.pack(side="bottom", fill="x", padx=12, pady=14)
        self.label(player, "PILOT SAAT INI", 7, self.c["muted"], "bold").pack(anchor="w", padx=6, pady=(2, 0))
        self.label(
            player,
            self.username if self.username else "PILOT TAMU",
            10,
            self.c["white"],
            "bold"
        ).pack(anchor="w", padx=6, pady=(3, 1))
        self.label(player, "KELAS PENJELAJAH", 7, self.c["blue"]).pack(anchor="w", padx=6)

        return sidebar

    def gambar_bintang(self, canvas, lebar, tinggi, jumlah=85):
        for indeks in range(jumlah):
            x = (indeks * 137 + 29) % max(1, lebar)
            y = (indeks * 83 + 17) % max(1, tinggi)
            radius = 1 if indeks % 4 else 2
            warna = ["#38BDF8", "#F1F5FF", "#8E9DBB"][indeks % 3]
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
        tinggi = max(canvas.winfo_height(), 245)
        canvas.delete("all")
        canvas.create_rectangle(0, 0, lebar, tinggi, fill=self.c["hero_bg"], outline="")
        self.gambar_bintang(canvas, lebar, tinggi, 90)

        canvas.create_oval(
            lebar * 0.58, tinggi * 0.08,
            lebar * 1.04, tinggi * 1.24,
            fill=self.c["hero_ring1"], outline=""
        )
        canvas.create_oval(
            lebar * 0.63, tinggi * 0.18,
            lebar * 0.99, tinggi * 1.12,
            fill=self.c["hero_ring2"], outline=""
        )
        canvas.create_oval(
            lebar * 0.68, tinggi * 0.26,
            lebar * 0.94, tinggi * 0.90,
            fill=self.c["hero_ring3"], outline=""
        )
        canvas.create_oval(
            lebar * 0.71, tinggi * 0.29,
            lebar * 0.81, tinggi * 0.48,
            fill=self.c["hero_highlight"], outline=""
        )
        canvas.create_oval(
            lebar * 0.57, tinggi * 0.42,
            lebar * 1.02, tinggi * 0.75,
            outline="#7C5CFF", width=2
        )
        canvas.create_oval(
            lebar * 0.54, tinggi * 0.38,
            lebar * 1.05, tinggi * 0.79,
            outline="#38BDF8", width=1
        )

        canvas.create_text(
            34, 34,
            text="MISI BARU TERSEDIA",
            fill="#F4C15D",
            font=("Segoe UI", 9, "bold"),
            anchor="w"
        )
        canvas.create_text(
            34, 78,
            text="JELAJAHI SEMESTA",
            fill="#F1F5FF",
            font=("Segoe UI", 26, "bold"),
            anchor="w"
        )
        canvas.create_text(
            34, 116,
            text="PYTHON",
            fill="#38BDF8",
            font=("Segoe UI", 26, "bold"),
            anchor="w"
        )
        canvas.create_text(
            36, 155,
            text="Racik kode, taklukkan tantangan, dan jelajahi galaksi pemrograman.",
            fill="#B7C4DF",
            font=("Segoe UI", 10),
            anchor="w"
        )
        canvas.create_text(
            36, 175,
            text="Buktikan kemampuanmu dan jadilah penjelajah kode terbaik.",
            fill="#B7C4DF",
            font=("Segoe UI", 10),
            anchor="w"
        )
        canvas.create_window(
            128,
            tinggi - 36,
            window=self.hero_start_button,
            width=190,
            height=40
        )
        canvas.create_text(
            lebar - 24,
            tinggi - 16,
            text="SEKTOR 07  /  PERBATASAN GALAKSI",
            fill="#8E9DBB",
            font=("Consolas", 8),
            anchor="e"
        )

    def show_dashboard(self):
        self.current_page = "dashboard"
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
        ).pack(anchor="w", pady=(2, 0))

        right_top = self.frame(topbar)
        right_top.pack(side="right")
        self.label(
            right_top,
            "● GALAKSI TERHUBUNG",
            9,
            self.c["green"],
            "bold"
        ).pack(side="left", padx=(0, 14))
        self.button(
            right_top,
            "LAYAR PENUH",
            self.toggle_fullscreen,
            color=self.c["panel2"],
            text_color=self.c["white"],
            border_color=self.c["border"],
            radius=12,
            padx=14,
            pady=7,
            font=("Segoe UI", 8, "bold")
        ).pack(side="right")

        hero_outer, hero_container = self.rounded_panel(
            content,
            self.c["hero_bg"],
            radius=22,
            tinggi=264,
            border=self.c["border"]
        )
        hero_outer.pack(fill="x", pady=(0, 14))
        self.hero_canvas = tk.Canvas(
            hero_container,
            height=244,
            bg=self.c["hero_bg"],
            highlightthickness=0
        )
        self.hero_canvas.pack(fill="both", expand=True)
        self.hero_start_button = self.button(
            self.hero_canvas,
            "MULAI MISI  →",
            self.show_start_dialog,
            color=self.c["purple"],
            hover_color=self.c["purple_hover"],
            text_color="#FFFFFF",
            radius=14,
            padx=20,
            pady=8,
            font=("Segoe UI", 9, "bold"),
            width=190,
            height=40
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
            self.c["green"],
            "N"
        )
        self.create_planet_card(
            destinations,
            "pro",
            "PLANET ORION",
            "MENENGAH",
            "Tantang pemahaman sintaks, perulangan, dan logika.",
            self.c["blue"],
            "O"
        )
        self.create_planet_card(
            destinations,
            "hacker",
            "PLANET ABYSS",
            "LANJUTAN",
            "Selesaikan algoritma dan tantangan fungsi Python.",
            self.c["purple"],
            "A",
            is_last=True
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
        symbol,
        is_last=False
    ):
        selected = self.selected_level == level
        background = self.c["panel2"] if selected else self.c["panel"]
        card_outer, card = self.rounded_panel(
            parent,
            background,
            radius=20,
            tinggi=182,
            border=color if selected else self.c["border"]
        )
        card_outer.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 0 if is_last else 12)
        )

        top = self.frame(card, background)
        top.pack(fill="x", padx=12, pady=(6, 2))
        planet_canvas = tk.Canvas(
            top,
            width=46,
            height=46,
            bg=background,
            highlightthickness=0
        )
        planet_canvas.pack(side="left")
        planet_canvas.create_oval(3, 3, 43, 43, outline=color, width=2)
        planet_canvas.create_oval(8, 8, 38, 38, fill=color, outline="")
        planet_canvas.create_oval(14, 12, 22, 20, fill="#FFFFFF", outline="")
        planet_canvas.create_text(
            23, 28,
            text=symbol,
            fill="#0D1326",
            font=("Segoe UI", 11, "bold")
        )

        planet_text = self.frame(top, background)
        planet_text.pack(side="left", padx=10)
        self.label(planet_text, planet, 8, color, "bold").pack(anchor="w")
        self.label(
            planet_text,
            level.upper(),
            15,
            self.c["white"],
            "bold"
        ).pack(anchor="w", pady=(2, 0))

        self.label(card, difficulty, 7, color, "bold").pack(
            anchor="w",
            padx=14,
            pady=(4, 2)
        )
        self.label(
            card,
            description,
            9,
            self.c["muted"],
            wraplength=245,
            justify="left"
        ).pack(anchor="w", padx=14, pady=(0, 8))

        teks_tombol = "DIPILIH  ✓" if selected else "PILIH PLANET  →"
        self.button(
            card,
            teks_tombol,
            lambda value=level: self.select_level(value),
            color=color if selected else self.c["panel"],
            hover_color=color if selected else self.c["hover"],
            text_color="#070B16" if selected else color,
            border_color="" if selected else color,
            radius=10,
            padx=14,
            pady=6,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", padx=14, pady=(0, 6))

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
            radius=18,
            tinggi=174
        )
        panel_outer.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 12)
        )
        panel.configure(padx=12, pady=8)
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
            ("BATAS PETUNJUK", f"0{self.MAX_HINTS} / LEVEL"),
            ("JAWABAN BENAR / SALAH", "+20 DETIK  /  -1 NYAWA")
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
            radius=18,
            tinggi=174,
            lebar=300
        )
        panel_outer.pack(side="right", fill="y")
        panel.configure(padx=12, pady=8)
        self.label(panel, "PROFIL PILOT", 9, self.c["blue"], "bold").pack(
            anchor="w",
            pady=(0, 8)
        )

        entries = self.load_leaderboard()
        milik_pemain = [
            item for item in entries
            if item.get("username", "").casefold() == self.username.casefold() and self.username
        ]
        total_skor = sum(self.total_skor_pemain(item) for item in milik_pemain)
        jumlah_misi = len(milik_pemain)
        peringkat = "-"

        if milik_pemain:
            skor_terbaik = max(self.total_skor_pemain(item) for item in milik_pemain)
            for nomor, item in enumerate(entries, start=1):
                if (
                    item.get("username", "").casefold() == self.username.casefold()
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
        _, content, close_popup = self.create_cosmic_popup(
            width=470,
            height=505,
            title_badge="INISIASI MISI KOSMIK",
            title_text="Siapkan Diri untuk Peluncuran",
            accent_color=self.c["purple"]
        )

        self.label(
            content,
            "IDENTITAS PILOT",
            8,
            self.c["muted"],
            "bold"
        ).pack(anchor="w", pady=(2, 6))

        entry_wrap = tk.Frame(
            content,
            bg=self.c["panel3"],
            highlightbackground=self.c["blue"],
            highlightthickness=1,
            height=44
        )
        entry_wrap.pack(fill="x")
        entry_wrap.pack_propagate(False)

        username_entry = self.entry(entry_wrap)
        if self.username:
            username_entry.insert(0, self.username)
        username_entry.pack(fill="both", expand=True, padx=12, pady=6)
        username_entry.focus_set()

        error_label = self.label(content, "", 8, self.c["red"], "bold")
        error_label.pack(anchor="w", pady=(4, 6))

        self.label(
            content,
            "PILIH TUJUAN MISI",
            8,
            self.c["muted"],
            "bold"
        ).pack(anchor="w", pady=(4, 8))

        level_var = tk.StringVar(value=self.selected_level)
        options = [
            ("noob", "PLANET NOVA  —  PEMULA", self.c["green"]),
            ("pro", "PLANET ORION  —  MENENGAH", self.c["blue"]),
            ("hacker", "PLANET ABYSS  —  LANJUTAN", self.c["purple"])
        ]

        option_rows = {}

        def select_opt(val):
            level_var.set(val)
            for k, (btn, col) in option_rows.items():
                is_sel = k == val
                btn.set_colors(
                    bg_color=self.c["panel2"] if is_sel else self.c["panel"],
                    hover_color=self.c["hover"],
                    fg_color=col if is_sel else self.c["muted"],
                    border_color=col if is_sel else self.c["border"]
                )

        for value, title, color in options:
            is_sel = value == self.selected_level
            btn = self.button(
                content,
                f"◈   {title}",
                lambda v=value: select_opt(v),
                color=self.c["panel2"] if is_sel else self.c["panel"],
                hover_color=self.c["hover"],
                text_color=color if is_sel else self.c["muted"],
                border_color=color if is_sel else self.c["border"],
                radius=12,
                padx=14,
                pady=10,
                font=("Segoe UI", 9, "bold"),
                width=426,
                height=42,
                anchor="w"
            )
            btn.pack(fill="x", pady=4)
            option_rows[value] = (btn, color)

        def launch(event=None):
            username = username_entry.get().strip()
            if not username:
                error_label.configure(text="Masukkan nama pengguna terlebih dahulu.")
                return
            if len(username) > 20:
                error_label.configure(text="Nama pengguna maksimal 20 karakter.")
                return

            self.username = username
            self.level = level_var.get()
            self.selected_level = self.level
            close_popup()
            self.start_game()

        username_entry.bind("<Return>", launch)

        self.button(
            content,
            "MULAI MISI  →",
            launch,
            color=self.c["purple"],
            hover_color=self.c["purple_hover"],
            text_color="#FFFFFF",
            radius=14,
            padx=20,
            pady=11,
            font=("Segoe UI", 10, "bold"),
            width=426,
            height=44
        ).pack(fill="x", pady=(16, 0))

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
        self.hints_used = 0
        self.active_hint_data = None
        self.last_result = None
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

    def show_quiz_page(self, preserve_code=None):
        self.current_page = "quiz"
        self.clear_screen()
        self.option_buttons = []
        self.answer_editor = None
        self.cursor_label = None
        self.output_widget = None
        self.submit_button = None
        self.test_button = None
        self.hint_button = None
        self.reset_button = None
        self.action_bar = None
        self.hint_banner_container = None

        outer = self.frame(self.root)
        outer.pack(fill="both", expand=True)

        header = self.frame(outer, self.c["sidebar"], height=68)
        header.pack(fill="x")
        header.pack_propagate(False)

        brand = self.frame(header, self.c["sidebar"])
        brand.pack(side="left", padx=24)
        self.label(brand, "PYCHALLENGE", 14, self.c["white"], "bold").pack(
            anchor="w",
            pady=(11, 0)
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
        ).pack(side="left", padx=24)

        self.timer_label = self.label(
            header,
            self.format_waktu(self.remaining_time),
            16,
            self.c["green"],
            "bold"
        )
        self.timer_label.pack(side="right", padx=(12, 24))

        self.lives_label = self.label(
            header,
            "♥  ♥",
            14,
            self.c["red"],
            "bold"
        )
        self.lives_label.pack(side="right", padx=14)

        self.score_label = self.label(
            header,
            "SKOR  0",
            9,
            self.c["white"],
            "bold"
        )
        self.score_label.pack(side="right", padx=14)

        mode_icon = "☀" if self.theme_mode == "dark" else "☾"
        self.button(
            header,
            mode_icon,
            self.toggle_theme,
            color=self.c["panel2"],
            text_color=self.c["white"],
            border_color=self.c["border"],
            radius=10,
            padx=10,
            pady=5,
            font=("Segoe UI", 10, "bold"),
            width=36,
            height=34
        ).pack(side="right", padx=(0, 8))

        content = self.frame(outer)
        content.pack(fill="both", expand=True, padx=22, pady=14)

        status = self.frame(content)
        status.pack(fill="x", pady=(0, 8))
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
            radius=20,
            lebar=360
        )
        left_outer.pack(side="left", fill="y", padx=(0, 12))

        center_outer, center = self.rounded_panel(
            workspace,
            self.c["panel"],
            radius=20
        )
        center_outer.pack(side="left", fill="both", expand=True, padx=(0, 12))

        right_outer, right = self.rounded_panel(
            workspace,
            self.c["panel"],
            radius=20,
            lebar=340
        )
        right_outer.pack(side="right", fill="y")

        self.build_question_panel(left)
        self.build_answer_panel(center, preserve_code=preserve_code)
        self.build_feedback_panel(right)

        footer = self.frame(outer, self.c["sidebar"], height=60)
        footer.pack(side="bottom", fill="x")
        footer.pack_propagate(False)

        self.label(
            footer,
            "PILIH JAWABAN DAN TEKAN KIRIM JAWABAN UNTUK MENGIRIM JAWABANMU",
            8,
            self.c["muted"],
            "bold"
        ).pack(side="left", padx=24)

        self.button(
            footer,
            "KELUAR MISI",
            self.confirm_exit,
            color=self.c["panel2"],
            text_color=self.c["white"],
            border_color=self.c["border"],
            radius=10,
            padx=14,
            pady=7,
            font=("Segoe UI", 8, "bold")
        ).pack(side="left", padx=6, pady=12)

        info_kanan = (
            "TEKAN ANGKA 1–4 ATAU KLIK PILIHAN LALU KIRIM JAWABAN"
            if self.level == "noob"
            else "F5 UJI KODE  •  CTRL + ENTER KIRIM JAWABAN"
        )
        self.label(
            footer,
            info_kanan,
            8,
            self.c["blue"],
            "bold"
        ).pack(side="right", padx=24)

        self.update_status()

    def build_question_panel(self, parent):
        self.label(
            parent,
            "PESAN MASUK / DESKRIPSI SOAL",
            8,
            self.c["blue"],
            "bold"
        ).pack(anchor="w", padx=14, pady=(10, 10))

        self.label(
            parent,
            self.current_question.get("question", "Selesaikan tantangan Python berikut."),
            14,
            self.c["white"],
            "bold",
            wraplength=310,
            justify="left"
        ).pack(anchor="w", padx=14, pady=(0, 12))

        code_snippet = self.current_question.get("code_snippet", "")
        if code_snippet:
            code_box = self.frame(parent, self.c["panel3"], padx=12, pady=10)
            code_box.pack(fill="x", padx=14, pady=(0, 12))
            self.label(
                code_box,
                code_snippet,
                10,
                self.c["white"],
                font=("Consolas", 10),
                justify="left"
            ).pack(anchor="w")

        if self.level == "hacker":
            function_name = self.current_question.get("function_name", "")
            cases = self.current_question.get("test_cases", [])
            meta = self.frame(parent, self.c["panel"])
            meta.pack(anchor="w", padx=14, pady=(0, 10))
            self.label(
                meta,
                f"FUNGSI: {function_name}",
                8,
                self.c["gold"],
                "bold"
            ).pack(anchor="w")
            self.label(
                meta,
                f"PENGUJIAN: {len(cases)} kasus",
                8,
                self.c["muted"],
                "bold"
            ).pack(anchor="w", pady=(2, 0))

        if self.level == "noob":
            instruksi = "Pilih jawaban yang menurutmu paling tepat pada panel tengah, lalu klik Kirim Jawaban."
        elif self.level == "pro":
            instruksi = "Perbaiki kode awal pada panel tengah sampai hasil keluaran sesuai dengan target soal."
        else:
            instruksi = "Lengkapi fungsi pada panel tengah dan pastikan setiap pengujian menghasilkan nilai yang benar."

        info = self.frame(parent, self.c["panel2"], padx=12, pady=10)
        info.pack(fill="x", padx=14, pady=(4, 0))
        self.label(
            info,
            "ARAHAN MISI",
            8,
            self.c["gold"],
            "bold"
        ).pack(anchor="w", pady=(0, 4))
        self.label(
            info,
            instruksi,
            9,
            self.c["muted"],
            wraplength=290,
            justify="left"
        ).pack(anchor="w")

        bottom = self.frame(parent, self.c["panel"])
        bottom.pack(side="bottom", fill="x", padx=14, pady=10)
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

    def build_answer_panel(self, parent, preserve_code=None):
        top = self.frame(parent, self.c["panel"])
        top.pack(fill="x", padx=14, pady=(10, 8))
        self.label(
            top,
            "RUANG JAWABAN",
            10,
            self.c["white"],
            "bold"
        ).pack(anchor="w")

        subjudul = {
            "noob": "Pilih satu jawaban lalu kirim",
            "pro": "Tulis, uji, atau reset kode Python-mu",
            "hacker": "Lengkapi fungsi Python-mu"
        }.get(self.level, "Jawaban pemain")
        self.label(top, subjudul, 8, self.c["muted"]).pack(anchor="w", pady=(2, 0))

        area_jawaban = self.frame(parent, self.c["panel"])
        area_jawaban.pack(
            fill="both",
            expand=True,
            padx=14,
            pady=(0, 10)
        )

        if self.level == "noob":
            self.build_multiple_choice(area_jawaban)
        else:
            self.build_code_editor(area_jawaban, preserve_code=preserve_code)

        self.hint_banner_container = self.frame(parent, self.c["panel"])

        self.action_bar = self.frame(parent, self.c["panel"])
        self.action_bar.pack(fill="x", padx=14, pady=(0, 10))

        self.submit_button = self.button(
            self.action_bar,
            "KIRIM JAWABAN  →",
            self.submit_answer,
            color=self.c["purple"],
            hover_color=self.c["purple_hover"],
            text_color="#FFFFFF",
            radius=12,
            padx=18,
            pady=9,
            font=("Segoe UI", 9, "bold")
        )
        self.submit_button.pack(side="left")

        if self.level != "noob":
            self.test_button = self.button(
                self.action_bar,
                "UJI KODE",
                self.test_run_code,
                color=self.c["panel2"],
                hover_color=self.c["hover"],
                text_color=self.c["blue"],
                border_color=self.c["border"],
                radius=12,
                padx=14,
                pady=9,
                font=("Segoe UI", 9, "bold")
            )
            self.test_button.pack(side="left", padx=(8, 0))

        self.hint_button = self.button(
            self.action_bar,
            f"PETUNJUK ({self.hints_used}/{self.MAX_HINTS})",
            self.use_hint,
            color=self.c["panel2"],
            hover_color=self.c["hover"],
            text_color=self.c["gold"],
            border_color=self.c["border"],
            radius=12,
            padx=14,
            pady=9,
            font=("Segoe UI", 9, "bold")
        )
        self.hint_button.pack(side="right")

        if self.level != "noob":
            self.reset_button = self.button(
                self.action_bar,
                "RESET KODE",
                self.reset_code,
                color=self.c["panel2"],
                hover_color=self.c["hover"],
                text_color=self.c["red"],
                border_color=self.c["border"],
                radius=12,
                padx=14,
                pady=9,
                font=("Segoe UI", 9, "bold")
            )
            self.reset_button.pack(side="right", padx=(0, 8))

        if self.active_hint_data is not None:
            judul, isi, kuota, warna_key = self.active_hint_data
            self.show_hint_banner(judul, isi, kuota, self.c[warna_key], warna_key)

    def build_feedback_panel(self, parent):
        top = self.frame(parent, self.c["panel"])
        top.pack(fill="x", padx=14, pady=(10, 8))
        self.label(
            top,
            "UMPAN BALIK",
            10,
            self.c["white"],
            "bold"
        ).pack(anchor="w")
        self.label(
            top,
            "Hasil jawaban & keluaran kode muncul di sini",
            8,
            self.c["muted"]
        ).pack(anchor="w", pady=(2, 0))

        console_frame = self.frame(parent, self.c["panel3"])
        console_frame.pack(fill="both", expand=True, padx=14, pady=(0, 12))

        console_scroll = tk.Scrollbar(console_frame, orient="vertical")
        console_scroll.pack(side="right", fill="y")

        self.output_widget = tk.Text(
            console_frame,
            bg=self.c["panel3"],
            fg=self.c["muted"],
            font=("Consolas", 9),
            relief="flat",
            bd=0,
            padx=12,
            pady=12,
            wrap="word",
            state="disabled",
            yscrollcommand=console_scroll.set
        )
        self.output_widget.pack(side="left", fill="both", expand=True)
        console_scroll.configure(command=self.output_widget.yview)

        pesan_awal = (
            "Pilih salah satu jawaban di panel tengah, lalu tekan tombol Kirim Jawaban."
            if self.level == "noob"
            else "Tulis kode Python-mu di panel tengah. Kamu bisa menekan Uji Kode sebelum mengirim jawaban."
        )
        self.tampilkan_konsol(pesan_awal, self.c["muted"])

    def build_multiple_choice(self, parent):
        options = self.current_question.get("options", [])
        if not isinstance(options, list) or not options:
            self.label(
                parent,
                "Pilihan jawaban tidak ditemukan pada data soal.",
                9,
                self.c["red"]
            ).pack(anchor="w", padx=8, pady=15)
            return

        current_val = self.selected_answer.get()

        for indeks, option_text in enumerate(options):
            opt_str = str(option_text)
            is_selected = opt_str == current_val
            tombol = self.button(
                parent,
                f"[{indeks + 1}]  {opt_str}",
                lambda jawaban=opt_str: self.pilih_jawaban_noob(jawaban),
                color=self.c["hover"] if is_selected else self.c["panel2"],
                hover_color=self.c["hover"],
                text_color=self.c["white"],
                border_color=self.c["blue"] if is_selected else self.c["border"],
                radius=12,
                padx=16,
                pady=14,
                font=("Segoe UI", 10, "bold"),
                height=50,
                anchor="w"
            )
            tombol.pack(fill="x", pady=5)
            self.option_buttons.append((tombol, opt_str))

    def pilih_jawaban_noob(self, jawaban):
        if not self.game_active or self.submitting:
            return
        self.selected_answer.set(jawaban)
        for tombol, opt_str in self.option_buttons:
            is_sel = opt_str == jawaban
            tombol.set_colors(
                bg_color=self.c["hover"] if is_sel else self.c["panel2"],
                border_color=self.c["blue"] if is_sel else self.c["border"]
            )

    def build_code_editor(self, parent, preserve_code=None):
        starter_code = (
            preserve_code
            if preserve_code is not None
            else self.current_question.get("starter_code", "")
        )

        editor_header = self.frame(parent, self.c["panel"])
        editor_header.pack(fill="x", pady=(0, 6))
        self.label(
            editor_header,
            "EDITOR PYTHON 3",
            8,
            self.c["blue"],
            "bold"
        ).pack(side="left")
        self.cursor_label = self.label(
            editor_header,
            "Baris 1, Kolom 1",
            8,
            self.c["muted"],
            "bold"
        )
        self.cursor_label.pack(side="right")

        editor_frame = self.frame(parent, self.c["panel3"])
        editor_frame.pack(fill="both", expand=True)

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
            selectforeground="#FFFFFF",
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
        self.answer_editor.bind("<Tab>", self.editor_tab)
        self.answer_editor.bind("<Shift-Tab>", self.editor_shift_tab)
        try:
            self.answer_editor.bind("<ISO_Left_Tab>", self.editor_shift_tab)
        except tk.TclError:
            pass
        self.answer_editor.bind("<Return>", self.editor_enter)
        self.answer_editor.bind("<Control-Return>", self.submit_shortcut)
        self.answer_editor.bind("<Control-KP_Enter>", self.submit_shortcut)
        self.answer_editor.bind("<KeyRelease>", lambda _e: self.update_cursor_pos())
        self.answer_editor.bind("<ButtonRelease-1>", lambda _e: self.update_cursor_pos())
        self.update_cursor_pos()

    def editor_tab(self, event):
        editor = event.widget
        if editor.tag_ranges("sel"):
            editor.delete("sel.first", "sel.last")
        editor.insert("insert", "    ")
        self.update_cursor_pos()
        return "break"

    def editor_shift_tab(self, event):
        editor = event.widget
        awal_baris = editor.index("insert linestart")
        isi_baris = editor.get(awal_baris, "insert lineend")
        jumlah_spasi = len(isi_baris) - len(isi_baris.lstrip(" "))
        hapus = min(4, jumlah_spasi)
        if hapus > 0:
            editor.delete(awal_baris, f"{awal_baris}+{hapus}c")
        self.update_cursor_pos()
        return "break"

    def editor_enter(self, event):
        editor = event.widget
        if editor.tag_ranges("sel"):
            editor.delete("sel.first", "sel.last")
        baris_sekarang = editor.get("insert linestart", "insert")
        spasi_awal = " " * (len(baris_sekarang) - len(baris_sekarang.lstrip(" ")))
        if baris_sekarang.rstrip().endswith(":"):
            spasi_awal += "    "
        editor.insert("insert", "\n" + spasi_awal)
        editor.see("insert")
        self.update_cursor_pos()
        return "break"

    def update_cursor_pos(self):
        if self.answer_editor is None or not self.answer_editor.winfo_exists():
            return
        if self.cursor_label is None or not self.cursor_label.winfo_exists():
            return
        baris, kolom = self.answer_editor.index("insert").split(".")
        self.cursor_label.configure(text=f"Baris {baris}, Kolom {int(kolom) + 1}")

    def reset_code(self):
        if not self.game_active or self.level == "noob" or self.submitting:
            return
        if self.answer_editor is None or not self.answer_editor.winfo_exists():
            return
        starter_code = self.current_question.get("starter_code", "")
        self.answer_editor.delete("1.0", "end")
        self.answer_editor.insert("1.0", starter_code)
        self.answer_editor.mark_set("insert", "1.0")
        self.update_cursor_pos()
        self.tampilkan_konsol("Kode berhasil direset kembali ke kondisi awal.", self.c["blue"])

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
        if self.hint_button is not None and self.hint_button.winfo_exists():
            self.hint_button.set_text(f"PETUNJUK ({self.hints_used}/{self.MAX_HINTS})")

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
            return self.answer_editor.get("1.0", "end-1c").rstrip()
        return ""

    def nonaktifkan_pilihan(self):
        for tombol, _ in self.option_buttons:
            tombol.set_state("disabled")

    def submit_answer(self):
        if not self.game_active or self.submitting:
            return

        jawaban = self.ambil_jawaban()
        if not jawaban.strip():
            self.tampilkan_konsol(
                "Jawaban masih kosong. Pilih atau tulis jawaban terlebih dahulu.",
                self.c["gold"]
            )
            return

        self.submitting = True
        self.nonaktifkan_pilihan()

        if self.submit_button is not None:
            self.submit_button.set_state("disabled")
            self.submit_button.set_text("MEMERIKSA...")
        if self.test_button is not None:
            self.test_button.set_state("disabled")
        if self.hint_button is not None:
            self.hint_button.set_state("disabled")
        if self.reset_button is not None:
            self.reset_button.set_state("disabled")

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
        self.tampilkan_konsol(detail, warna)
        self.update_status()

        game_over = bool(hasil.get("game_over", False))
        soal_berikutnya = hasil.get("next_question")
        if game_over or not soal_berikutnya:
            self.transition_job = self.root.after(1600, self.finish_game)
            return

        jeda = 1100 if self.level == "noob" else 1600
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
        self.active_hint_data = None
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

    def hide_hint_banner(self):
        self.active_hint_data = None
        if self.hint_banner_container is not None and self.hint_banner_container.winfo_exists():
            for child in self.hint_banner_container.winfo_children():
                child.destroy()
            self.hint_banner_container.pack_forget()

    def _draw_mentor_icon(self, canvas, stroke_color):
        canvas.delete("all")
        canvas.create_oval(7, 3, 21, 16, outline=stroke_color, width=1.6)
        canvas.create_arc(5, 11, 23, 26, start=180, extent=180, style="arc", outline=stroke_color, width=1.6)
        canvas.create_line(11, 9, 12, 9, fill=stroke_color, width=1.6)
        canvas.create_line(16, 9, 17, 9, fill=stroke_color, width=1.6)
        canvas.create_line(10, 14, 18, 14, fill=stroke_color, width=1.3)

    def show_hint_banner(self, judul, isi_petunjuk, status_kuota, warna_aksen, warna_key="gold"):
        if self.hint_banner_container is None or not self.hint_banner_container.winfo_exists():
            return

        self.active_hint_data = (judul, isi_petunjuk, status_kuota, warna_key)

        for child in self.hint_banner_container.winfo_children():
            child.destroy()

        if self.action_bar is not None and self.action_bar.winfo_exists():
            self.hint_banner_container.pack(fill="x", padx=14, pady=(0, 10), before=self.action_bar)
        else:
            self.hint_banner_container.pack(fill="x", padx=14, pady=(0, 10))

        banner_box = tk.Frame(
            self.hint_banner_container,
            bg=self.c["panel2"],
            highlightbackground=self.c["border"],
            highlightthickness=1,
            padx=14,
            pady=12
        )
        banner_box.pack(fill="x")

        top_row = self.frame(banner_box, self.c["panel2"])
        top_row.pack(fill="x", pady=(0, 8))

        left_badge = self.frame(top_row, self.c["panel2"])
        left_badge.pack(side="left")

        icon_canvas = tk.Canvas(
            left_badge,
            width=28,
            height=28,
            bg=self.c["panel2"],
            highlightthickness=0,
            bd=0
        )
        icon_canvas.pack(side="left")
        self._draw_mentor_icon(icon_canvas, self.c["white"])

        self.label(
            left_badge,
            f"{judul}  •  {status_kuota}",
            8,
            warna_aksen,
            "bold"
        ).pack(side="left", padx=(8, 0))

        close_frame = tk.Frame(
            top_row,
            width=28,
            height=28,
            bg=self.c["panel2"],
            highlightbackground=self.c["border"],
            highlightthickness=1,
            cursor="hand2"
        )
        close_frame.pack(side="right")
        close_frame.pack_propagate(False)

        close_lbl = tk.Label(
            close_frame,
            text="✕",
            bg=self.c["panel2"],
            fg=self.c["white"],
            font=("Segoe UI", 10, "bold"),
            cursor="hand2"
        )
        close_lbl.pack(fill="both", expand=True)

        def on_close_enter(e):
            close_frame.configure(bg=self.c["red"], highlightbackground=self.c["red"])
            close_lbl.configure(bg=self.c["red"], fg="#FFFFFF")

        def on_close_leave(e):
            close_frame.configure(bg=self.c["panel2"], highlightbackground=self.c["border"])
            close_lbl.configure(bg=self.c["panel2"], fg=self.c["white"])

        for w in (close_frame, close_lbl):
            w.bind("<Enter>", on_close_enter)
            w.bind("<Leave>", on_close_leave)
            w.bind("<ButtonRelease-1>", lambda e: self.hide_hint_banner())

        hint_msg = self.label(
            banner_box,
            isi_petunjuk,
            10,
            self.c["white"],
            wraplength=560,
            justify="left"
        )
        hint_msg.pack(anchor="w", fill="x")

        banner_box.bind(
            "<Configure>",
            lambda e: hint_msg.configure(wraplength=max(240, e.width - 32))
        )

    def use_hint(self):
        if not self.game_active or self.submitting:
            return

        if self.hints_used >= self.MAX_HINTS and not getattr(self.engine, "hint_terpakai", False):
            self.show_hint_banner(
                "BATAS PETUNJUK HABIS",
                "Kamu sudah menggunakan seluruh kuota petunjuk (3/3) pada level ini.",
                f"{self.hints_used}/{self.MAX_HINTS}",
                self.c["red"],
                "red"
            )
            return

        hasil = self.engine.use_hint()
        self.sync_engine_state()
        berhasil = bool(hasil.get("success", False))
        petunjuk = str(hasil.get("hint", "Petunjuk tidak tersedia untuk soal ini."))
        self.hints_used = min(self.MAX_HINTS, hasil.get("hints_used", self.hints_used))
        self.update_status()

        if berhasil:
            self.show_hint_banner(
                "PETUNJUK MENTOR",
                petunjuk,
                f"{self.hints_used}/{self.MAX_HINTS}",
                self.c["gold"],
                "gold"
            )
        else:
            self.show_hint_banner(
                "PETUNJUK TIDAK TERSEDIA",
                petunjuk,
                f"{self.hints_used}/{self.MAX_HINTS}",
                self.c["red"],
                "red"
            )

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

        berhasil = self.lives > 0 and self.remaining_time > 0
        if self.lives <= 0 and self.remaining_time <= 0:
            alasan_gagal = "Nyawa dan Waktu Habis"
        elif self.lives <= 0:
            alasan_gagal = "Nyawa Habis"
        elif self.remaining_time <= 0:
            alasan_gagal = "Waktu Habis"
        else:
            alasan_gagal = ""

        hasil_akhir = self.engine.get_final_result()
        self.result_saved = True

        total_skor = hasil_akhir.get("skor_dasar", 0) + hasil_akhir.get("speed_points", 0)
        nilai = hasil_akhir.get("grade", "D")
        self.show_result_page(total_skor, nilai, hasil_akhir, berhasil, alasan_gagal)

    def show_result_page(self, total_skor, nilai, hasil, berhasil=True, alasan_gagal=""):
        self.current_page = "result"
        self.last_result = (total_skor, nilai, hasil, berhasil, alasan_gagal)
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

        warna_status = self.c["green"] if berhasil else self.c["red"]
        judul_status = (
            "Misi Berhasil Diselesaikan"
            if berhasil
            else f"Misi Gagal — {alasan_gagal}"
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
            judul_status,
            26,
            warna_status,
            "bold"
        ).pack(anchor="w", pady=(5, 19))

        panel_outer, panel = self.rounded_panel(
            content,
            self.c["panel"],
            radius=22,
            tinggi=270,
            border=warna_status
        )
        panel_outer.pack(fill="x")
        self.label(
            panel,
            "TOTAL SKOR AKHIR",
            9,
            self.c["gold"],
            "bold"
        ).pack(pady=(20, 4))
        self.label(
            panel,
            str(total_skor),
            54,
            self.c["white"],
            "bold"
        ).pack()
        self.label(
            panel,
            "POIN",
            8,
            self.c["muted"],
            "bold"
        ).pack(pady=(0, 16))

        stats = self.frame(panel, self.c["panel"])
        stats.pack(fill="x", padx=20, pady=(0, 16))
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
            self.label(blok, judul, 7, self.c["muted"], "bold").pack(pady=(10, 4))
            self.label(blok, str(nilai_stat), 11, self.c["white"], "bold").pack(pady=(0, 10))

        rincian_outer, rincian = self.rounded_panel(
            content,
            self.c["panel"],
            radius=16,
            tinggi=88
        )
        rincian_outer.pack(fill="x", pady=(14, 0))
        rincian.configure(padx=14, pady=10)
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
        ).pack(anchor="w", pady=(6, 0))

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
            color=self.c["panel2"],
            text_color=self.c["white"],
            border_color=self.c["border"]
        ).pack(side="left", padx=10)

    def pilih_filter_leaderboard(self, filter_baru):
        self.leaderboard_filter = filter_baru
        self.show_leaderboard()

    def show_leaderboard(self):
        self.current_page = "leaderboard"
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
        ).pack(anchor="w", pady=(4, 12))

        filter_bar = self.frame(content)
        filter_bar.pack(fill="x", pady=(0, 12))
        daftar_filter = [
            ("all", "SEMUA"),
            ("noob", "NOOB"),
            ("pro", "PRO"),
            ("hacker", "HACKER")
        ]
        for kode, teks_btn in daftar_filter:
            aktif = self.leaderboard_filter == kode
            self.button(
                filter_bar,
                teks_btn,
                lambda v=kode: self.pilih_filter_leaderboard(v),
                color=self.c["blue"] if aktif else self.c["panel2"],
                hover_color=self.c["blue_hover"] if aktif else self.c["hover"],
                text_color=self.c["btn_text_dark"] if aktif else self.c["white"],
                border_color="" if aktif else self.c["border"],
                radius=10,
                padx=14,
                pady=6,
                font=("Segoe UI", 8, "bold")
            ).pack(side="left", padx=(0, 8))

        table_outer, table_frame = self.rounded_panel(
            content,
            self.c["panel"],
            radius=20,
            tinggi=470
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
            "PERINGKAT",
            "NAMA PILOT",
            "PLANET",
            "SKOR DASAR",
            "POIN KECEPATAN",
            "NILAI"
        ]
        for kolom, judul in enumerate(judul_kolom):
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
        if self.leaderboard_filter != "all":
            entries = [
                item for item in entries
                if str(item.get("level", "")).lower() == self.leaderboard_filter
            ]

        for nomor, item in enumerate(entries, start=1):
            nama_pilot = str(item.get("username", "Tanpa Nama"))
            milik_saya = bool(self.username) and nama_pilot.casefold() == self.username.casefold()
            warna_baris = self.c["panel"] if nomor % 2 else self.c["panel2"]
            values = [
                f"#{nomor}",
                f"{nama_pilot} (Kamu)" if milik_saya else nama_pilot,
                str(item.get("level", "-")).upper(),
                str(item.get("skor_dasar", 0)),
                str(item.get("speed_points", 0)),
                str(item.get("grade", "-"))
            ]
            for kolom, nilai in enumerate(values):
                if kolom == 0:
                    warna_teks = self.c["gold"]
                elif milik_saya:
                    warna_teks = self.c["green"]
                else:
                    warna_teks = self.c["white"]
                tk.Label(
                    table,
                    text=nilai,
                    bg=warna_baris,
                    fg=warna_teks,
                    font=("Segoe UI", 9, "bold" if kolom == 0 or milik_saya else "normal"),
                    padx=8,
                    pady=12,
                    anchor="center"
                ).grid(row=nomor, column=kolom, sticky="nsew", padx=2, pady=2)

        if not entries:
            self.label(
                content,
                "Belum ada catatan misi untuk filter ini.",
                10,
                self.c["muted"]
            ).pack(anchor="w", pady=12)

        self.button(
            content,
            "KEMBALI KE BERANDA",
            self.show_dashboard,
            color=self.c["panel2"],
            text_color=self.c["white"],
            border_color=self.c["border"]
        ).pack(anchor="w", pady=17)

    def show_achievement(self):
        self.current_page = "achievement"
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
            if item.get("username", "").casefold() == self.username.casefold() and self.username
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
                radius=16,
                tinggi=86
            )
            card_outer.pack(fill="x", pady=6)
            card.configure(padx=16, pady=10)
            warna = self.c["gold"] if terbuka else self.c["muted"]
            self.label(card, "◆" if terbuka else "◇", 20, warna, "bold").pack(
                side="left",
                padx=(0, 16)
            )
            detail = self.frame(card, self.c["panel"])
            detail.pack(side="left")
            self.label(detail, judul, 10, warna, "bold").pack(anchor="w")
            self.label(detail, deskripsi, 9, self.c["muted"]).pack(
                anchor="w",
                pady=(3, 0)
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
            color=self.c["panel2"],
            text_color=self.c["white"],
            border_color=self.c["border"]
        ).pack(anchor="w", pady=20)

    def show_about(self):
        self.current_page = "about"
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
            radius=20,
            tinggi=350
        )
        panel_outer.pack(fill="x")
        self.label(
            panel,
            "PERBATASAN KOSMIK",
            20,
            self.c["blue"],
            "bold"
        ).pack(anchor="w", padx=20, pady=(20, 10))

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
        ).pack(anchor="w", padx=20, pady=(0, 20))
        self.label(
            panel,
            "FITUR PERMAINAN",
            9,
            self.c["gold"],
            "bold"
        ).pack(anchor="w", padx=20, pady=(0, 8))

        fitur = [
            "Tiga tingkat kesulitan: Noob, Pro, dan Hacker.",
            "Lima soal acak dalam setiap sesi permainan.",
            "Sistem hitung mundur, nyawa, dan batas 3 petunjuk per level.",
            "Skor dasar, poin kecepatan, dan bonus kombo.",
            "Mode Gelap & Mode Terang, Papan Peringkat, serta Pencapaian."
        ]
        for item in fitur:
            self.label(
                panel,
                f"—  {item}",
                9,
                self.c["muted"]
            ).pack(anchor="w", padx=20, pady=4)

        self.button(
            content,
            "KEMBALI KE BERANDA",
            self.show_dashboard,
            color=self.c["panel2"],
            text_color=self.c["white"],
            border_color=self.c["border"]
        ).pack(anchor="w", pady=20)
