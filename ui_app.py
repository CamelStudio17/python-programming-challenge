# Mengimpor fungsi pemeriksa jawaban dan uji coba kode.
import tkinter as tk
import time

# Menghubungkan antarmuka aplikasi dengan mesin permainan.
from quiz_engine import QuizEngine

# Mengatur batas penggunaan petunjuk dan konfigurasi tampilan level.
HINT_LIMIT = 3
FILTER_PERINGKAT = (("NOOB", "noob"), ("PRO", "pro"), ("HACKER", "hacker"))
KATA_KUNCI_PYTHON = {
    "def", "return", "if", "elif", "else", "for", "while", "in",
    "print", "and", "or", "not", "break", "continue", "pass", "range", "len", "import"
}
KONSTANTA_PYTHON = {"True", "False", "None"}
AWALAN_ERROR = (
    "SyntaxError:", "IndentationError:", "NameError:", "TypeError:",
    "IndexError:", "KeyError:", "ValueError:", "ZeroDivisionError:",
    "RuntimeError:", "Perintah ", "Batas langkah", "Jangan gunakan input()",
    "Tidak ada output!", "Fungsi '"
)
FONT = "Segoe UI"
MONO = "Consolas"

# Kumpulan warna untuk tampilan gelap dan terang aplikasi.
DARK = {
    "background": "#080B18", "sidebar": "#10182C", "panel": "#151F38",
    "panel2": "#1C2945", "panel3": "#0C1224", "hover": "#2B3C60",
    "purple": "#8B5CF6", "blue": "#38BDF8", "white": "#F3F5FF",
    "muted": "#A0AEC7", "gold": "#F5C96A", "green": "#51D6A0",
    "red": "#F16F83", "border": "#293653",
    "p_noob": "#51D6A0", "p_pro": "#38BDF8", "p_hacker": "#A78BFA",
}
LIGHT = {
    "background": "#EEF0F9", "sidebar": "#FFFFFF", "panel": "#FFFFFF",
    "panel2": "#EAEEF9", "panel3": "#F4F6FC", "hover": "#DCE3F5",
    "purple": "#7545E6", "blue": "#0B74B8", "white": "#16203A",
    "muted": "#5B6785", "gold": "#A86A0B", "green": "#1B8559",
    "red": "#C2364F", "border": "#D3D9EC",
    "p_noob": "#1B8559", "p_pro": "#0B74B8", "p_hacker": "#7545E6",
}

LEVELS = (
    ("noob", "Planet Nova", "Pemula",
     "Pelajari dasar Python dan logika pemrograman.", "p_noob", "plain"),
    ("pro", "Planet Orion", "Menengah",
     "Perbaiki sintaks, perulangan, dan logika.", "p_pro", "ring"),
    ("hacker", "Planet Abyss", "Lanjutan",
     "Selesaikan algoritma dan tantangan fungsi.", "p_hacker", "bands"),
)
JUDUL_LEVEL = {
    "noob": "Misi pemula",
    "pro": "Misi menengah",
    "hacker": "Misi lanjutan",
}
INFO_LEVEL = {
    "noob": {
        "skor": 20, "bonus_waktu": 15, "penalti_hint": 15,
        "bonus_akurasi": 3, "kombo_poin": 10, "kombo_waktu": 15, "nyawa_utuh": 15
    },
    "pro": {
        "skor": 30, "bonus_waktu": 25, "penalti_hint": 20,
        "bonus_akurasi": 5, "kombo_poin": 15, "kombo_waktu": 20, "nyawa_utuh": 20
    },
    "hacker": {
        "skor": 40, "bonus_waktu": 35, "penalti_hint": 25,
        "bonus_akurasi": 8, "kombo_poin": 20, "kombo_waktu": 25, "nyawa_utuh": 25
    },
}


def mix(c1, c2, t):
    t = max(0.0, min(1.0, t))
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02X%02X%02X" % tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3))


def rapikan_kode_awal(teks):
    kode = str(teks or "").replace("\r\n", "\n").lstrip("\n")
    baris_list = kode.split("\n")
    spasi_min = None
    for baris in baris_list:
        if baris.strip():
            spasi = len(baris) - len(baris.lstrip(" "))
            if spasi_min is None or spasi < spasi_min:
                spasi_min = spasi
    if spasi_min:
        baris_list = [
            b[spasi_min:] if len(b) >= spasi_min else b.lstrip(" ")
            for b in baris_list
        ]
    return "\n".join(baris_list)


def rounded_points(x1, y1, x2, y2, r):
    r = max(1, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    return [
        x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
        x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2, x2 - r, y2, x2 - r, y2,
        x1 + r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y2 - r, x1, y1 + r,
        x1, y1 + r, x1, y1,
    ]


def rounded_shape(canvas, x1, y1, x2, y2, r, **kwargs):
    return canvas.create_polygon(
        rounded_points(x1, y1, x2, y2, r),
        smooth=True, splinesteps=24, **kwargs
    )


def draw_heart(canvas, cx, cy, size, fill="", outline="", width=1.6):
    s = size
    pts = [
        cx, cy + 0.85 * s,
        cx - 0.95 * s, cy - 0.05 * s,
        cx - 0.95 * s, cy - 0.65 * s,
        cx - 0.45 * s, cy - 0.92 * s,
        cx, cy - 0.42 * s,
        cx + 0.45 * s, cy - 0.92 * s,
        cx + 0.95 * s, cy - 0.65 * s,
        cx + 0.95 * s, cy - 0.05 * s,
    ]
    canvas.create_polygon(pts, smooth=True, splinesteps=18, fill=fill,
                          outline=outline, width=width)


def draw_icon(canvas, kind, cx, cy, color):
    tag = "icon"
    if kind == "dashboard":
        for dx, dy in ((-7, -7), (1, -7), (-7, 1), (1, 1)):
            canvas.create_rectangle(cx + dx, cy + dy, cx + dx + 6, cy + dy + 6,
                                    outline=color, tags=tag)
    elif kind == "misi":
        canvas.create_polygon(cx - 4, cy - 7, cx + 7, cy, cx - 4, cy + 7,
                              outline=color, fill="", tags=tag)
    elif kind == "leaderboard":
        canvas.create_rectangle(cx - 7, cy, cx - 3, cy + 7, outline=color, tags=tag)
        canvas.create_rectangle(cx - 2, cy - 7, cx + 2, cy + 7, outline=color, tags=tag)
        canvas.create_rectangle(cx + 3, cy - 3, cx + 7, cy + 7, outline=color, tags=tag)
    elif kind == "achievement":
        canvas.create_polygon(cx, cy - 8, cx + 7, cy, cx, cy + 8, cx - 7, cy,
                              outline=color, fill="", tags=tag)
    else:
        canvas.create_oval(cx - 7, cy - 7, cx + 7, cy + 7, outline=color, tags=tag)
        canvas.create_line(cx, cy - 1, cx, cy + 4, fill=color, tags=tag)
        canvas.create_oval(cx - 1, cy - 4, cx + 1, cy - 2, fill=color, outline=color, tags=tag)


def draw_planet_icon(canvas, cx, cy, r, color, bg, style="plain"):
    gelap = mix(color, bg, 0.55)
    tengah = mix(color, bg, 0.25)
    if style == "ring":
        canvas.create_arc(cx - r * 1.7, cy - r * 0.5, cx + r * 1.7, cy + r * 0.5,
                          start=0, extent=180, style="arc", outline=mix(color, bg, 0.2), width=2)
    canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=gelap, outline="")
    canvas.create_oval(cx - r * 0.9, cy - r * 0.9, cx + r * 0.6, cy + r * 0.6,
                       fill=tengah, outline="")
    canvas.create_oval(cx - r * 0.7, cy - r * 0.7, cx + r * 0.1, cy + r * 0.1,
                       fill=color, outline="")
    if style == "bands":
        for dy in (-0.25, 0.2, 0.55):
            half = (max(r * r - (dy * r) ** 2, 1)) ** 0.5 * 0.94
            canvas.create_line(cx - half, cy + dy * r, cx + half, cy + dy * r,
                               fill=mix(gelap, bg, 0.35), width=1)
    if style == "ring":
        canvas.create_arc(cx - r * 1.7, cy - r * 0.5, cx + r * 1.7, cy + r * 0.5,
                          start=180, extent=180, style="arc", outline=mix(color, bg, 0.2), width=2)


def button_style(c, kind, latar):
    if kind == "primary":
        return {"fill": c["purple"], "fg": "#FFFFFF",
                "hover": mix(c["purple"], "#FFFFFF", 0.16), "ring": None,
                "glow": c["purple"], "off": c["panel2"], "off_fg": c["muted"]}
    if kind == "danger":
        return {"fill": c["red"], "fg": "#FFFFFF",
                "hover": mix(c["red"], "#FFFFFF", 0.16), "ring": None,
                "glow": c["red"], "off": c["panel2"], "off_fg": c["muted"]}
    if kind == "gold":
        return {"fill": c["panel2"], "fg": c["gold"], "hover": c["hover"],
                "ring": mix(c["panel2"], c["gold"], 0.5), "glow": c["gold"],
                "off": c["panel2"], "off_fg": c["muted"]}
    if kind == "ghost":
        return {"fill": latar, "fg": c["muted"], "hover": c["panel2"], "ring": None,
                "glow": c["purple"], "off": latar, "off_fg": mix(latar, c["muted"], 0.5)}
    if kind == "nav":
        return {"fill": latar, "fg": c["muted"], "hover": c["panel2"], "ring": None,
                "glow": c["purple"], "off": latar, "off_fg": c["muted"],
                "icon": c["muted"]}
    if kind == "navon":
        return {"fill": c["panel2"], "fg": c["white"], "hover": c["panel2"], "ring": None,
                "glow": c["purple"], "off": c["panel2"], "off_fg": c["muted"],
                "icon": c["blue"]}
    if kind == "option":
        return {"fill": c["panel2"], "fg": c["white"], "hover": c["hover"],
                "ring": c["border"], "glow": c["purple"], "off": c["panel2"],
                "off_fg": c["muted"]}
    if kind == "optionon":
        return {"fill": c["purple"], "fg": "#FFFFFF",
                "hover": c["purple"], "ring": None, "glow": c["purple"],
                "off": c["purple"], "off_fg": "#FFFFFF"}
    return {"fill": c["panel2"], "fg": c["white"], "hover": c["hover"],
            "ring": c["border"], "glow": c["purple"], "off": mix(latar, c["panel2"], 0.6),
            "off_fg": mix(c["panel2"], c["muted"], 0.6)}


# Class untuk membuat tombol khusus dengan desain PyChallenge.
class CosmicButton(tk.Canvas):
    def __init__(self, parent, text, command, style, height=38, padx=20, size=10,
                 stretch=False, align="center", icon=None, glow=False):
        pad = 6 if glow else 1
        super().__init__(
            parent, bg=parent.cget("bg"), highlightthickness=0, bd=0,
            cursor="hand2", takefocus=1, height=height + pad * 2
        )
        self._backdrop = parent.cget("bg")
        self._text = text
        self._cmd = command
        self._style = style
        self._padx = padx
        self._size = size
        self._stretch = stretch
        self._align = align
        self._icon = icon
        self._glow = glow
        self._pad = pad
        self._enabled = True
        self._inside = False
        self._focused = False

        self._hitung_lebar()
        self._render()

        self.bind("<Configure>", lambda _e: self._render())
        self.bind("<Enter>", self._enter)
        self.bind("<Leave>", self._leave)
        self.bind("<ButtonRelease-1>", self._release)
        self.bind("<FocusIn>", self._focus_in)
        self.bind("<FocusOut>", self._focus_out)
        self.bind("<Return>", self._key)
        self.bind("<space>", self._key)

    def _hitung_lebar(self):
        if self._stretch:
            return
        probe = self.create_text(0, 0, text=self._text, anchor="nw",
                                 font=(FONT, self._size, "bold"))
        box = self.bbox(probe)
        self.delete(probe)
        lebar_teks = (box[2] - box[0]) if box else len(self._text) * 8
        lebar = lebar_teks + self._padx * 2 + (26 if self._icon else 0)
        self.configure(width=int(lebar) + self._pad * 2)

    def _enter(self, _event):
        self._inside = True
        if self._enabled:
            self._render()

    def _leave(self, _event):
        self._inside = False
        if self._enabled:
            self._render()

    def _focus_in(self, _event):
        self._focused = True
        self._render()

    def _focus_out(self, _event):
        self._focused = False
        self._render()

    def _release(self, event):
        if not self._enabled:
            return
        w = self.winfo_width()
        h = self.winfo_height()
        if 0 <= event.x <= w and 0 <= event.y <= h:
            self._cmd()

    def _key(self, _event):
        if self._enabled:
            self._cmd()
        return "break"

    def set_text(self, text):
        self._text = text
        self._hitung_lebar()
        self._render()

    def set_style(self, style):
        self._style = style
        self._render()

    def set_enabled(self, aktif):
        self._enabled = bool(aktif)
        self.configure(cursor="hand2" if aktif else "arrow")
        self._render()

    def _render(self):
        self.delete("all")
        w = self.winfo_width()
        if w <= 1:
            w = int(float(self.cget("width")))
        h = self.winfo_height()
        if h <= 1:
            h = int(float(self.cget("height")))
        if w <= 2 or h <= 2:
            return
        p = self._pad
        s = self._style
        aktif = self._enabled
        isi = s["fill"] if aktif else s["off"]
        if aktif and self._inside:
            isi = s["hover"]
        warna_teks = s["fg"] if aktif else s["off_fg"]
        r = (h - p * 2) / 2
        if self._glow and aktif:
            for grow, alpha in ((5, 0.10), (3, 0.18), (1, 0.30)):
                rounded_shape(self, p - grow, p - grow, w - p + grow, h - p + grow, r + grow,
                              fill=mix(self._backdrop, s["glow"], alpha), outline="")
        garis = s.get("ring") or ""
        lebar_garis = 1
        if self._focused:
            garis = warna_teks
            lebar_garis = 2
        rounded_shape(self, p, p, w - p, h - p, r, fill=isi, outline=garis, width=lebar_garis)
        cy = h / 2
        warna_ikon = s.get("icon", warna_teks) if aktif else warna_teks
        if self._align == "w":
            x = p + self._padx + (26 if self._icon else 0)
            self.create_text(x, cy, text=self._text, anchor="w", fill=warna_teks,
                             font=(FONT, self._size, "bold"))
            if self._icon:
                draw_icon(self, self._icon, p + self._padx + 8, cy, warna_ikon)
        else:
            self.create_text(w / 2, cy, text=self._text, anchor="center", fill=warna_teks,
                             font=(FONT, self._size, "bold"))


class MiniScrollbar(tk.Canvas):
    def __init__(self, parent, command, track, thumb, thumb_hover, line=None, width=12):
        super().__init__(parent, width=width, bg=track, highlightthickness=0, bd=0)
        self._command = command
        self._line = line
        self._thumb = thumb
        self._thumb_hover = thumb_hover
        self._first = 0.0
        self._last = 1.0
        self._offset = 0.0
        self._hover = False
        self._dragging = False
        self.bind("<Configure>", lambda _e: self._render())
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<B1-Motion>", self._drag)
        self.bind("<ButtonRelease-1>", self._release)
        self.bind("<Enter>", self._enter)
        self.bind("<Leave>", self._leave)

    def set(self, first, last):
        self._first = float(first)
        self._last = float(last)
        self._render()

    def _enter(self, _event):
        self._hover = True
        self._render()

    def _leave(self, _event):
        self._hover = False
        if not self._dragging:
            self._render()

    def _release(self, _event):
        self._dragging = False
        self._render()

    def _render(self):
        self.delete("all")
        h = self.winfo_height()
        w = max(self.winfo_width(), int(float(self.cget("width"))))
        if h <= 1 or self._last - self._first >= 0.998:
            self.configure(cursor="")
            return
        self.configure(cursor="hand2")
        cx = w / 2
        if self._line:
            self.create_line(cx, 6, cx, h - 6, fill=self._line, width=2, capstyle="round")
        y1 = max(6, self._first * h)
        y2 = min(h - 6, max(self._last * h, y1 + 32))
        if y2 - y1 < 28:
            y1 = max(6, y2 - 28)
        aktif = self._hover or self._dragging
        warna = self._thumb_hover if aktif else self._thumb
        self.create_line(cx, y1, cx, y2, fill=warna, width=6 if aktif else 4, capstyle="round")

    def _press(self, event):
        if self._last - self._first >= 0.998:
            return
        self._dragging = True
        h = max(self.winfo_height(), 1)
        y1 = self._first * h
        y2 = self._last * h
        if y1 <= event.y <= y2:
            self._offset = (event.y - y1) / h
        else:
            self._offset = (self._last - self._first) / 2
            self._command("moveto", max(0.0, event.y / h - self._offset))
        self._render()

    def _drag(self, event):
        if not self._dragging:
            return
        h = max(self.winfo_height(), 1)
        self._command("moveto", max(0.0, event.y / h - self._offset))


# Class untuk membuat dialog atau jendela pemberitahuan.
class CosmicDialog:
    def __init__(self, app, lebar, tinggi, aksen=None, on_close=None):
        c = app.c
        self.app = app
        self.closed = False
        self.on_close = on_close
        root = app.root

        top = tk.Toplevel(root)
        top.withdraw()
        top.overrideredirect(True)
        top.configure(bg=aksen or c["border"])
        self.top = top

        root.update_idletasks()
        x = root.winfo_rootx() + (root.winfo_width() - lebar) // 2
        y = root.winfo_rooty() + (root.winfo_height() - tinggi) // 2
        top.geometry(f"{lebar}x{tinggi}+{max(x, 0)}+{max(y, 0)}")

        wadah = tk.Frame(top, bg=c["panel"])
        wadah.pack(fill="both", expand=True, padx=2, pady=2)

        atas = tk.Frame(wadah, bg=c["panel"])
        atas.pack(fill="x", padx=24, pady=(16, 0))

        tombol_tutup = tk.Canvas(atas, width=30, height=30, bg=c["panel"],
                                 highlightthickness=0, bd=0, cursor="hand2")
        tombol_tutup.pack(side="right")
        tombol_tutup.create_oval(2, 2, 28, 28, fill=c["panel2"], outline="", tags="lingkaran")
        tombol_tutup.create_line(10, 10, 20, 20, fill=c["muted"], width=2, capstyle="round", tags="silang")
        tombol_tutup.create_line(10, 20, 20, 10, fill=c["muted"], width=2, capstyle="round", tags="silang")

        tombol_tutup.bind("<Enter>", lambda _e: (
            tombol_tutup.itemconfigure("lingkaran", fill=c["hover"]),
            tombol_tutup.itemconfigure("silang", fill=c["white"])
        ))
        tombol_tutup.bind("<Leave>", lambda _e: (
            tombol_tutup.itemconfigure("lingkaran", fill=c["panel2"]),
            tombol_tutup.itemconfigure("silang", fill=c["muted"])
        ))
        tombol_tutup.bind("<Button-1>", lambda _e: self.close())

        self.body = tk.Frame(wadah, bg=c["panel"])
        self.body.pack(fill="both", expand=True, padx=28, pady=(4, 24))

        top.bind("<Escape>", lambda _e: self.close())
        top.deiconify()
        top.update_idletasks()
        try:
            top.wait_visibility()
            top.grab_set()
        except tk.TclError:
            pass
        top.focus_force()

    def close(self):
        if self.closed:
            return
        self.closed = True
        try:
            self.top.grab_release()
            self.top.destroy()
        except tk.TclError:
            pass
        if self.on_close is not None:
            self.on_close()


# Class utama yang mengatur seluruh tampilan dan interaksi PyChallenge.
class ProgrammingChallengeApp:
     # Membuat jendela utama, mengatur ukuran aplikasi,
     # tema, dan komponen awal.
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("PyChallenge | Perbatasan Kosmik")
        lebar = min(1440, self.root.winfo_screenwidth() - 40)
        tinggi = min(900, self.root.winfo_screenheight() - 80)
        self.root.geometry(f"{lebar}x{tinggi}")
        self.root.minsize(min(1060, lebar), min(680, tinggi))

        self.theme = "dark"
        self.colors = dict(DARK)
        self.root.configure(bg=self.colors["background"])
        self.root.bind("<F11>", self.toggle_fullscreen)
        self.root.bind("<Escape>", self.exit_fullscreen)
        self.root.bind("<Control-Return>", self.submit_shortcut)
        self.root.bind("<F5>", self.test_shortcut)
        self.root.bind("<Return>", self.enter_shortcut)
        self.root.bind("<Key>", self.tombol_pilihan)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.engine = None
        self.username = ""
        self.level = "noob"
        self.selected_level = "noob"
        self.current_question = {}
        self.total_questions = 5
        self.question_number = 1

        self.remaining_time = 300
        self.lives = 2
        self.max_lives = 2
        self.score = 0
        self.speed_points = 0
        self.correct_answers = 0
        self.streak = 0
        self.hints_used = 0
        self.jawaban_terakhir = ""
        self.max_streak = 0
        self.waktu_jawab = []
        self.soal_salah = []
        self.result_reason = "menang"
        self.filter_peringkat = "NOOB"
        self.filter_pembahasan = "SEMUA"

        self.question_start_time = 0.0
        self.timer_job = None
        self.transition_job = None
        self.efek_job = None
        self.sorot_menunggu = False
        self.game_active = False
        self.submitting = False
        self.result_saved = False
        self.fullscreen = False

        self.page_name = "login"
        self.last_result = None
        self.dialog_aktif = None
        self.draft_code = None
        self.console_state = None
        self.active_hint_text = None
        self.hint_visible = False

        # Referensi shell permanen agar perpindahan tab tidak berkedip
        self.app_shell = None
        self.sidebar_frame = None
        self.sidebar_pilot_label = None
        self.nav_buttons = {}
        self.page_host = None
        self.active_page = None

        self.hero_canvas = None
        self.dashboard_canvas = None
        self.planet_widgets = {}
        self.mission_info_labels = {}
        self.lb_filter_buttons = {}
        self.lb_count_label = None
        self.lb_tabel = None
        self.lb_scroll_canvas = None
        self.review_filter_buttons = {}
        self.review_list_frame = None
        self.review_items = []
        self.review_anchor = None
        self.result_scroll_canvas = None

        self.scroll_canvases = []
        self.selected_answer = tk.StringVar(value="")

        self.reset_referensi()
        self.show_login_page()

    @property
    def c(self):
        return self.colors

    def run(self):
        self.root.mainloop()

    def reset_referensi(self):
        self.option_buttons = []
        self.answer_editor = None
        self.gutter = None
        self.console = None
        self.hint_container = None
        self.submit_button = None
        self.test_button = None
        self.hint_button = None
        self.reset_button = None
        self.timer_label = None
        self.score_label = None
        self.lives_canvas = None
        self.status_label = None
        self.segment_canvas = None
        self.cursor_label = None
        self.header_frame = None
        self.dashboard_canvas = None
        self.planet_widgets = {}
        self.mission_info_labels = {}
        self.lb_filter_buttons = {}
        self.lb_count_label = None
        self.lb_tabel = None
        self.lb_scroll_canvas = None
        self.review_filter_buttons = {}
        self.review_list_frame = None
        self.review_items = []
        self.review_anchor = None
        self.result_scroll_canvas = None
        self.scroll_canvases = []
        self.line_count = 0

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

    def kuis_siap(self):
        return (self.page_name == "quiz" and self.game_active and not self.submitting
                and self.dialog_aktif is None)

    def submit_shortcut(self, event=None):
        if self.kuis_siap() and self.level != "noob":
            self.submit_answer()
            return "break"
        return None

    def test_shortcut(self, event=None):
        if self.kuis_siap() and self.level != "noob":
            self.test_run_code()
            return "break"
        return None

    def enter_shortcut(self, event=None):
        if not self.kuis_siap() or self.level != "noob":
            return None
        if not self.selected_answer.get().strip():
            self.tampilkan_konsol(
                "Belum ada jawaban\nTekan 1-4 untuk memilih jawaban, lalu Enter.", "gold")
            return "break"
        self.submit_answer()
        return "break"

    def tombol_pilihan(self, event):
        if not self.kuis_siap() or self.level != "noob" or not event.char:
            return None
        peta = {"1": 0, "2": 1, "3": 2, "4": 3, "a": 0, "b": 1, "c": 2, "d": 3}
        indeks = peta.get(event.char.lower())
        if indeks is None or indeks >= len(self.option_buttons):
            return None
        self.pilih_opsi(self.option_buttons[indeks][1])
        return "break"

    def stop_timer(self):
        if self.timer_job is not None:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None

    def stop_transition(self):
        if self.transition_job is not None:
            self.root.after_cancel(self.transition_job)
            self.transition_job = None

    def hentikan_efek(self):
        if self.efek_job is not None:
            self.root.after_cancel(self.efek_job)
            self.efek_job = None

    def aktifkan_roda_mouse(self, kanvas):
        if kanvas not in self.scroll_canvases:
            self.scroll_canvases.append(kanvas)

        def gulir(event):
            if not getattr(event, "delta", 0):
                return
            arah = -1 if event.delta > 0 else 1

            px, py = self.root.winfo_pointerxy()
            target = self.root.winfo_containing(px, py)
            w = target
            while w is not None:
                if isinstance(w, tk.Text) and w is not self.gutter:
                    if w.yview() != (0.0, 1.0):
                        w.yview_scroll(arah * 3, "units")
                        if w is self.answer_editor and self.hidup(self.gutter):
                            self.gutter.yview_moveto(self.answer_editor.yview()[0])
                        return "break"
                w = getattr(w, "master", None)

            for k in reversed(self.scroll_canvases):
                if not self.hidup(k):
                    continue
                kiri = k.winfo_rootx()
                atas = k.winfo_rooty()
                if kiri <= px <= kiri + k.winfo_width() and atas <= py <= atas + k.winfo_height():
                    if k.yview() != (0.0, 1.0):
                        k.yview_scroll(arah * 3, "units")
                        return "break"

        self.root.bind_all("<MouseWheel>", gulir)

    def lepas_roda_mouse(self):
        self.scroll_canvases = []
        self.root.unbind_all("<MouseWheel>")

    def hancurkan_shell(self):
        if self.hidup(self.app_shell):
            self.app_shell.destroy()
        self.app_shell = None
        self.sidebar_frame = None
        self.sidebar_pilot_label = None
        self.nav_buttons = {}
        self.page_host = None
        self.active_page = None

    def clear_screen(self):
        self.hentikan_efek()
        self.lepas_roda_mouse()
        self.hancurkan_shell()
        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Toplevel):
                continue
            widget.destroy()

    def pastikan_shell(self, aktif):
        if not self.hidup(self.app_shell):
            for widget in self.root.winfo_children():
                if isinstance(widget, tk.Toplevel):
                    continue
                widget.destroy()
            self.app_shell = self.frame(self.root, "background")
            self.app_shell.pack(fill="both", expand=True)
            self.buat_sidebar(self.app_shell, aktif)
            self.page_host = self.frame(self.app_shell, "background")
            self.page_host.pack(side="left", fill="both", expand=True)
        else:
            self.perbarui_sidebar(aktif)

    def perbarui_sidebar(self, aktif):
        c = self.c
        if self.hidup(self.sidebar_pilot_label):
            self.sidebar_pilot_label.configure(text=self.username or "Tamu")
        for key, tombol in self.nav_buttons.items():
            if self.hidup(tombol):
                gaya = button_style(c, "navon" if key == aktif else "nav", tombol.cget("bg"))
                tombol.set_style(gaya)

    def mulai_halaman(self, nama, nav_aktif=None):
        self.page_name = nama
        self.game_active = False
        self.submitting = False
        self.stop_timer()
        self.stop_transition()
        self.hentikan_efek()
        self.lepas_roda_mouse()
        self.reset_referensi()

        if nama in ("quiz", "login"):
            self.clear_screen()
            return None

        self.pastikan_shell(nav_aktif or nama)
        return self.frame(self.page_host, "background")

    def tampilkan_halaman_shell(self, new_page):
        if not self.hidup(new_page):
            return
        old_page = self.active_page
        new_page.place(relx=0, rely=0, relwidth=1, relheight=1)
        new_page.tkraise()
        self.root.update_idletasks()
        if self.hidup(old_page) and old_page is not new_page:
            old_page.destroy()
        self.active_page = new_page

    def hidup(self, widget):
        return widget is not None and widget.winfo_exists()

    def buat_scrollbar(self, parent, command, latar, width=12):
        c = self.c
        garis = mix(latar, c["border"], 0.9)
        thumb = mix(c["purple"], c["blue"], 0.35) if self.theme == "dark" else c["purple"]
        hover = c["blue"] if self.theme == "dark" else mix(c["purple"], "#000000", 0.15)
        return MiniScrollbar(parent, command, latar, thumb, hover, line=garis, width=width)

    def buat_area_scroll(self, parent, warna=None, padx=0, pady=0):
        latar = self.c.get(warna, warna) if warna else parent.cget("bg")
        wadah = tk.Frame(parent, bg=latar)
        wadah.grid_rowconfigure(0, weight=1)
        wadah.grid_columnconfigure(0, weight=1)

        kanvas = tk.Canvas(wadah, bg=latar, highlightthickness=0, bd=0)
        kanvas.grid(row=0, column=0, sticky="nsew")

        bar = self.buat_scrollbar(wadah, kanvas.yview, latar, width=12)
        bar.grid(row=0, column=1, sticky="ns", padx=(4, 6), pady=6)
        kanvas.configure(yscrollcommand=bar.set)

        isi = tk.Frame(kanvas, bg=latar)
        jendela = kanvas.create_window(0, 0, window=isi, anchor="nw")

        def segarkan_scroll(_event=None):
            if self.hidup(kanvas):
                kanvas.configure(scrollregion=kanvas.bbox("all"))

        isi.bind("<Configure>", segarkan_scroll)
        kanvas.bind("<Configure>", lambda e: self.hidup(kanvas) and (
            kanvas.itemconfigure(jendela, width=max(1, e.width)),
            segarkan_scroll()
        ))
        self.root.after_idle(segarkan_scroll)
        self.aktifkan_roda_mouse(kanvas)

        if padx or pady:
            konten = tk.Frame(isi, bg=latar)
            konten.pack(fill="both", expand=True, padx=padx, pady=pady)
            return wadah, konten, kanvas
        return wadah, isi, kanvas

    # ------------------------------------------------------------------ tema

    def ganti_tema(self):
        if self.submitting:
            return
        if self.page_name == "quiz":
            self.simpan_draft()
        self.theme = "light" if self.theme == "dark" else "dark"
        self.colors.clear()
        self.colors.update(LIGHT if self.theme == "light" else DARK)
        self.root.configure(bg=self.c["background"])
        self.hancurkan_shell()
        nama = self.page_name
        if nama == "login":
            self.show_login_page()
        elif nama == "quiz":
            self.show_quiz_page()
            if self.game_active and self.timer_job is None:
                self.schedule_timer()
        elif nama == "result" and self.last_result is not None:
            self.show_result_page(*self.last_result)
        else:
            halaman = {
                "dashboard": self.show_dashboard,
                "leaderboard": self.show_leaderboard,
                "achievement": self.show_achievement,
                "about": self.show_about,
            }.get(nama, self.show_dashboard)
            halaman()

    def simpan_draft(self):
        if self.hidup(self.answer_editor):
            self.draft_code = self.answer_editor.get("1.0", "end-1c")

    def theme_switch(self, parent):
        c = self.c
        latar = parent.cget("bg")
        terang = self.theme == "light"
        baris = tk.Frame(parent, bg=latar)
        kanvas = tk.Canvas(baris, width=46, height=26, bg=latar, highlightthickness=0,
                           bd=0, cursor="hand2")
        kanvas.pack(side="left")
        rounded_shape(kanvas, 1, 1, 45, 25, 12, fill=c["panel2"], outline=c["border"])
        kx = 33 if terang else 13
        kanvas.create_oval(kx - 8, 5, kx + 8, 21, fill=c["gold"] if terang else c["blue"], outline="")
        teks = tk.Label(baris, text="Mode terang" if terang else "Mode gelap",
                        bg=latar, fg=c["muted"], font=(FONT, 9), cursor="hand2")
        teks.pack(side="left", padx=(10, 0))
        for widget in (kanvas, teks):
            widget.bind("<Button-1>", lambda _e: self.ganti_tema())
        return baris

    # ------------------------------------------------------------ primitif ui

    def frame(self, parent, warna=None, **kwargs):
        latar = self.c.get(warna, warna) if warna else parent.cget("bg")
        return tk.Frame(parent, bg=latar, **kwargs)

    def label(self, parent, text, size=10, color="white", weight="normal", **kwargs):
        opsi = {
            "bg": parent.cget("bg"),
            "fg": self.c.get(color, color),
            "font": (FONT, size, weight),
        }
        opsi.update(kwargs)
        return tk.Label(parent, text=text, **opsi)

    def button(self, parent, teks, perintah, kind="secondary", style=None, **kwargs):
        gaya = style or button_style(self.c, kind, parent.cget("bg"))
        glow = kwargs.pop("glow", kind == "primary")
        return CosmicButton(parent, teks, perintah, gaya, glow=glow, **kwargs)

    def rounded_panel(self, parent, warna=None, radius=24, tinggi=None, lebar=None,
                      border=None, inset=None):
        isi_warna = self.c.get(warna, warna) if warna else self.c["panel"]
        garis = self.c.get(border, border) if border else self.c["border"]
        latar = parent.cget("bg")
        pembungkus = tk.Frame(parent, bg=latar)
        kanvas = tk.Canvas(pembungkus, bg=latar, highlightthickness=0, bd=0)
        if tinggi is not None:
            kanvas.configure(height=tinggi)
        if lebar is not None:
            kanvas.configure(width=lebar)
        kanvas.pack(fill="both", expand=True)
        isi = tk.Frame(kanvas, bg=isi_warna)
        jendela = kanvas.create_window(0, 0, window=isi, anchor="nw")
        pad = inset if inset is not None else max(10, radius // 2 + 2)
        state = {"isi": isi_warna, "garis": garis}

        def gambar_panel(w, h):
            if w <= 2 or h <= 2 or not kanvas.winfo_exists():
                return
            kanvas.delete("bentuk")
            rounded_shape(kanvas, 1, 1, w - 2, h - 2, radius,
                          fill=state["isi"], outline=state["garis"], width=1, tags="bentuk")
            kanvas.tag_lower("bentuk")
            kanvas.coords(jendela, pad, pad)
            kanvas.itemconfigure(jendela, width=max(1, w - pad * 2))
            if tinggi is not None:
                kanvas.itemconfigure(jendela, height=max(1, h - pad * 2))

        def sesuaikan(event):
            if tinggi is None:
                target_h = max(36, isi.winfo_reqheight() + pad * 2)
                if abs(event.height - target_h) > 1:
                    kanvas.configure(height=target_h)
                gambar_panel(event.width, target_h)
            else:
                gambar_panel(event.width, event.height)

        def sesuaikan_isi(_event=None):
            if tinggi is None and kanvas.winfo_exists():
                target_h = max(36, isi.winfo_reqheight() + pad * 2)
                w = kanvas.winfo_width()
                if abs(kanvas.winfo_height() - target_h) > 1:
                    kanvas.configure(height=target_h)
                if w > 2:
                    gambar_panel(w, target_h)

        def ubah_warna(warna_baru, border_baru):
            state["isi"] = self.c.get(warna_baru, warna_baru)
            state["garis"] = self.c.get(border_baru, border_baru)
            isi.configure(bg=state["isi"])
            w = kanvas.winfo_width()
            h = kanvas.winfo_height()
            if w > 2 and h > 2:
                gambar_panel(w, h)

        kanvas.bind("<Configure>", sesuaikan)
        if tinggi is None:
            isi.bind("<Configure>", sesuaikan_isi)
        pembungkus.ubah_warna = ubah_warna
        return pembungkus, isi

    def rounded_field(self, parent, variabel, tinggi=46):
        c = self.c
        latar = parent.cget("bg")
        kanvas = tk.Canvas(parent, height=tinggi, bg=latar, highlightthickness=0, bd=0)
        entry = tk.Entry(
            kanvas, textvariable=variabel, bg=c["panel3"], fg=c["white"],
            insertbackground=c["blue"], font=(FONT, 12), relief="flat", bd=0,
            highlightthickness=0
        )
        jendela = kanvas.create_window(18, tinggi / 2, window=entry, anchor="w")
        status = {"fokus": False, "lebar": 300}

        def gambar():
            kanvas.delete("bentuk")
            rounded_shape(kanvas, 1, 1, status["lebar"] - 2, tinggi - 2, tinggi / 2,
                          fill=c["panel3"],
                          outline=c["blue"] if status["fokus"] else c["border"],
                          width=2 if status["fokus"] else 1, tags="bentuk")
            kanvas.tag_lower("bentuk")

        def sesuaikan(event):
            status["lebar"] = event.width
            kanvas.itemconfigure(jendela, width=max(10, event.width - 36))
            gambar()

        def fokus(nilai):
            status["fokus"] = nilai
            gambar()

        kanvas.bind("<Configure>", sesuaikan)
        entry.bind("<FocusIn>", lambda _e: fokus(True))
        entry.bind("<FocusOut>", lambda _e: fokus(False))
        return kanvas, entry

    def code_block(self, parent, teks, warna="white", size=10):
        c = self.c
        latar = parent.cget("bg")
        isi_teks = str(teks) if str(teks).strip() else " "
        kanvas = tk.Canvas(parent, bg=latar, highlightthickness=0, bd=0, height=38)
        item = kanvas.create_text(14, 11, text=isi_teks, anchor="nw",
                                  fill=c.get(warna, warna), font=(MONO, size), width=260)
        kotak = kanvas.bbox(item)
        tinggi = max(36, (kotak[3] - kotak[1]) + 22) if kotak else 36
        kanvas.configure(height=tinggi)

        def gambar(event):
            w = max(40, event.width)
            kanvas.itemconfigure(item, width=max(80, w - 28))
            b = kanvas.bbox(item)
            target_h = max(36, (b[3] - b[1]) + 22) if b else 36
            if abs(event.height - target_h) > 2:
                kanvas.configure(height=target_h)
            h = max(target_h, event.height)
            kanvas.delete("bentuk")
            rounded_shape(kanvas, 1, 1, w - 2, h - 2, 14,
                          fill=c["panel3"], outline=c["border"], tags="bentuk")
            kanvas.tag_lower("bentuk")

        kanvas.bind("<Configure>", gambar)
        return kanvas

    def bungkus_teks(self, pemilik, label, margin=8):
        pemilik.bind(
            "<Configure>",
            lambda e: label.configure(wraplength=max(120, e.width - margin)),
            add="+"
        )

    def logo(self, parent, ukuran=40):
        c = self.c
        latar = parent.cget("bg")
        kanvas = tk.Canvas(parent, width=ukuran, height=ukuran, bg=latar,
                           highlightthickness=0, bd=0)
        s = ukuran / 40
        kanvas.create_oval(10 * s, 10 * s, 30 * s, 30 * s, fill=c["purple"], outline="")
        kanvas.create_oval(14 * s, 13 * s, 22 * s, 21 * s,
                           fill=mix(c["purple"], "#FFFFFF", 0.35), outline="")
        kanvas.create_arc(2 * s, 14 * s, 38 * s, 28 * s, start=200, extent=140,
                          style="arc", outline=c["blue"], width=2)
        kanvas.create_oval(32 * s, 12 * s, 37 * s, 17 * s, fill=c["gold"], outline="")
        return kanvas

    # ------------------------------------------------------------ login awal

    def show_login_page(self):
        self.mulai_halaman("login")
        c = self.c

        luar = self.frame(self.root, "background")
        luar.pack(fill="both", expand=True)

        atas = self.frame(luar)
        atas.pack(fill="x", padx=28, pady=(20, 0))
        self.theme_switch(atas).pack(side="right")

        tengah = self.frame(luar)
        tengah.place(relx=0.5, rely=0.48, anchor="center")

        panel_o, kartu = self.rounded_panel(
            tengah, "panel", radius=28, tinggi=380, lebar=470, border="blue", inset=28
        )
        panel_o.pack()

        merek = self.frame(kartu)
        merek.pack(fill="x", pady=(0, 16))
        self.logo(merek, 44).pack(side="left", padx=(0, 12))
        teks_merek = self.frame(merek)
        teks_merek.pack(side="left")
        self.label(teks_merek, "PyChallenge", 17, "white", "bold").pack(anchor="w")
        self.label(teks_merek, "PERBATASAN KOSMIK", 8, "blue", "bold").pack(anchor="w")

        self.label(kartu, "Masuk sebagai Pilot", 20, "white", "bold").pack(anchor="w")
        self.label(
            kartu,
            "Masukkan username satu kali di awal untuk memulai misi dan menyimpan skor ke papan peringkat.",
            10, "muted", justify="left", anchor="w", wraplength=405
        ).pack(fill="x", pady=(6, 18))

        self.label(kartu, "Username pilot", 9, "muted", "bold").pack(anchor="w")
        nama_var = tk.StringVar(value=self.username)
        kolom, entry = self.rounded_field(kartu, nama_var, tinggi=46)
        kolom.pack(fill="x", pady=(6, 0))
        galat = self.label(kartu, " ", 9, "red", "bold")
        galat.pack(anchor="w", pady=(6, 10))

        def proses_masuk(_event=None):
            nama = nama_var.get().strip()
            if not nama:
                galat.configure(text="Username tidak boleh kosong.")
                entry.focus_set()
                return
            if len(nama) > 20:
                galat.configure(text="Username maksimal 20 karakter.")
                entry.focus_set()
                return
            self.username = nama
            self.show_dashboard()

        self.button(
            kartu, "Masuk ke Dashboard  →", proses_masuk,
            "primary", height=46, stretch=True
        ).pack(side="bottom", fill="x")

        entry.bind("<Return>", proses_masuk)
        if self.username:
            entry.select_range(0, "end")
        self.root.after(60, entry.focus_set)

    # --------------------------------------------------------------- dialog

    def buka_dialog(self, lebar, tinggi, aksen=None, on_close=None):
        if self.dialog_aktif is not None:
            self.dialog_aktif.close()

        def selesai():
            self.dialog_aktif = None
            if on_close is not None:
                on_close()

        dialog = CosmicDialog(self, lebar, tinggi, aksen, selesai)
        self.dialog_aktif = dialog
        return dialog

    def show_notice(self, judul, pesan, warna="red", tombol="Mengerti"):
        dialog = self.buka_dialog(440, 270, self.c[warna])
        body = dialog.body
        self.label(body, judul, 15, warna, "bold").pack(anchor="w")
        teks = self.label(body, pesan, 10, "white", justify="left", anchor="w",
                          wraplength=360)
        teks.pack(fill="x", pady=(10, 0))
        self.bungkus_teks(body, teks)
        self.button(body, tombol, dialog.close, "primary", padx=28).pack(side="bottom", anchor="e")

    def confirm_exit(self):
        if self.dialog_aktif is not None:
            return
        dialog = self.buka_dialog(460, 280, self.c["red"])
        body = dialog.body
        self.label(body, "Tinggalkan misi?", 16, "white", "bold").pack(anchor="w")
        teks = self.label(
            body,
            "Misi yang sedang berjalan akan dihentikan dan hasilnya tidak disimpan ke papan peringkat.",
            10, "muted", justify="left", anchor="w", wraplength=380
        )
        teks.pack(fill="x", pady=(10, 0))
        self.bungkus_teks(body, teks)
        baris = self.frame(body)
        baris.pack(side="bottom", fill="x")

        def keluar():
            dialog.close()
            self.game_active = False
            self.stop_timer()
            self.stop_transition()
            self.show_dashboard()

        self.button(baris, "Keluar misi", keluar, "danger", padx=24).pack(side="right")
        self.button(baris, "Tetap bermain", dialog.close, "secondary", padx=22).pack(
            side="right", padx=(0, 10))

    def show_start_dialog(self):
        if self.dialog_aktif is not None:
            return
        if not self.username.strip():
            self.show_login_page()
            return

        c = self.c
        dialog = self.buka_dialog(480, 470)
        body = dialog.body
        self.label(body, "INISIASI MISI", 9, "gold", "bold").pack(anchor="w")
        self.label(body, "Pilih planet tujuan", 20, "white", "bold").pack(anchor="w", pady=(4, 12))

        info_pilot = self.frame(body)
        info_pilot.pack(fill="x", pady=(0, 14))
        self.label(info_pilot, "Pilot aktif:", 9, "muted").pack(side="left")
        self.label(info_pilot, self.username, 10, "blue", "bold").pack(side="left", padx=(6, 0))

        self.label(body, "Tujuan misi", 9, "muted", "bold").pack(anchor="w", pady=(0, 6))
        level_var = tk.StringVar(value=self.selected_level)
        gambar_baris = []

        def segarkan():
            for fungsi in gambar_baris:
                fungsi()

        for key, planet, tingkat, _deskripsi, warna_key, gaya in LEVELS:
            baris = tk.Canvas(body, height=58, bg=body.cget("bg"), highlightthickness=0,
                              bd=0, cursor="hand2")
            baris.pack(fill="x", pady=4)

            def gambar(b=baris, k=key, p=planet, t=tingkat, wk=warna_key, g=gaya):
                b.delete("all")
                w = b.winfo_width()
                if w <= 1:
                    w = 420
                aktif = level_var.get() == k
                warna = c[wk]
                dasar = c["panel2"] if aktif else c["panel3"]
                rounded_shape(b, 1, 1, w - 2, 56, 18, fill=dasar,
                              outline=warna if aktif else c["border"],
                              width=2 if aktif else 1)
                draw_planet_icon(b, 34, 29, 14, warna, dasar, g)
                b.create_text(66, 22, text=p, anchor="w", fill=c["white"],
                              font=(FONT, 11, "bold"))
                b.create_text(66, 40, text=t, anchor="w", fill=c["muted"], font=(FONT, 9))
                if aktif:
                    b.create_oval(w - 36, 20, w - 20, 36, fill=warna, outline="")
                    b.create_oval(w - 31, 25, w - 25, 31, fill=dasar, outline="")

            baris.bind("<Configure>", lambda _e, f=gambar: f())
            baris.bind("<Button-1>", lambda _e, k=key: (level_var.set(k), segarkan()))
            gambar_baris.append(gambar)

        def luncurkan(_event=None):
            self.level = level_var.get()
            self.selected_level = self.level
            dialog.close()
            self.start_game()

        self.button(body, "Mulai misi  →", luncurkan, "primary", height=46, stretch=True).pack(
            side="bottom", fill="x")
        dialog.top.bind("<Return>", luncurkan)

    # ---------------------------------------------------------------- sidebar

    def buat_sidebar(self, parent, aktif):
        c = self.c
        sidebar = tk.Frame(parent, bg=c["sidebar"], width=240)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        self.sidebar_frame = sidebar
        tk.Frame(parent, bg=c["border"], width=1).pack(side="left", fill="y")

        kartu_o, kartu = self.rounded_panel(sidebar, "panel", radius=20, tinggi=88, inset=12)
        kartu_o.pack(side="bottom", fill="x", padx=14, pady=(10, 16))
        self.label(kartu, "Pilot", 8, "muted", "bold").pack(anchor="w")
        self.sidebar_pilot_label = self.label(kartu, self.username or "Tamu", 11, "white", "bold")
        self.sidebar_pilot_label.pack(anchor="w", pady=(2, 4))
        status = self.frame(kartu)
        status.pack(anchor="w")
        titik = tk.Canvas(status, width=10, height=10, bg=kartu.cget("bg"),
                          highlightthickness=0, bd=0)
        titik.pack(side="left")
        titik.create_oval(1, 1, 9, 9, fill=c["green"], outline="")
        self.label(status, "Sistem aktif", 9, "green").pack(side="left", padx=(5, 0))

        self.theme_switch(sidebar).pack(side="bottom", anchor="w", padx=22, pady=(0, 6))

        merek = self.frame(sidebar)
        merek.pack(fill="x", padx=20, pady=(26, 26))
        self.logo(merek, 40).pack(side="left", padx=(0, 10))
        teks = self.frame(merek)
        teks.pack(side="left")
        self.label(teks, "PyChallenge", 15, "white", "bold").pack(anchor="w")
        self.label(teks, "Perbatasan Kosmik", 8, "blue").pack(anchor="w")

        self.label(sidebar, "MENU", 8, "muted", "bold").pack(anchor="w", padx=24, pady=(0, 8))
        self.nav_buttons = {}
        navigasi = (
            ("dashboard", "Dashboard", self.show_dashboard),
            ("misi", "Mulai misi", self.show_start_dialog),
            ("leaderboard", "Papan peringkat", self.show_leaderboard),
            ("achievement", "Pencapaian", self.show_achievement),
            ("about", "Tentang", self.show_about),
        )
        for key, judul, perintah in navigasi:
            gaya = button_style(c, "navon" if key == aktif else "nav", sidebar.cget("bg"))
            btn = self.button(sidebar, judul, perintah, style=gaya, height=42, size=10,
                              stretch=True, align="w", icon=key)
            btn.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[key] = btn
        return sidebar

    # ------------------------------------------------------------------- hero

    def maskar_sudut(self, kanvas, lebar, tinggi, r, warna):
        langkah = 14
        sudut = [(0, 0, 1, 1), (lebar, 0, -1, 1), (lebar, tinggi, -1, -1), (0, tinggi, 1, -1)]
        for ox, oy, sx, sy in sudut:
            titik = [ox, oy, ox + sx * r, oy]
            for t in range(langkah + 1):
                x = r * (1 - t / langkah)
                y = r - max(r * r - (x - r) ** 2, 0) ** 0.5
                titik.extend([ox + sx * x, oy + sy * y])
            kanvas.create_polygon(titik, fill=warna, outline="", tags="maskar")

    def gambar_bintang(self, kanvas, lebar, tinggi, jumlah=90):
        d = DARK
        for indeks in range(jumlah):
            x = (indeks * 137 + 29) % max(1, lebar)
            y = (indeks * 83 + 17) % max(1, tinggi)
            radius = 1 if indeks % 4 else 2
            warna = [d["blue"], d["white"], d["muted"]][indeks % 3]
            kanvas.create_oval(x - radius, y - radius, x + radius, y + radius,
                               fill=mix("#10182C", warna, 0.8), outline="")

    def tombol_kanvas(self, kanvas, x, y, lebar, tinggi, teks, perintah, tag):
        d = DARK
        for grow, alpha in ((6, 0.10), (4, 0.18), (2, 0.32)):
            rounded_shape(kanvas, x - grow, y - grow, x + lebar + grow, y + tinggi + grow,
                          tinggi / 2 + grow, fill=mix("#10182C", d["purple"], alpha),
                          outline="", tags=tag)
        rounded_shape(kanvas, x, y, x + lebar, y + tinggi, tinggi / 2, fill=d["purple"],
                      outline="", tags=(tag, tag + "_isi"))
        kanvas.create_text(x + lebar / 2, y + tinggi / 2, text=teks, fill="#FFFFFF",
                           font=(FONT, 10, "bold"), tags=tag)

        def masuk(_e):
            kanvas.itemconfigure(tag + "_isi", fill=mix(d["purple"], "#FFFFFF", 0.16))
            kanvas.configure(cursor="hand2")

        def keluar(_e):
            kanvas.itemconfigure(tag + "_isi", fill=d["purple"])
            kanvas.configure(cursor="")

        kanvas.tag_bind(tag, "<Enter>", masuk)
        kanvas.tag_bind(tag, "<Leave>", keluar)
        kanvas.tag_bind(tag, "<Button-1>", lambda _e: perintah())

    def gambar_hero(self, event=None):
        kanvas = self.hero_canvas
        if not self.hidup(kanvas):
            return
        d = DARK
        lebar = max(kanvas.winfo_width(), 700)
        tinggi = max(kanvas.winfo_height(), 228)
        kanvas.delete("all")
        rounded_shape(kanvas, 0, 0, lebar, tinggi, 18, fill="#10182C", outline="")
        self.gambar_bintang(kanvas, lebar, tinggi, 100)

        kanvas.create_oval(lebar * 0.56, tinggi * 0.10, lebar * 1.05, tinggi * 1.28,
                           fill="#172B55", outline="")
        kanvas.create_oval(lebar * 0.61, tinggi * 0.19, lebar * 1.00, tinggi * 1.16,
                           fill="#263A72", outline="")
        kanvas.create_oval(lebar * 0.67, tinggi * 0.27, lebar * 0.94, tinggi * 0.93,
                           fill="#394D94", outline="")
        kanvas.create_oval(lebar * 0.70, tinggi * 0.28, lebar * 0.81, tinggi * 0.49,
                           fill="#5364A8", outline="")
        kanvas.create_oval(lebar * 0.57, tinggi * 0.42, lebar * 1.02, tinggi * 0.76,
                           outline=d["purple"], width=3)
        kanvas.create_oval(lebar * 0.54, tinggi * 0.38, lebar * 1.05, tinggi * 0.80,
                           outline=d["blue"], width=1)
        kanvas.create_oval(lebar * 0.06, tinggi * 0.80, lebar * 0.25, tinggi * 1.22,
                           fill="#202B57", outline="")

        kanvas.create_text(38, 32, text="MISI BARU TERSEDIA", fill=d["gold"],
                           font=(FONT, 9, "bold"), anchor="w")
        kanvas.create_text(38, 68, text="Jelajahi semesta", fill=d["white"],
                           font=(FONT, 25, "bold"), anchor="w")
        kanvas.create_text(38, 102, text="Python", fill=d["blue"],
                           font=(FONT, 25, "bold"), anchor="w")
        kanvas.create_text(40, 138, text="Racik kode, taklukkan tantangan, dan jelajahi galaksi pemrograman.",
                           fill=d["muted"], font=(FONT, 10), anchor="w")
        kanvas.create_text(40, 158, text="Buktikan kemampuanmu dan jadilah penjelajah kode terbaik.",
                           fill=d["muted"], font=(FONT, 10), anchor="w")
        self.tombol_kanvas(kanvas, 38, 178, 190, 40, "Mulai misi  →",
                           self.show_start_dialog, "tombol_mulai")
        self.maskar_sudut(kanvas, lebar, tinggi, 18, self.c["panel"])

    # -------------------------------------------------------------- dashboard

    # Menampilkan halaman dashboard sebagai halaman utama aplikasi.
    def show_dashboard(self, scroll_pos=0.0):
        halaman = self.mulai_halaman("dashboard")
        c = self.c

        scroll_wrap, isi, kanvas = self.buat_area_scroll(
            halaman, "background", padx=28, pady=(22, 24)
        )
        scroll_wrap.pack(fill="both", expand=True)
        self.dashboard_canvas = kanvas

        atas = self.frame(isi)
        atas.pack(fill="x", pady=(0, 14))
        judul = self.frame(atas)
        judul.pack(side="left")
        self.label(judul, "Pusat misi", 9, "muted", "bold").pack(anchor="w")
        sapaan = f"Selamat datang, {self.username}" if self.username else "Selamat datang, penjelajah"
        self.label(judul, sapaan, 21, "white", "bold").pack(anchor="w", pady=(2, 0))
        self.button(atas, "Layar penuh", self.toggle_fullscreen, "ghost", height=34,
                    size=9).pack(side="right")
        self.button(atas, "Ganti pilot", self.show_login_page, "secondary", height=34,
                    size=9, padx=14).pack(side="right", padx=(0, 8))

        hero_o, hero = self.rounded_panel(isi, "panel", radius=24, tinggi=248, inset=6)
        hero_o.pack(fill="x", pady=(0, 16))
        self.hero_canvas = tk.Canvas(hero, height=234, bg=c["panel"], highlightthickness=0, bd=0)
        self.hero_canvas.pack(fill="both", expand=True)
        self.hero_canvas.bind("<Configure>", self.gambar_hero)

        kepala = self.frame(isi)
        kepala.pack(fill="x", pady=(0, 8))
        self.label(kepala, "Pilih tujuanmu", 11, "white", "bold").pack(side="left")
        self.label(kepala, "Tiga planet, tiga tingkat tantangan", 9, "muted").pack(side="right")

        planet = self.frame(isi)
        planet.pack(fill="x", pady=(0, 14))
        for kolom in range(3):
            planet.grid_columnconfigure(kolom, weight=1, uniform="planet")
        for kolom, data in enumerate(LEVELS):
            self.create_planet_card(planet, kolom, data)

        bawah = self.frame(isi)
        bawah.pack(fill="x", pady=(0, 6))
        bawah.grid_columnconfigure(0, weight=1)
        bawah.grid_columnconfigure(1, weight=0)
        self.create_mission_info(bawah)
        self.create_player_status(bawah)

        self.tampilkan_halaman_shell(halaman)
        if scroll_pos > 0:
            self.root.after_idle(
                lambda: self.hidup(kanvas) and kanvas.yview_moveto(scroll_pos)
            )

    def create_planet_card(self, parent, kolom, data):
        level, planet, tingkat, deskripsi, warna_key, gaya = data
        c = self.c
        warna = c[warna_key]
        terpilih = self.selected_level == level
        latar = c["panel2"] if terpilih else c["panel"]
        luar, kartu = self.rounded_panel(
            parent, latar, radius=22, tinggi=172,
            border=warna if terpilih else c["border"], inset=14
        )
        luar.grid(row=0, column=kolom, sticky="nsew", padx=(0, 12 if kolom < 2 else 0))

        atas = self.frame(kartu)
        atas.pack(fill="x")
        ikon = tk.Canvas(atas, width=58, height=48, bg=latar, highlightthickness=0, bd=0)
        ikon.pack(side="left")
        draw_planet_icon(ikon, 29, 24, 17, warna, latar, gaya)
        nama = self.frame(atas)
        nama.pack(side="left", padx=(8, 0))
        lbl_planet = self.label(nama, planet.upper(), 8, warna, "bold")
        lbl_planet.pack(anchor="w")
        lbl_level = self.label(nama, level.upper(), 16, "white", "bold")
        lbl_level.pack(anchor="w")
        lbl_tingkat = self.label(atas, tingkat, 8, warna, "bold")
        lbl_tingkat.pack(side="right", anchor="n")

        teks = self.label(kartu, deskripsi, 9, "muted", justify="left", anchor="w", wraplength=240)
        teks.pack(fill="x", pady=(8, 0))
        self.bungkus_teks(kartu, teks)

        if terpilih:
            gaya_tombol = {"fill": warna, "fg": "#080B18", "hover": mix(warna, "#FFFFFF", 0.2),
                           "ring": None, "glow": warna, "off": warna, "off_fg": "#080B18"}
            teks_tombol = "Dipilih"
        else:
            gaya_tombol = button_style(c, "ghost", latar)
            gaya_tombol["fg"] = warna
            teks_tombol = "Pilih planet  →"
        tombol = self.button(kartu, teks_tombol, lambda v=level: self.select_level(v),
                             style=gaya_tombol, height=32, size=9, padx=16)
        tombol.pack(side="bottom", anchor="w")

        self.planet_widgets[level] = {
            "luar": luar, "kartu": kartu, "atas": atas, "ikon": ikon,
            "nama": nama, "lbl_planet": lbl_planet, "lbl_level": lbl_level,
            "lbl_tingkat": lbl_tingkat, "teks": teks, "tombol": tombol,
            "warna": warna, "gaya": gaya
        }

        for widget in (luar, kartu, ikon, nama, atas, lbl_planet, lbl_level, lbl_tingkat, teks):
            widget.bind("<Button-1>", lambda _e, v=level: self.select_level(v))

    def select_level(self, level):
        if self.selected_level == level:
            return
        self.selected_level = level
        c = self.c

        # Perbarui tampilan 3 kartu planet secara in-place tanpa membangun ulang halaman
        for lvl, info in self.planet_widgets.items():
            terpilih = (lvl == level)
            warna = info["warna"]
            latar = c["panel2"] if terpilih else c["panel"]
            info["luar"].ubah_warna(latar, warna if terpilih else c["border"])
            for frame_item in (info["kartu"], info["atas"], info["nama"],
                               info["lbl_planet"], info["lbl_level"],
                               info["lbl_tingkat"], info["teks"]):
                frame_item.configure(bg=latar)
            ikon = info["ikon"]
            ikon.configure(bg=latar)
            ikon.delete("all")
            draw_planet_icon(ikon, 29, 24, 17, warna, latar, info["gaya"])

            tombol = info["tombol"]
            tombol.configure(bg=latar)
            tombol._backdrop = latar
            if terpilih:
                gaya_tombol = {"fill": warna, "fg": "#080B18", "hover": mix(warna, "#FFFFFF", 0.2),
                               "ring": None, "glow": warna, "off": warna, "off_fg": "#080B18"}
                tombol.set_style(gaya_tombol)
                tombol.set_text("Dipilih")
            else:
                gaya_tombol = button_style(c, "ghost", latar)
                gaya_tombol["fg"] = warna
                tombol.set_style(gaya_tombol)
                tombol.set_text("Pilih planet  →")

        # Perbarui parameter misi secara in-place
        cfg = INFO_LEVEL.get(level, INFO_LEVEL["noob"])
        if "badge" in self.mission_info_labels:
            self.mission_info_labels["badge"].configure(text=level.upper())
        nilai_baru = {
            "Skor dasar per soal": f"+{cfg['skor']} poin",
            "Jawaban benar": f"+{cfg['bonus_waktu']} detik",
            "Bonus tanpa petunjuk": f"+{cfg['bonus_akurasi']} poin / soal",
            "Petunjuk per misi": f"{HINT_LIMIT}x (-{cfg['penalti_hint']} detik)",
            "Kombo 3x benar": f"+{cfg['kombo_poin']} poin & +{cfg['kombo_waktu']} dtk",
            "Bonus nyawa utuh": f"+{cfg['nyawa_utuh']} poin di akhir",
        }
        for kunci, teks_nilai in nilai_baru.items():
            if kunci in self.mission_info_labels:
                self.mission_info_labels[kunci].configure(text=teks_nilai)

    def load_leaderboard(self):
        return QuizEngine().get_leaderboard(limit=0)

    def total_skor_pemain(self, data):
        return data.get("score", data.get("skor_dasar", 0) + data.get("speed_points", 0))

    def create_mission_info(self, parent):
        cfg = INFO_LEVEL.get(self.selected_level, INFO_LEVEL["noob"])
        luar, panel = self.rounded_panel(parent, "panel", radius=22, tinggi=196, inset=14)
        luar.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        kepala = self.frame(panel)
        kepala.pack(fill="x", pady=(0, 8))
        self.label(kepala, "Parameter misi", 10, "blue", "bold").pack(side="left")
        badge = self.label(kepala, self.selected_level.upper(), 8, "gold", "bold")
        badge.pack(side="right")
        self.mission_info_labels["badge"] = badge

        info = (
            ("Jumlah soal & durasi", "5 soal  ·  05:00"),
            ("Skor dasar per soal", f"+{cfg['skor']} poin"),
            ("Jawaban benar", f"+{cfg['bonus_waktu']} detik"),
            ("Bonus tanpa petunjuk", f"+{cfg['bonus_akurasi']} poin / soal"),
            ("Nyawa & salah jawab", "2 nyawa  ·  -1 nyawa"),
            ("Petunjuk per misi", f"{HINT_LIMIT}x (-{cfg['penalti_hint']} detik)"),
            ("Kombo 3x benar", f"+{cfg['kombo_poin']} poin & +{cfg['kombo_waktu']} dtk"),
            ("Bonus nyawa utuh", f"+{cfg['nyawa_utuh']} poin di akhir"),
        )
        grid = self.frame(panel)
        grid.pack(fill="x")
        grid.grid_columnconfigure(0, weight=1, uniform="info")
        grid.grid_columnconfigure(1, weight=1, uniform="info")
        for i, (judul, nilai) in enumerate(info):
            baris, kolom = divmod(i, 2)
            sel = self.frame(grid)
            sel.grid(row=baris, column=kolom, sticky="ew",
                     padx=(0 if kolom == 0 else 14, 14 if kolom == 0 else 0), pady=4)
            self.label(sel, judul, 9, "muted").pack(side="left")
            if judul in ("Jawaban benar", "Kombo 3x benar", "Bonus tanpa petunjuk", "Bonus nyawa utuh"):
                warna = "green"
            elif judul == "Nyawa & salah jawab":
                warna = "red"
            elif judul == "Skor dasar per soal":
                warna = "gold"
            else:
                warna = "white"
            lbl_val = self.label(sel, nilai, 9, warna, "bold")
            lbl_val.pack(side="right")
            self.mission_info_labels[judul] = lbl_val

    def create_player_status(self, parent):
        luar, panel = self.rounded_panel(parent, "panel", radius=22, tinggi=196, lebar=300, inset=14)
        luar.grid(row=0, column=1, sticky="ns")
        self.label(panel, "Profil pilot", 10, "blue", "bold").pack(anchor="w", pady=(0, 8))

        entries = self.load_leaderboard()
        nama_key = self.username.strip().casefold()
        milik_pemain = [
            item for item in entries
            if nama_key and str(item.get("username", "")).strip().casefold() == nama_key
        ]
        misi_tuntas = [
            item for item in milik_pemain
            if str(item.get("status_misi", "SELESAI")).upper() == "SELESAI"
        ]
        total_skor = sum(self.total_skor_pemain(item) for item in milik_pemain)
        peringkat = "-"
        if milik_pemain:
            skor_terbaik = max(self.total_skor_pemain(item) for item in milik_pemain)
            for nomor, item in enumerate(entries, start=1):
                if (str(item.get("username", "")).strip().casefold() == nama_key
                        and self.total_skor_pemain(item) == skor_terbaik):
                    peringkat = f"#{nomor}"
                    break
        profil = (
            ("Nama pengguna", self.username or "Tamu"),
            ("Peringkat", peringkat),
            ("Total skor", str(total_skor)),
            ("Misi tuntas", str(len(misi_tuntas))),
        )
        for judul, nilai in profil:
            baris = self.frame(panel)
            baris.pack(fill="x", pady=5)
            self.label(baris, judul, 9, "muted").pack(side="left")
            self.label(baris, nilai, 9, "gold" if judul == "Peringkat" else "white", "bold").pack(side="right")

    # ------------------------------------------------------------------- game

     # Memulai permainan dan mengatur ulang skor, nyawa, serta waktu.
     # Fungsi ini juga meminta soal pertama dari QuizEngine.
    def start_game(self):
        self.stop_timer()
        self.stop_transition()
        self.engine = QuizEngine()

        self.remaining_time = 300
        self.lives = 2
        self.max_lives = 2
        self.score = 0
        self.speed_points = 0
        self.correct_answers = 0
        self.streak = 0
        self.hints_used = 0
        self.max_streak = 0
        self.waktu_jawab = []
        self.soal_salah = []
        self.question_number = 1
        self.submitting = False
        self.result_saved = False
        self.draft_code = None
        self.console_state = None
        self.active_hint_text = None
        self.hint_visible = False
        self.selected_answer.set("")

        try:
            soal_pertama = self.engine.start_game(self.username, self.level)
        except (FileNotFoundError, ValueError) as error:
            self.show_dashboard()
            self.show_notice("Gagal memulai misi", str(error))
            return

        if not self.engine.soal_terpilih or not soal_pertama:
            self.show_dashboard()
            self.show_notice("Soal tidak tersedia",
                             f"Belum ada soal valid untuk level {self.level.upper()}.")
            return

        self.total_questions = len(self.engine.soal_terpilih)
        self.current_question = soal_pertama
        self.sync_engine_state()
        self.max_lives = max(self.lives, 2)
        self.game_active = True
        self.question_start_time = time.monotonic()
        self.show_quiz_page()
        self.schedule_timer()

    def sync_engine_state(self):
        if self.engine is None:
            return
        self.remaining_time = max(0, int(self.engine.sisa_waktu))
        self.lives = max(0, int(self.engine.nyawa))
        self.score = int(self.engine.skor_dasar)
        self.speed_points = int(self.engine.speed_points)
        self.correct_answers = int(self.engine.benar_count)
        self.streak = int(self.engine.streak)
        self.max_streak = max(self.max_streak, int(self.engine.max_streak), self.streak)
        self.hints_used = int(self.engine.hints_used)

    def format_waktu(self, detik):
        detik = max(0, int(detik))
        return f"{detik // 60:02d}:{detik % 60:02d}"

    def statistik_header(self, parent, judul, pembuat):
        blok = self.frame(parent)
        blok.pack(side="right", padx=(0, 26), pady=10)
        self.label(blok, judul, 7, "muted", "bold").pack(anchor="e")
        widget = pembuat(blok)
        widget.pack(anchor="e", pady=(2, 0))
        widget.blok = blok
        return widget

    def gambar_nyawa(self, _event=None):
        if not self.hidup(self.lives_canvas):
            return
        c = self.c
        kanvas = self.lives_canvas
        kanvas.delete("all")
        for i in range(self.max_lives):
            cx = i * 24 + 12
            if i < self.lives:
                draw_heart(kanvas, cx, 10, 7.5, fill=c["red"], outline=c["red"], width=1)
            else:
                draw_heart(kanvas, cx, 10, 7.5, fill="", outline=c["muted"], width=1.6)

    def tampilkan_efek(self, teks, warna):
        header = self.header_frame
        if not self.hidup(header) or not self.hidup(self.timer_label):
            return
        self.hentikan_efek()
        c = self.c
        latar = header.cget("bg")
        label = tk.Label(header, text=teks, bg=latar, fg=c[warna], font=(FONT, 12, "bold"))
        header.update_idletasks()
        x = max(240, self.timer_label.blok.winfo_x() - label.winfo_reqwidth() - 8)
        langkah_total = 14

        def langkah(i):
            self.efek_job = None
            if not self.hidup(label):
                return
            if i >= langkah_total:
                label.destroy()
                return
            y = 40 - i * 1.6
            label.place(x=x, y=y)
            if i >= 7:
                label.configure(fg=mix(c[warna], latar, (i - 6) / (langkah_total - 6)))
            self.efek_job = self.root.after(50, lambda: langkah(i + 1))

        langkah(0)

    # Menampilkan halaman soal sesuai tingkat kesulitan yang dipilih.
    def show_quiz_page(self):
        self.page_name = "quiz"
        self.clear_screen()
        self.reset_referensi()
        c = self.c

        luar = self.frame(self.root, "background")
        luar.pack(fill="both", expand=True)

        header = tk.Frame(luar, bg=c["sidebar"], height=68)
        header.pack(side="top", fill="x")
        header.pack_propagate(False)
        self.header_frame = header
        tk.Frame(luar, bg=c["border"], height=1).pack(side="top", fill="x")

        footer = tk.Frame(luar, bg=c["sidebar"], height=60)
        footer.pack(side="bottom", fill="x")
        footer.pack_propagate(False)
        tk.Frame(luar, bg=c["border"], height=1).pack(side="bottom", fill="x")

        merek = self.frame(header)
        merek.pack(side="left", padx=(24, 0), pady=12)
        self.logo(merek, 34).pack(side="left", padx=(0, 10))
        teks = self.frame(merek)
        teks.pack(side="left")
        self.label(teks, "PyChallenge", 13, "white", "bold").pack(anchor="w")
        self.label(teks, "Arena misi", 8, "blue").pack(anchor="w")

        warna_level = {"noob": "p_noob", "pro": "p_pro", "hacker": "p_hacker"}.get(self.level, "gold")
        chip = tk.Canvas(header, width=150, height=30, bg=c["sidebar"], highlightthickness=0, bd=0)
        chip.pack(side="left", padx=(26, 0), pady=18)
        rounded_shape(chip, 1, 1, 149, 29, 14, fill=c["sidebar"], outline=c[warna_level], width=1)
        chip.create_text(75, 15, text=JUDUL_LEVEL.get(self.level, self.level).upper(),
                         fill=c[warna_level], font=(FONT, 8, "bold"))

        self.theme_switch(header).pack(side="right", padx=(0, 24), pady=18)
        self.score_label = self.statistik_header(
            header, "SKOR",
            lambda p: self.label(p, str(self.score + self.speed_points), 14, "white", "bold",
                                 font=(MONO, 14, "bold")))
        self.lives_canvas = self.statistik_header(
            header, "NYAWA",
            lambda p: tk.Canvas(p, width=max(50, self.max_lives * 24), height=20, bg=p.cget("bg"),
                                highlightthickness=0, bd=0))
        self.lives_canvas.bind("<Configure>", self.gambar_nyawa)
        self.gambar_nyawa()
        self.timer_label = self.statistik_header(
            header, "WAKTU",
            lambda p: self.label(p, self.format_waktu(self.remaining_time), 17,
                                 "red" if self.remaining_time <= 30 else "green", "bold",
                                 font=(MONO, 17, "bold")))

        self.button(footer, "Keluar misi", self.confirm_exit, "secondary", height=34, size=9,
                    padx=18).pack(side="left", padx=(22, 14), pady=12)
        if self.level == "noob":
            petunjuk = "Klik jawaban untuk langsung mengirim   ·   1-4 memilih, Enter mengirim"
        else:
            petunjuk = "F5 uji kode   ·   Ctrl + Enter kirim jawaban"
        self.label(footer, petunjuk, 9, "muted").pack(side="left")
        self.label(footer, f"Pilot: {self.username}", 9, "muted").pack(side="right", padx=24)

        isi = self.frame(luar, "background")
        isi.pack(side="top", fill="both", expand=True, padx=22, pady=(14, 14))

        status = self.frame(isi)
        status.pack(fill="x", pady=(0, 12))
        self.segment_canvas = tk.Canvas(status, width=max(200, self.total_questions * 40), height=8,
                                        bg=status.cget("bg"), highlightthickness=0, bd=0)
        self.segment_canvas.pack(side="left")
        self.status_label = self.label(status, "", 9, "muted", "bold")
        self.status_label.pack(side="right")

        kerja = self.frame(isi)
        kerja.pack(fill="both", expand=True)
        kerja.grid_rowconfigure(0, weight=1)
        for indeks, bobot in enumerate((29, 43, 28)):
            kerja.grid_columnconfigure(indeks, weight=bobot, uniform="kerja")

        kiri_o, kiri = self.rounded_panel(kerja, "panel", radius=26, tinggi=320, inset=14)
        kiri_o.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        tengah_o, tengah = self.rounded_panel(kerja, "panel", radius=26, tinggi=320, inset=14)
        tengah_o.grid(row=0, column=1, sticky="nsew", padx=(0, 10))
        kanan_o, kanan = self.rounded_panel(kerja, "panel", radius=26, tinggi=320, inset=14)
        kanan_o.grid(row=0, column=2, sticky="nsew")

        self.build_question_panel(kiri)
        if self.level == "noob":
            self.build_choice_panel(tengah)
        else:
            self.build_code_panel(tengah)
        self.build_console_panel(kanan)

        self.update_status()
        self.root.after_idle(self.update_status)
        self.perbarui_tombol_hint()

        if self.hint_visible and self.active_hint_text:
            self.tampilkan_kotak_hint(self.hints_used, self.active_hint_text)

        if self.console_state is None:
            if self.level == "noob":
                self.tampilkan_konsol("Menunggu jawaban\nPilih satu jawaban pada panel tengah.",
                                      "muted", False)
            else:
                self.tampilkan_konsol(
                    "Siap\nTulis kodemu, lalu tekan Uji kode atau F5 untuk mencoba dan mengecek error.",
                    "muted", False)
        else:
            teks_konsol, warna_konsol = self.console_state
            self.tampilkan_konsol(teks_konsol, warna_konsol, False)

    def build_question_panel(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_rowconfigure(1, weight=0)

        scroll_wrap, konten, _kanvas = self.buat_area_scroll(parent, parent.cget("bg"))
        scroll_wrap.grid(row=0, column=0, sticky="nsew")

        q = self.current_question
        self.label(konten, f"SOAL {self.question_number:02d}", 9, "blue", "bold").pack(anchor="w")
        teks = str(q.get("question", "Selesaikan tantangan Python berikut."))
        kepala, _pisah, sisa = teks.partition("\n")
        judul = self.label(konten, kepala, 14, "white", "bold", justify="left", anchor="w",
                           wraplength=280)
        judul.pack(fill="x", pady=(8, 10))
        self.bungkus_teks(konten, judul, margin=16)

        if sisa.strip():
            self.code_block(konten, sisa.strip("\n")).pack(fill="x", pady=(0, 10))

        snippet = str(q.get("code_snippet", "") or "").strip("\n")
        if snippet.strip():
            self.label(konten, "Cuplikan kode", 9, "blue", "bold").pack(anchor="w", pady=(2, 5))
            self.code_block(konten, rapikan_kode_awal(snippet)).pack(fill="x", pady=(0, 10))

        if self.level == "pro":
            self.label(konten, "Target keluaran", 9, "gold", "bold").pack(anchor="w", pady=(2, 6))
            self.code_block(konten, str(q.get("expected_output", ""))).pack(fill="x", pady=(0, 8))
        elif self.level == "hacker":
            nama_fungsi = str(q.get("function_name", ""))
            kasus = q.get("test_cases", [])
            self.label(konten, "Fungsi", 9, "gold", "bold").pack(anchor="w", pady=(2, 6))
            self.code_block(konten, f"{nama_fungsi}(...)").pack(fill="x")
            if kasus:
                self.label(konten, "Contoh pengujian", 9, "gold", "bold").pack(anchor="w", pady=(10, 6))
                baris = []
                for kasus_uji in kasus[:3]:
                    argumen = ", ".join(repr(x) for x in kasus_uji.get("inputs", []))
                    baris.append(f"{nama_fungsi}({argumen})  →  {kasus_uji.get('expected')!r}")
                self.code_block(konten, "\n".join(baris)).pack(fill="x")
                self.label(konten, f"{len(kasus)} pengujian dijalankan saat jawaban dikirim.",
                           9, "muted").pack(anchor="w", pady=(6, 0))

        if self.level == "noob":
            arahan = "Pilih jawaban yang paling tepat pada panel tengah."
        elif self.level == "pro":
            arahan = "Perbaiki kode awal sampai keluarannya sama dengan target."
        else:
            arahan = "Lengkapi fungsi sampai semua pengujian menghasilkan nilai yang benar."
        catatan = self.label(konten, arahan, 9, "muted", justify="left", anchor="w", wraplength=280)
        catatan.pack(fill="x", pady=(10, 4))
        self.bungkus_teks(konten, catatan, margin=16)

        self.hint_container = self.frame(parent)

    def tampilkan_kotak_hint(self, nomor, teks):
        if not self.hidup(self.hint_container):
            return
        self.active_hint_text = teks
        self.hint_visible = True
        for w in self.hint_container.winfo_children():
            w.destroy()

        c = self.c
        self.hint_container.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        luar, isi = self.rounded_panel(
            self.hint_container, "panel2", radius=16, tinggi=135,
            border="gold", inset=10
        )
        luar.pack(fill="x")

        atas = self.frame(isi)
        atas.pack(fill="x", pady=(0, 6))
        self.label(atas, f"Petunjuk {nomor}/{HINT_LIMIT}", 9, "gold", "bold").pack(side="left")

        titik = tk.Canvas(atas, width=HINT_LIMIT * 14, height=10, bg=atas.cget("bg"),
                          highlightthickness=0, bd=0)
        titik.pack(side="left", padx=(8, 0))
        for i in range(HINT_LIMIT):
            terpakai = i < nomor
            titik.create_oval(i * 14 + 1, 1, i * 14 + 9, 9,
                              fill=c["gold"] if terpakai else c["panel3"],
                              outline="" if terpakai else c["border"])

        tutup = self.label(atas, "✕", 10, "muted", "bold", cursor="hand2")
        tutup.pack(side="right", padx=(6, 2))
        tutup.bind("<Button-1>", lambda _e: self.tutup_kotak_hint())
        tutup.bind("<Enter>", lambda _e: tutup.configure(fg=c["white"]))
        tutup.bind("<Leave>", lambda _e: tutup.configure(fg=c["muted"]))

        area = self.frame(isi)
        area.pack(fill="both", expand=True)
        area.grid_rowconfigure(0, weight=1)
        area.grid_columnconfigure(0, weight=1)

        teks_box = tk.Text(
            area, bg=isi.cget("bg"), fg=c["white"], font=(FONT, 9),
            relief="flat", bd=0, highlightthickness=0, wrap="word",
            width=1, height=3, cursor="arrow", takefocus=0
        )
        teks_box.insert("1.0", teks)
        teks_box.configure(state="disabled")
        teks_box.grid(row=0, column=0, sticky="nsew")

        bar = self.buat_scrollbar(area, teks_box.yview, isi.cget("bg"), width=8)
        bar.grid(row=0, column=1, sticky="ns")
        teks_box.configure(yscrollcommand=bar.set)

        sisa = max(0, HINT_LIMIT - nomor)
        catatan = f"Sisa petunjuk: {sisa}" if sisa > 0 else "Petunjuk habis untuk misi ini."
        self.label(isi, catatan, 8, "muted").pack(anchor="w", pady=(4, 0))

    def tutup_kotak_hint(self):
        self.hint_visible = False
        if self.hidup(self.hint_container):
            self.hint_container.grid_forget()
        if self.hidup(self.answer_editor):
            self.answer_editor.focus_set()

    def build_choice_panel(self, parent):
        self.label(parent, "Ruang jawaban", 12, "white", "bold").pack(anchor="w")
        self.label(parent, "Pilih satu jawaban (atau tekan angka 1-4)", 9, "muted").pack(anchor="w", pady=(2, 14))

        bawah = self.frame(parent)
        bawah.pack(side="bottom", fill="x", pady=(10, 0))
        self.hint_button = self.button(bawah, "Petunjuk 0/3", self.use_hint, "gold",
                                       height=34, size=9, padx=16, glow=False)
        self.hint_button.pack(side="right")

        pilihan = self.current_question.get("options", [])
        if not isinstance(pilihan, list) or not pilihan:
            self.label(parent, "Pilihan jawaban tidak ditemukan pada data soal.", 10, "red").pack(anchor="w")
            return
        self.option_buttons = []
        terpilih = self.selected_answer.get()
        for indeks, teks in enumerate(pilihan, start=1):
            nilai_asli = str(teks)
            label_tombol = f"[{indeks}]  {nilai_asli}"
            tombol = self.button(
                parent, label_tombol, lambda t=nilai_asli: self.pilih_jawaban_noob(t),
                "optionon" if nilai_asli == terpilih else "option",
                height=50, size=10, stretch=True, align="w", glow=False
            )
            tombol.pack(fill="x", pady=5)
            self.option_buttons.append((tombol, nilai_asli))

    def pilih_opsi(self, jawaban):
        if not self.game_active or self.submitting:
            return
        self.selected_answer.set(jawaban)
        for tombol, teks in self.option_buttons:
            tombol.set_style(button_style(
                self.c, "optionon" if teks == jawaban else "option", tombol.cget("bg")))

    def pilih_jawaban_noob(self, jawaban):
        if not self.game_active or self.submitting:
            return
        self.pilih_opsi(jawaban)
        self.submit_answer()

    def build_code_panel(self, parent):
        atas = self.frame(parent)
        atas.pack(fill="x", pady=(0, 8))
        self.label(atas, "Editor Python 3", 10, "blue", "bold").pack(side="left")
        self.label(atas, "Tab = 4 spasi   ·   Shift+Tab = Kurangi spasi", 9, "muted").pack(side="right")

        bawah = self.frame(parent)
        bawah.pack(side="bottom", fill="x", pady=(10, 0))
        self.submit_button = self.button(bawah, "Kirim  →", self.submit_answer, "primary",
                                         height=36, size=9, padx=16)
        self.submit_button.pack(side="right")
        self.hint_button = self.button(bawah, "Petunjuk 0/3", self.use_hint, "gold",
                                       height=36, size=9, padx=12, glow=False)
        self.hint_button.pack(side="right", padx=(0, 8))
        self.reset_button = self.button(bawah, "Reset", self.reset_code, "secondary",
                                        height=36, size=9, padx=12)
        self.reset_button.pack(side="right", padx=(0, 8))
        self.test_button = self.button(bawah, "Uji kode", self.test_run_code, "secondary",
                                       height=36, size=9, padx=14)
        self.test_button.pack(side="left")

        info = self.frame(parent)
        info.pack(side="bottom", fill="x", pady=(6, 0))
        self.cursor_label = self.label(info, "Baris 1, Kolom 1", 9, "muted", font=(MONO, 9))
        self.cursor_label.pack(side="left", padx=(4, 0))

        self.buat_editor(parent)

    def buat_editor(self, parent):
        c = self.c
        luar, isi = self.rounded_panel(parent, "panel3", radius=16, inset=6)
        luar.pack(fill="both", expand=True)
        isi.grid_rowconfigure(0, weight=1)
        isi.grid_columnconfigure(2, weight=1)

        self.gutter = tk.Text(
            isi, width=3, height=1, bg=c["panel3"], fg=c["muted"],
            font=(MONO, 11), relief="flat", bd=0, highlightthickness=0,
            padx=4, pady=6, wrap="none", state="disabled", cursor="arrow", takefocus=0
        )
        self.gutter.tag_configure("nomor", justify="right")
        self.gutter.grid(row=0, column=0, sticky="ns")

        tk.Frame(isi, bg=c["border"], width=1).grid(row=0, column=1, sticky="ns", pady=4)

        self.answer_editor = tk.Text(
            isi, width=1, height=1, bg=c["panel3"], fg=c["white"],
            insertbackground=c["blue"], selectbackground=c["purple"],
            selectforeground="#FFFFFF", font=(MONO, 11), relief="flat", bd=0,
            highlightthickness=0, padx=6, pady=6, wrap="none", undo=True
        )
        self.answer_editor.grid(row=0, column=2, sticky="nsew")

        def gulir_editor(*args):
            self.answer_editor.yview(*args)
            if self.hidup(self.gutter):
                self.gutter.yview_moveto(self.answer_editor.yview()[0])

        bar = self.buat_scrollbar(isi, gulir_editor, c["panel3"], width=10)
        bar.grid(row=0, column=3, sticky="ns")

        def gulir(awal, akhir):
            bar.set(awal, akhir)
            if self.hidup(self.gutter):
                self.gutter.yview_moveto(awal)

        self.answer_editor.configure(yscrollcommand=gulir)
        kode_awal = (
            self.draft_code
            if self.draft_code is not None
            else rapikan_kode_awal(self.current_question.get("starter_code", ""))
        )
        self.answer_editor.insert("1.0", kode_awal)
        self.answer_editor.mark_set("insert", "1.0")
        self.answer_editor.edit_reset()

        self.answer_editor.bind("<Tab>", self.editor_tab)
        self.answer_editor.bind("<Shift-Tab>", self.editor_shift_tab)
        self.answer_editor.bind("<Return>", self.editor_enter)
        self.answer_editor.bind("<BackSpace>", self.editor_backspace)
        self.answer_editor.bind("<Control-Return>", self.editor_kirim)
        self.answer_editor.bind("<F5>", self.test_shortcut)

        for urutan in ("<KeyRelease>", "<Delete>", "<<Paste>>", "<<Cut>>", "<<Undo>>",
                       "<<Redo>>", "<ButtonRelease-1>"):
            self.answer_editor.bind(urutan, self.jadwalkan_segar, add="+")

        self.konfigurasi_sintaks()
        self.line_count = 0
        self.segarkan_editor()
        self.root.after_idle(self.segarkan_editor)
        self.answer_editor.focus_set()

    def konfigurasi_sintaks(self):
        c = self.c
        editor = self.answer_editor
        editor.tag_configure("kata", foreground=mix(c["purple"], c["white"], 0.3))
        editor.tag_configure("konstanta", foreground=c["blue"])
        editor.tag_configure("string", foreground=c["green"])
        editor.tag_configure("angka", foreground=c["gold"])
        editor.tag_configure("komentar", foreground=c["muted"], font=(MONO, 11, "italic"))
        editor.tag_raise("sel")

    def sorot_sintaks(self):
        editor = self.answer_editor
        if not self.hidup(editor):
            return
        for tag in ("kata", "konstanta", "string", "angka", "komentar"):
            editor.tag_remove(tag, "1.0", "end")

        baris_semua = editor.get("1.0", "end-1c").split("\n")
        for nomor_baris, baris in enumerate(baris_semua, start=1):
            i = 0
            panjang = len(baris)
            while i < panjang:
                ch = baris[i]
                if ch == "#":
                    editor.tag_add("komentar", f"{nomor_baris}.{i}", f"{nomor_baris}.{panjang}")
                    break
                if ch in ('"', "'"):
                    kutip = ch
                    j = i + 1
                    while j < panjang:
                        if baris[j] == "\\" and j + 1 < panjang:
                            j += 2
                            continue
                        if baris[j] == kutip:
                            j += 1
                            break
                        j += 1
                    editor.tag_add("string", f"{nomor_baris}.{i}", f"{nomor_baris}.{j}")
                    i = j
                    continue
                if ch.isdigit() and (i == 0 or not (baris[i - 1].isalnum() or baris[i - 1] == "_")):
                    j = i
                    while j < panjang and (baris[j].isdigit() or baris[j] == "."):
                        j += 1
                    editor.tag_add("angka", f"{nomor_baris}.{i}", f"{nomor_baris}.{j}")
                    i = j
                    continue
                if ch.isalpha() or ch == "_":
                    j = i
                    while j < panjang and (baris[j].isalnum() or baris[j] == "_"):
                        j += 1
                    kata = baris[i:j]
                    if kata in KATA_KUNCI_PYTHON:
                        editor.tag_add("kata", f"{nomor_baris}.{i}", f"{nomor_baris}.{j}")
                    elif kata in KONSTANTA_PYTHON:
                        editor.tag_add("konstanta", f"{nomor_baris}.{i}", f"{nomor_baris}.{j}")
                    i = j
                    continue
                i += 1

    def perbarui_kursor(self):
        if not self.hidup(self.cursor_label) or not self.hidup(self.answer_editor):
            return
        baris, kolom = self.answer_editor.index("insert").split(".")
        jumlah = max(1, int(self.answer_editor.index("end-1c").split(".")[0]))
        self.cursor_label.configure(
            text=f"Baris {int(baris)}, Kolom {int(kolom) + 1}   ·   {jumlah} baris")

    def jadwalkan_segar(self, _event=None):
        if self.sorot_menunggu:
            return
        self.sorot_menunggu = True
        self.root.after_idle(self.segarkan_editor)

    def segarkan_editor(self):
        self.sorot_menunggu = False
        if not self.hidup(self.answer_editor):
            return
        self.perbarui_nomor_baris()
        self.sorot_sintaks()
        self.perbarui_kursor()

    def editor_backspace(self, event):
        editor = event.widget
        if editor.tag_ranges("sel"):
            return None
        sebelum = editor.get("insert linestart", "insert")
        if sebelum and not sebelum.strip(" "):
            hapus = len(sebelum) % 4 or 4
            editor.delete(f"insert-{hapus}c", "insert")
            self.jadwalkan_segar()
            return "break"
        return None

    def perbarui_nomor_baris(self):
        if not self.hidup(self.answer_editor) or not self.hidup(self.gutter):
            return
        jumlah = max(1, int(self.answer_editor.index("end-1c").split(".")[0]))
        if jumlah != self.line_count:
            self.line_count = jumlah
            lebar = max(3, len(str(jumlah)) + 1)
            self.gutter.configure(state="normal", width=lebar)
            self.gutter.delete("1.0", "end")
            self.gutter.insert("1.0", "\n".join(str(i) for i in range(1, jumlah + 1)), "nomor")
            self.gutter.configure(state="disabled")
        self.gutter.yview_moveto(self.answer_editor.yview()[0])

    def editor_tab(self, event):
        editor = event.widget
        if editor.tag_ranges("sel"):
            editor.delete("sel.first", "sel.last")
        editor.insert("insert", "    ")
        self.jadwalkan_segar()
        return "break"

    def editor_shift_tab(self, event):
        editor = event.widget
        awal = editor.index("insert linestart")
        baris = editor.get(awal, "insert lineend")
        hapus = min(4, len(baris) - len(baris.lstrip(" ")))
        if hapus:
            editor.delete(awal, f"{awal}+{hapus}c")
            self.jadwalkan_segar()
        return "break"

    def editor_enter(self, event):
        editor = event.widget
        if editor.tag_ranges("sel"):
            editor.delete("sel.first", "sel.last")
        baris = editor.get("insert linestart", "insert")
        indent = baris[:len(baris) - len(baris.lstrip(" "))]
        if baris.rstrip().endswith(":"):
            indent += "    "
        editor.insert("insert", "\n" + indent)
        editor.see("insert")
        self.segarkan_editor()
        return "break"

    def editor_kirim(self, _event):
        self.submit_shortcut()
        return "break"

    def build_console_panel(self, parent):
        c = self.c
        judul = "Umpan balik" if self.level == "noob" else "Konsol hasil"
        sub = "Hasil jawabanmu" if self.level == "noob" else (
            "Uji kode (F5) & hasil test case" if self.level == "hacker" else "Uji kode (F5) & keluaran program")
        self.label(parent, judul, 12, "white", "bold").pack(anchor="w")
        self.label(parent, sub, 9, "muted").pack(anchor="w", pady=(2, 10))

        luar, isi = self.rounded_panel(parent, "panel3", radius=16, inset=8)
        luar.pack(fill="both", expand=True)
        isi.grid_rowconfigure(0, weight=1)
        isi.grid_columnconfigure(0, weight=1)
        self.console = tk.Text(
            isi, width=1, height=1, bg=c["panel3"], fg=c["white"], font=(MONO, 10),
            relief="flat", bd=0, highlightthickness=0, padx=8, pady=6, wrap="word",
            state="disabled", cursor="arrow", takefocus=0, spacing1=2
        )
        self.console.grid(row=0, column=0, sticky="nsew")
        bar = self.buat_scrollbar(isi, self.console.yview, c["panel3"], width=10)
        bar.grid(row=0, column=1, sticky="ns")
        self.console.configure(yscrollcommand=bar.set)

    def tampilkan_konsol(self, teks, warna="muted", simpan=True):
        if simpan:
            self.console_state = (str(teks), warna)
        if not self.hidup(self.console):
            return
        c = self.c
        konsol = self.console
        konsol.configure(state="normal")
        konsol.delete("1.0", "end")
        tebal = (MONO, 10, "bold")
        konsol.tag_configure("lulus", foreground=c["green"], font=(MONO, 11, "bold"))
        konsol.tag_configure("gagal", foreground=c["red"], font=(MONO, 11, "bold"))
        konsol.tag_configure("judul", foreground=c.get(warna, warna), font=(MONO, 11, "bold"))
        konsol.tag_configure("label_expected", foreground=c["green"], font=tebal)
        konsol.tag_configure("label_actual", foreground=c["red"], font=tebal)
        konsol.tag_configure("label_input", foreground=c["blue"], font=tebal)
        konsol.tag_configure("nilai", foreground=c["white"], font=(MONO, 10))
        konsol.tag_configure("galat", foreground=mix(c["red"], c["white"], 0.25), font=(MONO, 10))
        konsol.tag_configure("galat_jenis", foreground=c["red"], font=tebal)
        konsol.tag_configure("bonus", foreground=c["gold"], font=(MONO, 10))
        konsol.tag_configure("redup", foreground=c["muted"], font=(MONO, 10))
        konsol.tag_configure(
            "isi", foreground=c["white"] if warna != "muted" else c["muted"], font=(MONO, 10))

        baris_semua = str(teks).split("\n")
        self.tulis_judul_konsol(baris_semua[0], warna)
        keluaran = False
        for baris in baris_semua[1:]:
            konsol.insert("end", "\n")
            keluaran = self.tulis_baris_konsol(baris, keluaran)
        konsol.configure(state="disabled")
        konsol.yview_moveto(0)

    def tulis_judul_konsol(self, judul, warna):
        if judul.startswith("[LULUS]"):
            self.console.insert("end", judul, "lulus")
        elif judul.startswith("[GAGAL]"):
            self.console.insert("end", judul, "gagal")
        else:
            self.console.insert("end", judul, "judul")

    def tulis_baris_konsol(self, baris, di_keluaran):
        konsol = self.console
        if not baris.strip():
            return di_keluaran

        for awalan in ("Hasilmu: ", "Jawabanmu: ", "Keluaranmu: "):
            if baris.startswith(awalan):
                konsol.insert("end", awalan, "label_actual")
                konsol.insert("end", baris[len(awalan):], "nilai")
                return di_keluaran

        for awalan in ("Seharusnya: ", "Target: "):
            if baris.startswith(awalan):
                konsol.insert("end", awalan, "label_expected")
                konsol.insert("end", baris[len(awalan):], "nilai")
                return di_keluaran

        if baris.startswith("Input: "):
            konsol.insert("end", "Input: ", "label_input")
            konsol.insert("end", baris[len("Input: "):], "nilai")
            return di_keluaran

        if baris.startswith("Keluaran:"):
            konsol.insert("end", baris, "redup")
            return True

        if baris.startswith(("Bonus", "Rentetan")):
            konsol.insert("end", baris, "bonus")
            return di_keluaran

        if baris.startswith(AWALAN_ERROR):
            if ":" in baris:
                jenis, _pisah, detail = baris.partition(":")
                konsol.insert("end", jenis + ":", "galat_jenis")
                konsol.insert("end", detail, "galat")
            else:
                konsol.insert("end", baris, "galat")
            return di_keluaran

        konsol.insert("end", baris, "nilai" if di_keluaran else "isi")
        return di_keluaran

    def normalisasi_pesan(self, pesan):
        teks = str(pesan or "").strip()
        if teks.startswith("Salah, jawaban yang tepat adalah "):
            kunci = teks.replace("Salah, jawaban yang tepat adalah ", "").rstrip(".")
            awal = f"Jawabanmu: {self.jawaban_terakhir}\n" if self.jawaban_terakhir else ""
            return awal + f"Seharusnya: {kunci}"
        if " Gagal pada tes #" in teks and ": hasilmu " in teks and ", seharusnya " in teks:
            bagian_awal, _, sisa = teks.partition(" Gagal pada tes ")
            nomor_tes, _, sisa_detail = sisa.partition(" dengan input ")
            inp, _, hasil_dan_target = sisa_detail.partition(": hasilmu ")
            hasil_pemain, _, target = hasil_dan_target.partition(", seharusnya ")
            return (
                f"{bagian_awal} Gagal pada tes {nomor_tes}\n"
                f"Input: {inp}\n"
                f"Hasilmu: {hasil_pemain}\n"
                f"Seharusnya: {target.rstrip('.')}"
            )
        return teks

    # ----------------------------------------------------------- status & timer

    def update_status(self):
        c = self.c
        if self.hidup(self.timer_label):
            self.timer_label.configure(
                text=self.format_waktu(self.remaining_time),
                fg=c["red"] if self.remaining_time <= 30 else c["green"]
            )
        if self.hidup(self.score_label):
            self.score_label.configure(text=str(self.score + self.speed_points))
        self.gambar_nyawa()
        if self.hidup(self.status_label):
            self.status_label.configure(
                text=f"Soal {self.question_number:02d} dari {self.total_questions:02d}")
        if self.hidup(self.segment_canvas):
            kanvas = self.segment_canvas
            kanvas.delete("all")
            for i in range(self.total_questions):
                x = i * 40
                if i < self.question_number - 1:
                    warna = c["blue"]
                elif i == self.question_number - 1:
                    warna = c["purple"]
                else:
                    warna = c["panel2"]
                rounded_shape(kanvas, x, 0, x + 34, 8, 4, fill=warna, outline="")

    def perbarui_tombol_hint(self):
        if not self.hidup(self.hint_button):
            return
        self.hint_button.set_text(f"Petunjuk {self.hints_used}/{HINT_LIMIT}")
        terpakai_soal_ini = bool(self.engine and getattr(self.engine, "hint_terpakai", False))
        self.hint_button.set_enabled(
            self.game_active and not self.submitting
            and (self.hints_used < HINT_LIMIT or terpakai_soal_ini)
        )

    def schedule_timer(self):
        if self.game_active and self.timer_job is None:
            self.timer_job = self.root.after(1000, self.timer_tick)

     # Mengatur timer agar waktu permainan berkurang setiap detik.
    def timer_tick(self):
        self.timer_job = None
        if not self.game_active:
            return
        if not self.submitting and self.engine is not None:
            self.engine.sisa_waktu = max(0, self.engine.sisa_waktu - 1)
            self.sync_engine_state()
            self.update_status()
            if self.remaining_time <= 0:
                self.finish_game()
                return
        self.schedule_timer()

    # ----------------------------------------------------------------- jawaban

     # Mengatur timer agar waktu permainan berkurang setiap detik.
    def ambil_jawaban(self):
        if self.level == "noob":
            return self.selected_answer.get().strip()
        if self.hidup(self.answer_editor):
            return self.answer_editor.get("1.0", "end-1c").rstrip()
        return ""

    def kunci_kontrol(self, terkunci):
        for tombol in (self.submit_button, self.test_button, self.reset_button):
            if self.hidup(tombol):
                tombol.set_enabled(not terkunci)
        for tombol, _teks in self.option_buttons:
            if self.hidup(tombol):
                tombol.set_enabled(not terkunci)
        self.perbarui_tombol_hint()

    # Mengirim jawaban pengguna ke QuizEngine untuk diperiksa.
    def submit_answer(self):
        if not self.game_active or self.submitting:
            return
        jawaban = self.ambil_jawaban()
        if not jawaban.strip():
            self.tampilkan_konsol("Jawaban kosong\nTulis kodemu terlebih dahulu.", "gold")
            return

        self.submitting = True
        self.kunci_kontrol(True)
        if self.hidup(self.submit_button):
            self.submit_button.set_text("Memeriksa...")

        self.jawaban_terakhir = jawaban
        waktu_pengerjaan = max(0.0, time.monotonic() - self.question_start_time)
        self.waktu_jawab.append(waktu_pengerjaan)
        hasil = self.engine.submit_answer(jawaban, waktu_pengerjaan)
        self.process_answer_result(hasil)

    # Menampilkan hasil pemeriksaan jawaban,
    # termasuk pesan benar atau salah dan perubahan skor.
    def process_answer_result(self, hasil):
        if not isinstance(hasil, dict):
            hasil = {}
        waktu_sebelum = self.remaining_time
        self.sync_engine_state()
        benar = bool(hasil.get("is_correct", False))
        pesan = self.normalisasi_pesan(str(hasil.get("message", "Jawaban telah diperiksa.")))
        keluaran = str(hasil.get("output", ""))
        bonus = hasil.get("bonus_speed", 0)
        combo = hasil.get("combo_bonus", 0)

        if not benar:
            self.soal_salah.append(str(self.current_question.get("id", f"Soal {self.question_number}")))
        judul = "[LULUS] Jawaban benar" if benar else "[GAGAL] Jawaban salah"
        detail = judul + "\n" + pesan
        if benar and bonus:
            detail += f"\nBonus kecepatan: +{bonus} poin"
        if benar and combo:
            detail += f"\nBonus kombo: +{combo} poin"
        if benar and hasil.get("streak", 0) > 1:
            detail += f"\nRentetan benar: {hasil['streak']} kali"
        if keluaran and self.level != "noob":
            detail += "\n\nKeluaran:\n" + keluaran
        self.tampilkan_konsol(detail, "green" if benar else "red")
        self.update_status()
        if benar:
            tambah = self.remaining_time - waktu_sebelum
            if tambah > 0:
                self.tampilkan_efek(f"+{tambah} DETIK", "green")
        else:
            self.tampilkan_efek("-1 NYAWA", "red")

        game_over = bool(hasil.get("game_over", False))
        soal_berikutnya = hasil.get("next_question")
        if game_over or not soal_berikutnya:
            self.stop_timer()
            self.transition_job = self.root.after(1800, self.finish_game)
            return
        jeda = 1000 if self.level == "noob" else 1800
        self.transition_job = self.root.after(
            jeda, lambda soal=soal_berikutnya: self.advance_question(soal))

    def advance_question(self, soal):
        self.transition_job = None
        if not self.game_active:
            return
        self.current_question = soal
        self.question_number = self.engine.index_soal + 1
        self.selected_answer.set("")
        self.submitting = False
        self.draft_code = None
        self.console_state = None
        self.active_hint_text = None
        self.hint_visible = False
        self.question_start_time = time.monotonic()
        self.sync_engine_state()
        self.show_quiz_page()
        if self.timer_job is None:
            self.schedule_timer()

     # Menjalankan fitur Test Run untuk mencoba kode sebelum dikirim.
    def test_run_code(self):
        if not self.game_active or self.level == "noob" or self.submitting or self.engine is None:
            return
        hasil = self.engine.test_run_code(self.ambil_jawaban())
        if not isinstance(hasil, dict):
            hasil = {}
        berhasil = bool(hasil.get("success", False))
        keluaran = str(hasil.get("output", "Tidak ada keluaran."))
        judul = "[LULUS] Uji kode berhasil" if berhasil else "[GAGAL] Uji kode gagal"
        self.tampilkan_konsol(f"{judul}\n{self.normalisasi_pesan(keluaran)}",
                              "green" if berhasil else "red")

    def reset_code(self):
        if not self.game_active or self.submitting or not self.hidup(self.answer_editor):
            return
        editor = self.answer_editor
        editor.edit_separator()
        editor.delete("1.0", "end")
        editor.insert("1.0", rapikan_kode_awal(self.current_question.get("starter_code", "")))
        editor.edit_separator()
        editor.mark_set("insert", "1.0")
        editor.yview_moveto(0)
        self.segarkan_editor()
        editor.focus_set()
        self.tampilkan_konsol("Kode direset\nKode dikembalikan ke kode awal soal ini.", "muted")

    # Meminta petunjuk dari QuizEngine dan menampilkannya pada layar.
    def use_hint(self):
        if not self.game_active or self.submitting or self.engine is None:
            return
        waktu_sebelum = self.remaining_time
        hasil = self.engine.use_hint()
        self.sync_engine_state()
        if not isinstance(hasil, dict):
            hasil = {}
        if hasil.get("success", False):
            self.perbarui_tombol_hint()
            self.update_status()
            selisih = waktu_sebelum - self.remaining_time
            if selisih > 0:
                self.tampilkan_efek(f"-{selisih} DETIK", "gold")
            self.tampilkan_kotak_hint(
                self.hints_used, str(hasil.get("hint", "Petunjuk tidak tersedia."))
            )
        else:
            self.show_notice("Petunjuk tidak tersedia",
                             str(hasil.get("hint", "Belum ada petunjuk untuk soal ini.")), "gold")

    # Mengakhiri permainan, mengambil hasil akhir,
    # dan menampilkan halaman hasil.
    def finish_game(self):
        self.transition_job = None
        if self.result_saved:
            return
        self.game_active = False
        self.submitting = False
        self.stop_timer()
        self.sync_engine_state()
        if self.lives <= 0:
            self.result_reason = "nyawa"
        elif self.remaining_time <= 0:
            self.result_reason = "waktu"
        else:
            self.result_reason = "menang"
        hasil_akhir = self.engine.get_final_result()
        self.result_saved = True
        total_skor = hasil_akhir.get("score", hasil_akhir.get("skor_dasar", 0) + hasil_akhir.get("speed_points", 0))
        nilai = hasil_akhir.get("grade", "D")
        self.filter_pembahasan = "SEMUA"
        self.show_result_page(total_skor, nilai, hasil_akhir)

    # ------------------------------------------------------- hasil & pembahasan

    def gulir_ke_pembahasan(self):
        if not self.hidup(self.result_scroll_canvas) or not self.hidup(self.review_anchor):
            return
        self.root.update_idletasks()
        bbox = self.result_scroll_canvas.bbox("all")
        if not bbox or bbox[3] <= 1:
            return
        y_target = max(0, self.review_anchor.winfo_y() - 12)
        self.result_scroll_canvas.yview_moveto(min(1.0, y_target / bbox[3]))

    def gulir_ke_atas_laporan(self):
        if self.hidup(self.result_scroll_canvas):
            self.result_scroll_canvas.yview_moveto(0.0)

    def _buat_lencana_status(self, parent, teks, warna_key):
        c = self.c
        warna = c.get(warna_key, warna_key)
        latar = parent.cget("bg")
        isi_pill = mix(latar, warna, 0.18)
        kanvas = tk.Canvas(parent, height=24, bg=latar, highlightthickness=0, bd=0)
        probe = kanvas.create_text(0, 0, text=teks, anchor="nw", font=(FONT, 8, "bold"))
        box = kanvas.bbox(probe)
        kanvas.delete(probe)
        lebar = ((box[2] - box[0]) if box else len(teks) * 7) + 22
        kanvas.configure(width=lebar)
        rounded_shape(kanvas, 1, 1, lebar - 2, 22, 11, fill=isi_pill, outline=warna, width=1)
        kanvas.create_text(lebar / 2, 12, text=teks, fill=warna, font=(FONT, 8, "bold"))
        return kanvas

    def ganti_filter_pembahasan(self, kategori):
        if self.filter_pembahasan == kategori:
            return
        self.filter_pembahasan = kategori
        c = self.c
        for nama, btn in self.review_filter_buttons.items():
            if self.hidup(btn):
                gaya = button_style(
                    c, "optionon" if nama == kategori else "secondary", btn.cget("bg"))
                btn.set_style(gaya)
        self.render_daftar_pembahasan()
        if self.hidup(self.result_scroll_canvas):
            self.root.update_idletasks()
            self.result_scroll_canvas.configure(
                scrollregion=self.result_scroll_canvas.bbox("all")
            )

    def render_daftar_pembahasan(self):
        if not self.hidup(self.review_list_frame):
            return
        for w in self.review_list_frame.winfo_children():
            w.destroy()

        kategori = self.filter_pembahasan
        if kategori == "BENAR":
            items = [x for x in self.review_items if x.get("is_correct")]
        elif kategori == "SALAH":
            items = [x for x in self.review_items if not x.get("is_correct")]
        else:
            items = list(self.review_items)

        if not items:
            luar_kosong, box_kosong = self.rounded_panel(
                self.review_list_frame, "panel", radius=18, tinggi=68, inset=16
            )
            luar_kosong.pack(fill="x", pady=6)
            self.label(
                box_kosong,
                "Tidak ada soal pada kategori filter ini.",
                10, "muted"
            ).pack(anchor="w")
            return

        c = self.c
        for item in items:
            benar = bool(item.get("is_correct"))
            terjawab = bool(item.get("terjawab", True))
            level_item = str(item.get("level", self.level)).lower()

            if benar:
                warna_status = "green"
                teks_status = "✓  BENAR"
            elif terjawab:
                warna_status = "red"
                teks_status = "✕  SALAH"
            else:
                warna_status = "muted"
                teks_status = "•  TIDAK DIJAWAB"

            luar_k, kartu = self.rounded_panel(
                self.review_list_frame, "panel", radius=22, tinggi=None,
                border=warna_status if terjawab else "border", inset=18
            )
            luar_k.pack(fill="x", pady=(0, 14))

            # Baris Header Kartu: Nomor Soal, ID, Status Pill, dan Meta Waktu/Hint
            hdr = self.frame(kartu)
            hdr.pack(fill="x", pady=(0, 10))
            nomor = int(item.get("nomor", 1))
            kode_id = str(item.get("id", f"S{nomor}")).upper()
            self.label(hdr, f"SOAL {nomor:02d}", 9, "blue", "bold").pack(side="left")
            self.label(hdr, f"  ({kode_id})", 9, "muted", "bold").pack(side="left", padx=(0, 10))
            self._buat_lencana_status(hdr, teks_status, warna_status).pack(side="left")

            info_kanan = []
            if item.get("waktu") is not None:
                info_kanan.append(f"Waktu: {item['waktu']} dtk")
            if terjawab:
                info_kanan.append("Pakai petunjuk" if item.get("hint_dipakai") else "Mandiri tanpa petunjuk")
            if info_kanan:
                self.label(hdr, "   ·   ".join(info_kanan), 8, "muted").pack(side="right")

            # Pertanyaan & Cuplikan Kode Soal
            teks_soal = str(item.get("question", ""))
            kepala, _pisah, sisa = teks_soal.partition("\n")
            lbl_tanya = self.label(
                kartu, kepala, 12, "white", "bold", justify="left", anchor="w", wraplength=760
            )
            lbl_tanya.pack(fill="x", pady=(0, 8))
            self.bungkus_teks(kartu, lbl_tanya, margin=12)

            if sisa.strip():
                self.code_block(kartu, sisa.strip("\n"), "white", size=9).pack(fill="x", pady=(0, 8))

            snippet = str(item.get("code_snippet", "") or "").strip("\n")
            if snippet.strip():
                self.code_block(kartu, rapikan_kode_awal(snippet), "white", size=9).pack(
                    fill="x", pady=(0, 10))

            # Perbandingan Jawaban User vs Kunci Jawaban / Kode Solusi
            grid = self.frame(kartu)
            grid.pack(fill="x", pady=(2, 10))
            grid.grid_columnconfigure(0, weight=1, uniform="rev")
            grid.grid_columnconfigure(1, weight=1, uniform="rev")

            kol_user = self.frame(grid)
            kol_user.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
            judul_user = "Jawabanmu" if level_item == "noob" else "Kodemu"
            self.label(kol_user, judul_user, 9, warna_status, "bold").pack(anchor="w", pady=(0, 4))
            jwb_user = str(item.get("user_answer", "")).strip() or "(Kosong)"
            self.code_block(
                kol_user, jwb_user,
                "green" if benar else ("red" if terjawab else "muted"), size=9
            ).pack(fill="x")

            kol_kunci = self.frame(grid)
            kol_kunci.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
            judul_kunci = "Kunci jawaban" if level_item == "noob" else "Solusi referensi"
            self.label(kol_kunci, judul_kunci, 9, "green", "bold").pack(anchor="w", pady=(0, 4))
            kunci_teks = str(item.get("kunci_jawaban", "")).strip() or "-"
            self.code_block(kol_kunci, kunci_teks, "green", size=9).pack(fill="x")

            # Target Keluaran / Daftar Test Cases (khusus Pro & Hacker)
            info_uji = str(item.get("info_pengujian", "")).strip()
            if info_uji and level_item in ("pro", "hacker"):
                judul_uji = "Target keluaran" if level_item == "pro" else "Pengujian fungsi (test cases)"
                self.label(kartu, judul_uji, 8, "blue", "bold").pack(anchor="w", pady=(0, 4))
                self.code_block(kartu, info_uji, "blue", size=9).pack(fill="x", pady=(0, 10))

            # Kotak Pembahasan Utama (dari field explanation pada questions.json)
            luar_p, box_p = self.rounded_panel(
                kartu, "panel2", radius=14, tinggi=None, border=c["border"], inset=12
            )
            luar_p.pack(fill="x")

            pembahasan_row = self.frame(box_p)
            pembahasan_row.pack(fill="x")
            tk.Frame(pembahasan_row, bg=c[warna_status], width=3).pack(
                side="left", fill="y", padx=(0, 10), pady=2
            )

            teks_wrap = self.frame(pembahasan_row)
            teks_wrap.pack(side="left", fill="x", expand=True)
            self.label(teks_wrap, "Pembahasan Soal", 9, "gold", "bold").pack(anchor="w", pady=(0, 4))
            lbl_penjelasan = self.label(
                teks_wrap, str(item.get("penjelasan", "")), 10, "white",
                justify="left", anchor="w", wraplength=720
            )
            lbl_penjelasan.pack(fill="x")
            self.bungkus_teks(teks_wrap, lbl_penjelasan, margin=12)

        # Baris Navigasi Bawah Pembahasan
        bawah_rev = self.frame(self.review_list_frame)
        bawah_rev.pack(fill="x", pady=(6, 0))
        self.button(
            bawah_rev, "Kembali ke atas  ↑", self.gulir_ke_atas_laporan,
            "secondary", height=34, size=9, padx=16
        ).pack(side="right")

    def show_result_page(self, total_skor, nilai, hasil):
        halaman = self.mulai_halaman("result", nav_aktif="dashboard")
        self.last_result = (total_skor, nilai, hasil)

        scroll_wrap, isi, kanvas = self.buat_area_scroll(
            halaman, "background", padx=40, pady=30
        )
        scroll_wrap.pack(fill="both", expand=True)
        self.result_scroll_canvas = kanvas

        menang = hasil.get("status_misi") == "SELESAI" if "status_misi" in hasil else (self.result_reason == "menang")
        warna_status = "green" if menang else "red"
        if menang:
            judul_hasil = "Misi Berhasil"
            ringkasan = (f"Semua soal selesai. Sisa {self.lives} nyawa dan "
                         f"{self.format_waktu(self.remaining_time)} waktu.")
        else:
            sebab = "Nyawa Habis" if self.result_reason == "nyawa" else "Waktu Habis"
            judul_hasil = f"Misi Gagal — {sebab}"
            ringkasan = (f"{self.correct_answers} dari {self.total_questions} soal terjawab benar "
                         f"sebelum {'nyawa habis' if self.result_reason == 'nyawa' else 'waktu habis'}. "
                         "Pelajari pembahasan di bawah untuk meningkatkan skormu.")

        self.label(isi, "Laporan misi", 9, "muted", "bold").pack(anchor="w")
        kepala = self.frame(isi)
        kepala.pack(fill="x", pady=(6, 18))
        lencana = tk.Canvas(kepala, width=52, height=52, bg=kepala.cget("bg"),
                            highlightthickness=0, bd=0)
        lencana.pack(side="left", padx=(0, 16))
        warna_lencana = self.c[warna_status]
        lencana.create_oval(2, 2, 50, 50, fill=mix(self.c["background"], warna_lencana, 0.18),
                            outline=warna_lencana, width=2)
        if menang:
            lencana.create_line(15, 27, 23, 35, 37, 18, fill=warna_lencana, width=4,
                                capstyle="round", joinstyle="round")
        else:
            lencana.create_line(17, 17, 35, 35, fill=warna_lencana, width=4, capstyle="round")
            lencana.create_line(35, 17, 17, 35, fill=warna_lencana, width=4, capstyle="round")
        teks_hasil = self.frame(kepala)
        teks_hasil.pack(side="left")
        self.label(teks_hasil, judul_hasil, 26, warna_status, "bold").pack(anchor="w")
        self.label(teks_hasil, ringkasan, 10, "muted").pack(anchor="w", pady=(2, 0))

        rekor_baru = bool(hasil.get("is_new_high_score"))
        tinggi_panel = 286 if rekor_baru else 260
        luar, panel = self.rounded_panel(
            isi, "panel", radius=26, tinggi=tinggi_panel, inset=20,
            border="gold" if menang else "red")
        luar.pack(fill="x")
        if rekor_baru:
            rekor_lama = hasil.get("rekor_sebelumnya", 0)
            teks_rekor = (f"★  REKOR PRIBADI BARU (Mengalahkan {rekor_lama} poin)"
                          if rekor_lama > 0 else "★  REKOR PRIBADI BARU")
            self.label(panel, teks_rekor, 9, "gold", "bold").pack(pady=(2, 0))
        self.label(panel, "Total skor akhir", 9, "gold", "bold").pack(pady=(8, 2))
        self.label(panel, str(total_skor), 54, "gold" if menang else "white", "bold").pack()
        self.label(panel, "poin", 9, "muted").pack(pady=(0, 14))

        akurasi = hasil.get("akurasi")
        if akurasi is None:
            akurasi = round(self.correct_answers / self.total_questions * 100) if self.total_questions else 0
        rata_waktu = hasil.get("rata_rata_waktu")
        if rata_waktu is None:
            rata_waktu = round(sum(self.waktu_jawab) / len(self.waktu_jawab), 1) if self.waktu_jawab else 0

        statistik = self.frame(panel)
        statistik.pack(fill="x")
        data = (
            ("Pilot", hasil.get("username", self.username)),
            ("Level", str(hasil.get("level", self.level)).upper()),
            ("Nilai", nilai),
            ("Akurasi", f"{akurasi}%"),
            ("Kombo terbaik", str(hasil.get("max_streak", self.max_streak))),
        )
        for i, (judul, nilai_stat) in enumerate(data):
            statistik.grid_columnconfigure(i * 2, weight=1)
            sel = self.frame(statistik)
            sel.grid(row=0, column=i * 2, sticky="ew")
            self.label(sel, judul, 8, "muted", "bold").pack()
            self.label(sel, str(nilai_stat), 12, "white", "bold").pack(pady=(4, 0))
            if i < len(data) - 1:
                tk.Frame(statistik, bg=self.c["border"], width=1).grid(
                    row=0, column=i * 2 + 1, sticky="ns", pady=4)

        luar2, rincian = self.rounded_panel(isi, "panel", radius=22, tinggi=118, inset=16)
        luar2.pack(fill="x", pady=(14, 0))
        teks_rincian = (
            f"Skor dasar {hasil.get('skor_dasar', 0)}   ·   Poin bonus & kecepatan {hasil.get('speed_points', 0)}"
            f"   ·   Rata-rata waktu {rata_waktu} detik"
            f"   ·   Petunjuk dipakai {hasil.get('hints_used', self.hints_used)}/{HINT_LIMIT}"
        )
        if hasil.get("bonus_nyawa_utuh", 0):
            teks_rincian += f"   ·   Bonus nyawa utuh +{hasil['bonus_nyawa_utuh']}"
        self.label(rincian, teks_rincian, 9, "muted").pack(anchor="w")
        salah = hasil.get("soal_salah", self.soal_salah)
        teks_salah = ", ".join(str(item) for item in salah) if salah else "Tidak ada"
        self.label(rincian, f"Soal yang salah: {teks_salah}", 9, "muted").pack(anchor="w", pady=(8, 0))

        aksi = self.frame(isi)
        aksi.pack(fill="x", pady=20)
        self.button(aksi, "Kembali ke dashboard", self.show_dashboard, "primary", height=40).pack(side="left")
        self.button(aksi, "Lihat papan peringkat", self.show_leaderboard, "secondary", height=40).pack(
            side="left", padx=10)
        self.button(aksi, "Pembahasan soal  ↓", self.gulir_ke_pembahasan, "gold", height=40, glow=False).pack(
            side="right")

        # ---------------- Section Pembahasan Soal ----------------
        self.review_items = hasil.get("pembahasan", [])
        if self.review_items:
            tk.Frame(isi, bg=self.c["border"], height=1).pack(fill="x", pady=(6, 20))
            kepala_rev = self.frame(isi)
            kepala_rev.pack(fill="x", pady=(0, 12))
            self.review_anchor = kepala_rev

            judul_rev = self.frame(kepala_rev)
            judul_rev.pack(side="left")
            self.label(judul_rev, "Evaluasi pembelajaran", 9, "blue", "bold").pack(anchor="w")
            self.label(judul_rev, "Pembahasan soal", 20, "white", "bold").pack(anchor="w", pady=(2, 0))

            jml_semua = len(self.review_items)
            jml_benar = sum(1 for x in self.review_items if x.get("is_correct"))
            jml_salah = jml_semua - jml_benar

            tab_rev = self.frame(kepala_rev)
            tab_rev.pack(side="right", anchor="s")
            self.review_filter_buttons = {}
            for kat, teks_tab in (
                ("SEMUA", f"SEMUA  {jml_semua}"),
                ("BENAR", f"BENAR  {jml_benar}"),
                ("SALAH", f"SALAH  {jml_salah}"),
            ):
                gaya = button_style(
                    self.c, "optionon" if kat == self.filter_pembahasan else "secondary",
                    tab_rev.cget("bg")
                )
                btn = self.button(
                    tab_rev, teks_tab, lambda k=kat: self.ganti_filter_pembahasan(k),
                    style=gaya, height=32, size=9, padx=14, glow=False
                )
                btn.pack(side="left", padx=(6, 0))
                self.review_filter_buttons[kat] = btn

            self.review_list_frame = self.frame(isi)
            self.review_list_frame.pack(fill="x", pady=(4, 10))
            self.render_daftar_pembahasan()

        self.tampilkan_halaman_shell(halaman)

    # ------------------------------------------------------------ leaderboard

    def ganti_filter_peringkat(self, nama):
        if self.filter_peringkat == nama:
            return
        self.filter_peringkat = nama
        c = self.c
        for key, btn in self.lb_filter_buttons.items():
            if self.hidup(btn):
                gaya = button_style(
                    c, "optionon" if key == nama else "secondary", btn.cget("bg"))
                btn.set_style(gaya)
        self.perbarui_tabel_peringkat()
        if self.hidup(self.lb_scroll_canvas):
            self.lb_scroll_canvas.yview_moveto(0)

    def perbarui_tabel_peringkat(self):
        if not self.hidup(self.lb_tabel):
            return
        for w in self.lb_tabel.winfo_children():
            w.destroy()

        c = self.c
        semua = sorted(self.load_leaderboard(), key=self.total_skor_pemain, reverse=True)
        if self.filter_peringkat not in dict(FILTER_PERINGKAT):
            self.filter_peringkat = "NOOB"
        kunci_aktif = dict(FILTER_PERINGKAT)[self.filter_peringkat]
        tampil = [
            item for item in semua
            if str(item.get("level", "")).lower() == kunci_aktif
        ]

        if self.hidup(self.lb_count_label):
            self.lb_count_label.configure(text=f"{len(tampil)} catatan")

        kolom = (
            ("Peringkat", 0.10), ("Nama pilot", 0.25), ("Planet", 0.13),
            ("Skor dasar", 0.13), ("Poin bonus", 0.14), ("Status", 0.14), ("Nilai", 0.11)
        )
        saya = self.username.strip().casefold()
        medali = {1: "gold", 2: "muted", 3: "purple"}
        for nomor, item in enumerate(tampil, start=1):
            nama = str(item.get("username", "Tanpa nama"))
            milik = bool(saya) and nama.strip().casefold() == saya
            status_misi = str(item.get("status_misi", "SELESAI")).upper()
            nilai = (
                f"#{nomor}", nama, str(item.get("level", "-")).upper(),
                str(item.get("skor_dasar", 0)), str(item.get("speed_points", 0)),
                status_misi, str(item.get("grade", "-")),
            )
            if milik:
                pembungkus, baris = self.rounded_panel(
                    self.lb_tabel, "panel2", radius=16, tinggi=48, border="purple", inset=6)
                pembungkus.pack(fill="x", pady=3)
                pad_label = 10
                baris.grid_rowconfigure(0, weight=1)
            else:
                pembungkus = self.frame(self.lb_tabel)
                pembungkus.pack(fill="x")
                baris = self.frame(pembungkus)
                baris.pack(fill="x", padx=6)
                pad_label = 10
            for indeks, (_judul, bobot) in enumerate(kolom):
                baris.grid_columnconfigure(indeks, weight=int(bobot * 100), uniform="lb")
            for indeks, teks in enumerate(nilai):
                if indeks == 0:
                    warna = medali.get(nomor, "white")
                elif indeks == 5:
                    warna = "green" if status_misi == "SELESAI" else "red"
                else:
                    warna = "white"

                if indeks == 1 and milik:
                    sel = self.frame(baris)
                    sel.grid(row=0, column=indeks, sticky="w", padx=pad_label)
                    self.label(sel, teks, 10, "gold", "bold").pack(side="left")
                    self.label(sel, "  kamu", 8, "gold").pack(side="left")
                    continue
                self.label(baris, teks, 10, warna, "bold" if indeks in (0, 5, 6) else "normal").grid(
                    row=0, column=indeks, sticky="w", padx=pad_label,
                    pady=0 if milik else 10)
            if not milik:
                tk.Frame(self.lb_tabel, bg=c["border"], height=1).pack(fill="x", padx=6)
        if not tampil:
            pesan = f"Belum ada catatan untuk planet {self.filter_peringkat}."
            self.label(self.lb_tabel, pesan, 10, "muted").pack(anchor="w", padx=16, pady=16)

    def show_leaderboard(self):
        halaman = self.mulai_halaman("leaderboard")
        c = self.c
        isi = self.frame(halaman, "background")
        isi.pack(fill="both", expand=True, padx=34, pady=28)

        self.label(isi, "Peringkat galaksi", 9, "muted", "bold").pack(anchor="w")
        self.label(isi, "Papan peringkat", 25, "white", "bold").pack(anchor="w", pady=(4, 14))

        semua = self.load_leaderboard()
        if self.filter_peringkat not in dict(FILTER_PERINGKAT):
            self.filter_peringkat = "NOOB"

        tab = self.frame(isi)
        tab.pack(fill="x", pady=(0, 12))
        self.lb_filter_buttons = {}
        for nama, kunci in FILTER_PERINGKAT:
            jumlah = sum(1 for item in semua if str(item.get("level", "")).lower() == kunci)
            gaya = button_style(
                c, "optionon" if nama == self.filter_peringkat else "secondary", tab.cget("bg"))
            btn = self.button(tab, f"{nama}  {jumlah}", lambda n=nama: self.ganti_filter_peringkat(n),
                              style=gaya, height=34, size=9, padx=16, glow=False)
            btn.pack(side="left", padx=(0, 8))
            self.lb_filter_buttons[nama] = btn
        self.lb_count_label = self.label(tab, "0 catatan", 9, "muted")
        self.lb_count_label.pack(side="right")

        aksi = self.frame(isi)
        aksi.pack(side="bottom", fill="x", pady=(14, 0))
        self.button(aksi, "Kembali ke dashboard", self.show_dashboard, "secondary").pack(anchor="w")

        luar, tabel_isi = self.rounded_panel(isi, "panel", radius=24, tinggi=300, inset=14)
        luar.pack(fill="both", expand=True)
        tabel_isi.grid_rowconfigure(1, weight=1)
        tabel_isi.grid_columnconfigure(0, weight=1)

        kolom = (
            ("Peringkat", 0.10), ("Nama pilot", 0.25), ("Planet", 0.13),
            ("Skor dasar", 0.13), ("Poin bonus", 0.14), ("Status", 0.14), ("Nilai", 0.11)
        )
        kepala = self.frame(tabel_isi)
        kepala.grid(row=0, column=0, sticky="ew", padx=6)
        for indeks, (judul, bobot) in enumerate(kolom):
            kepala.grid_columnconfigure(indeks, weight=int(bobot * 100), uniform="lb")
            self.label(kepala, judul.upper(), 8, "muted", "bold").grid(
                row=0, column=indeks, sticky="w", padx=10, pady=(2, 10))

        scroll_wrap, tabel, kanvas = self.buat_area_scroll(tabel_isi, c["panel"])
        scroll_wrap.grid(row=1, column=0, sticky="nsew")
        self.lb_tabel = tabel
        self.lb_scroll_canvas = kanvas
        self.perbarui_tabel_peringkat()

        self.tampilkan_halaman_shell(halaman)

    # ------------------------------------------------------------ pencapaian

    def show_achievement(self):
        halaman = self.mulai_halaman("achievement")

        scroll_wrap, isi, _kanvas = self.buat_area_scroll(
            halaman, "background", padx=36, pady=28
        )
        scroll_wrap.pack(fill="both", expand=True)

        self.label(isi, "Catatan pilot", 9, "muted", "bold").pack(anchor="w")
        self.label(isi, "Pencapaian", 25, "white", "bold").pack(anchor="w", pady=(4, 16))

        nama_key = self.username.strip().casefold()
        entries = [
            item for item in self.load_leaderboard()
            if nama_key and str(item.get("username", "")).strip().casefold() == nama_key
        ]
        misi_tuntas = [
            item for item in entries
            if str(item.get("status_misi", "SELESAI")).upper() == "SELESAI"
        ]
        total_misi = len(misi_tuntas)
        total_skor = sum(self.total_skor_pemain(item) for item in entries)
        tanpa_hint = any(
            str(item.get("status_misi", "SELESAI")).upper() == "SELESAI"
            and item.get("hints_used", 0) == 0
            for item in entries
        )
        daftar = (
            ("Kontak pertama", "Tuntaskan misi pertamamu hingga selesai.", total_misi >= 1),
            ("Penjelajah galaksi", "Tuntaskan lima misi hingga selesai.", total_misi >= 5),
            ("Pilot mandiri", "Selesaikan satu misi penuh tanpa menggunakan petunjuk.", tanpa_hint),
            ("Pengumpul bintang", "Kumpulkan 100 poin total.", total_skor >= 100),
            ("Legenda kosmik", "Kumpulkan 500 poin total.", total_skor >= 500),
        )
        luar, panel = self.rounded_panel(isi, "panel", radius=24, tinggi=445, inset=18)
        luar.pack(fill="x")
        for indeks, (judul, deskripsi, terbuka) in enumerate(daftar):
            if indeks:
                tk.Frame(panel, bg=self.c["border"], height=1).pack(fill="x")
            baris = self.frame(panel)
            baris.pack(fill="x", pady=12)
            ikon = tk.Canvas(baris, width=30, height=30, bg=baris.cget("bg"),
                             highlightthickness=0, bd=0)
            ikon.pack(side="left", padx=(0, 14))
            warna = self.c["gold"] if terbuka else self.c["muted"]
            ikon.create_polygon(15, 3, 27, 15, 15, 27, 3, 15, outline=warna,
                                fill=warna if terbuka else "", width=2)
            teks = self.frame(baris)
            teks.pack(side="left")
            self.label(teks, judul, 11, "gold" if terbuka else "white", "bold").pack(anchor="w")
            self.label(teks, deskripsi, 9, "muted").pack(anchor="w", pady=(2, 0))
            self.label(baris, "Terbuka" if terbuka else "Terkunci", 9,
                       "gold" if terbuka else "muted", "bold").pack(side="right")
        if not self.username:
            self.label(isi, "Isi username lewat Mulai misi untuk melacak pencapaianmu.",
                       9, "muted").pack(anchor="w", pady=(12, 0))
        self.button(isi, "Kembali ke dashboard", self.show_dashboard, "secondary").pack(
            anchor="w", pady=18)

        self.tampilkan_halaman_shell(halaman)

    # ------------------------------------------------------------------ tentang

    def show_about(self):
        halaman = self.mulai_halaman("about")

        scroll_wrap, isi, _kanvas = self.buat_area_scroll(
            halaman, "background", padx=38, pady=30
        )
        scroll_wrap.pack(fill="both", expand=True)

        self.label(isi, "Informasi proyek", 9, "muted", "bold").pack(anchor="w")
        self.label(isi, "Tentang PyChallenge", 26, "white", "bold").pack(anchor="w", pady=(4, 18))

        luar, panel = self.rounded_panel(isi, "panel", radius=26, tinggi=410, inset=22)
        luar.pack(fill="x")
        self.label(panel, "Perbatasan Kosmik", 19, "blue", "bold").pack(anchor="w", pady=(4, 10))
        deskripsi = self.label(
            panel,
            "PyChallenge adalah aplikasi permainan kuis interaktif pemrograman Python. Pemain "
            "menjelajahi tiga planet dengan tingkat kesulitan bertahap, menguji kode secara langsung, "
            "dan mengumpulkan skor berdasarkan akurasi serta kecepatan.",
            10, "white", justify="left", anchor="w", wraplength=700
        )
        deskripsi.pack(fill="x", pady=(0, 18))
        self.bungkus_teks(panel, deskripsi)
        self.label(panel, "Fitur utama aplikasi", 9, "gold", "bold").pack(anchor="w", pady=(0, 8))
        for item in (
            "Tiga tingkat kesulitan berjenjang: Noob (Pilihan Ganda), Pro (Perbaikan Kode), dan Hacker (Fungsi & Test Case).",
            "Lima soal acak per sesi yang bebas pengulangan antaronde agar setiap misi terasa baru.",
            "Editor kode dengan nomor baris, pewarnaan sintaks, auto-indent, uji kode (F5), dan proteksi infinite loop.",
            "Penilaian adil: skor dasar per level, bonus kecepatan, bonus mandiri tanpa petunjuk, kombo 3x, dan bonus nyawa utuh.",
            "Pembahasan soal lengkap di akhir misi, penyimpanan riwayat ke JSON, papan peringkat per level, pencapaian, dan mode gelap/terang.",
        ):
            self.label(panel, f"—  {item}", 10, "muted").pack(anchor="w", pady=3)
        self.button(isi, "Kembali ke dashboard", self.show_dashboard, "secondary").pack(
            anchor="w", pady=20)

        self.tampilkan_halaman_shell(halaman)