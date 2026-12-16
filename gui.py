import ctypes
import tkinter as tk
from tkinter import ttk, messagebox
import tkinter.font as tkfont

from tracker import ReadingTracker
from storage import BookStorage


# Improve font sharpness on Windows High-DPI displays
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass


class ReadingApp:

    # ==========================================
    # MODERN PROFESSIONAL PALETTE
    # ==========================================
    SIDEBAR_BG = "#0F172A"
    SIDEBAR_HOVER = "#1E293B"
    SIDEBAR_ACTIVE = "#1E293B"
    SIDEBAR_TEXT = "#CBD5E1"
    SIDEBAR_MUTED = "#64748B"

    TOPBAR_BG = "#FFFFFF"
    BG = "#F8FAFC"
    CARD_BG = "#FFFFFF"
    SUBTLE_BG = "#F1F5F9"
    BORDER = "#E2E8F0"

    PRIMARY = "#2563EB"
    PRIMARY_HOVER = "#1D4ED8"
    PRIMARY_SOFT = "#EFF6FF"

    NAVY = "#0F172A"
    NAVY_HOVER = "#1E293B"

    TEXT_DARK = "#0F172A"
    TEXT_BODY = "#334155"
    TEXT_MUTED = "#64748B"

    SUCCESS = "#059669"
    SUCCESS_SOFT = "#ECFDF5"
    INDIGO = "#4F46E5"
    WARNING = "#D97706"
    WARNING_SOFT = "#FFFBEB"
    DANGER = "#DC2626"

    def __init__(self, root):
        self.root = root
        self.root.title("Reading Challenge — Personal Reading Dashboard")
        self.root.geometry("1380x860")
        self.root.minsize(1040, 680)
        self.root.configure(bg=self.BG)

        self.tracker = ReadingTracker()
        self.storage = BookStorage()

        # Load saved books and reading goals on startup
        self.tracker.books = self.storage.load_books()
        saved_book_target, saved_page_target = self.storage.load_goals()

        if saved_book_target is not None and saved_page_target is not None:
            try:
                self.tracker.set_reading_goals(
                    int(saved_book_target),
                    int(saved_page_target)
                )
            except (ValueError, TypeError):
                self.tracker.book_goal = None
                self.tracker.page_goal = None

        self.zoom = 1.0
        self.active_nav = None
        self.nav_items = {}

        self.search_var = tk.StringVar()
        self.filter_var = tk.StringVar(value="All")
        self.filter_buttons = {}

        self.create_fonts()
        self.setup_styles()
        self.build_layout()

        # Show restored goal targets in their input fields
        if self.tracker.book_goal and self.tracker.page_goal:
            self.book_goal_entry.insert(0, str(self.tracker.book_goal.target))
            self.page_goal_entry.insert(0, str(self.tracker.page_goal.target))

        # Live search updates
        self.search_var.trace_add("write", lambda *_: self.refresh_table())

        # Mouse wheel & keyboard bindings
        self.root.bind_all("<MouseWheel>", self.mouse_scroll)
        self.root.bind_all("<Button-4>", self.linux_scroll)
        self.root.bind_all("<Button-5>", self.linux_scroll)
        self.root.bind_all("<Prior>", self.page_up)
        self.root.bind_all("<Next>", self.page_down)
        self.root.bind_all("<Control-plus>", self.zoom_in)
        self.root.bind_all("<Control-equal>", self.zoom_in)
        self.root.bind_all("<Control-minus>", self.zoom_out)
        self.root.bind_all("<Control-0>", self.reset_zoom)

        self.set_active_nav("Dashboard")
        self.change_zoom()
        self.refresh_table()
        self.update_stats()
        self.show_books()

    # ==========================================
    # FONTS & ZOOM
    # ==========================================

    def create_fonts(self):
        self.font_brand = tkfont.Font(family="Segoe UI", size=14, weight="bold")
        self.font_title = tkfont.Font(family="Segoe UI", size=18, weight="bold")
        self.font_heading = tkfont.Font(family="Segoe UI", size=12, weight="bold")
        self.font_subheading = tkfont.Font(family="Segoe UI", size=10, weight="bold")
        self.font_normal = tkfont.Font(family="Segoe UI", size=10)
        self.font_small = tkfont.Font(family="Segoe UI", size=9)
        self.font_micro = tkfont.Font(family="Segoe UI", size=8, weight="bold")
        self.font_button = tkfont.Font(family="Segoe UI", size=9, weight="bold")
        self.font_stat = tkfont.Font(family="Segoe UI", size=22, weight="bold")
        self.font_mono = tkfont.Font(family="Consolas", size=9)

    def change_zoom(self):
        f = self.zoom
        self.font_brand.configure(size=max(11, int(14 * f)))
        self.font_title.configure(size=max(14, int(18 * f)))
        self.font_heading.configure(size=max(10, int(12 * f)))
        self.font_subheading.configure(size=max(8, int(10 * f)))
        self.font_normal.configure(size=max(8, int(10 * f)))
        self.font_small.configure(size=max(7, int(9 * f)))
        self.font_micro.configure(size=max(7, int(8 * f)))
        self.font_button.configure(size=max(8, int(9 * f)))
        self.font_stat.configure(size=max(15, int(22 * f)))
        self.font_mono.configure(size=max(8, int(9 * f)))

        self.zoom_label.config(text=f"{int(self.zoom * 100)}%")

        self.style.configure(
            "Library.Treeview",
            rowheight=max(32, int(40 * f)),
            font=self.font_normal
        )
        self.style.configure(
            "Library.Treeview.Heading",
            font=self.font_micro
        )
        self.root.update_idletasks()

    def zoom_in(self, event=None):
        self.zoom = min(1.4, round(self.zoom + 0.1, 1))
        self.change_zoom()
        return "break"

    def zoom_out(self, event=None):
        self.zoom = max(0.8, round(self.zoom - 0.1, 1))
        self.change_zoom()
        return "break"

    def reset_zoom(self, event=None):
        self.zoom = 1.0
        self.change_zoom()
        return "break"

    # ==========================================
    # TTK STYLES
    # ==========================================

    def setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.style.configure(
            "Library.Treeview",
            background=self.CARD_BG,
            foreground=self.TEXT_DARK,
            fieldbackground=self.CARD_BG,
            rowheight=40,
            borderwidth=0,
            relief="flat"
        )
        self.style.configure(
            "Library.Treeview.Heading",
            background=self.SUBTLE_BG,
            foreground=self.TEXT_MUTED,
            padding=(12, 10),
            relief="flat",
            borderwidth=0
        )
        self.style.map(
            "Library.Treeview.Heading",
            background=[("active", "#E2E8F0")]
        )
        self.style.map(
            "Library.Treeview",
            background=[("selected", self.PRIMARY_SOFT)],
            foreground=[("selected", self.PRIMARY)]
        )

        self.style.configure(
            "GoalBlue.Horizontal.TProgressbar",
            troughcolor=self.SUBTLE_BG,
            background=self.PRIMARY,
            borderwidth=0,
            thickness=8
        )
        self.style.configure(
            "GoalGreen.Horizontal.TProgressbar",
            troughcolor=self.SUBTLE_BG,
            background=self.SUCCESS,
            borderwidth=0,
            thickness=8
        )

        self.style.configure(
            "Vertical.TScrollbar",
            troughcolor=self.BG,
            background="#CBD5E1",
            borderwidth=0,
            arrowsize=12
        )

    # ==========================================
    # MAIN SHELL LAYOUT
    # ==========================================

    def build_layout(self):
        shell = tk.Frame(self.root, bg=self.BG)
        shell.pack(fill="both", expand=True)

        # Left Navigation Sidebar
        self.sidebar = tk.Frame(shell, bg=self.SIDEBAR_BG, width=240)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self.create_sidebar()

        # Right Main Column (Topbar + Scrollable Workspace + Statusbar)
        right_shell = tk.Frame(shell, bg=self.BG)
        right_shell.pack(side="left", fill="both", expand=True)

        self.create_topbar(right_shell)
        self.create_workspace(right_shell)
        self.create_statusbar(right_shell)

    def create_sidebar(self):
        # Brand Block
        brand = tk.Frame(self.sidebar, bg=self.SIDEBAR_BG)
        brand.pack(fill="x", padx=20, pady=(24, 20))

        badge = tk.Frame(brand, bg=self.PRIMARY, width=34, height=34)
        badge.pack(side="left")
        badge.pack_propagate(False)
        tk.Label(
            badge, text="R", bg=self.PRIMARY, fg="#FFFFFF",
            font=self.font_brand
        ).pack(expand=True)

        brand_text = tk.Frame(brand, bg=self.SIDEBAR_BG)
        brand_text.pack(side="left", padx=12)
        tk.Label(
            brand_text, text="ReadingHub", bg=self.SIDEBAR_BG,
            fg="#FFFFFF", font=self.font_brand
        ).pack(anchor="w")
        tk.Label(
            brand_text, text="CHALLENGE TRACKER", bg=self.SIDEBAR_BG,
            fg=self.SIDEBAR_MUTED, font=self.font_micro
        ).pack(anchor="w")

        tk.Frame(self.sidebar, bg="#1E293B", height=1).pack(fill="x", padx=16, pady=(0, 18))

        tk.Label(
            self.sidebar, text="MENU", bg=self.SIDEBAR_BG,
            fg=self.SIDEBAR_MUTED, font=self.font_micro
        ).pack(anchor="w", padx=22, pady=(0, 8))

        nav_list = [
            ("Dashboard", "Dashboard Overview", self.go_top),
            ("Books", "Book Management", self.go_books),
            ("Library", "Reading Library", self.go_library),
            ("Goals", "Reading Goals", self.go_goals),
            ("Results", "Insights & Results", self.go_results),
        ]

        for key, label, cmd in nav_list:
            self.add_sidebar_item(key, label, cmd)

        # Spacer pushing sidebar footer down
        tk.Frame(self.sidebar, bg=self.SIDEBAR_BG).pack(fill="both", expand=True)

        # Compact Sidebar Footer Card
        footer_card = tk.Frame(
            self.sidebar, bg="#1E293B",
            highlightbackground="#334155", highlightthickness=1
        )
        footer_card.pack(fill="x", padx=16, pady=20)

        tk.Label(
            footer_card, text="STORAGE STATUS", bg="#1E293B",
            fg=self.SIDEBAR_MUTED, font=self.font_micro
        ).pack(anchor="w", padx=14, pady=(12, 4))

        self.sidebar_count_lbl = tk.Label(
            footer_card, text="0 books tracked", bg="#1E293B",
            fg="#FFFFFF", font=self.font_subheading
        )
        self.sidebar_count_lbl.pack(anchor="w", padx=14)

        tk.Label(
            footer_card, text="data/books.csv", bg="#1E293B",
            fg="#94A3B8", font=self.font_small
        ).pack(anchor="w", padx=14, pady=(2, 12))

    def add_sidebar_item(self, key, text, command):
        row = tk.Frame(self.sidebar, bg=self.SIDEBAR_BG, cursor="hand2")
        row.pack(fill="x", padx=12, pady=2)

        indicator = tk.Frame(row, bg=self.SIDEBAR_BG, width=4)
        indicator.pack(side="left", fill="y")

        lbl = tk.Label(
            row, text=f"  {text}", bg=self.SIDEBAR_BG,
            fg=self.SIDEBAR_TEXT, font=self.font_normal,
            anchor="w", padx=10, pady=11, cursor="hand2"
        )
        lbl.pack(side="left", fill="x", expand=True)

        self.nav_items[key] = (row, indicator, lbl)

        def on_click(_event=None):
            self.set_active_nav(key)
            command()

        def on_enter(_event=None):
            if self.active_nav != key:
                row.config(bg=self.SIDEBAR_HOVER)
                lbl.config(bg=self.SIDEBAR_HOVER, fg="#FFFFFF")

        def on_leave(_event=None):
            if self.active_nav != key:
                row.config(bg=self.SIDEBAR_BG)
                lbl.config(bg=self.SIDEBAR_BG, fg=self.SIDEBAR_TEXT)

        for widget in (row, indicator, lbl):
            widget.bind("<Button-1>", on_click)
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)

    def set_active_nav(self, active_key):
        self.active_nav = active_key
        for key, (row, indicator, lbl) in self.nav_items.items():
            if key == active_key:
                row.config(bg=self.SIDEBAR_ACTIVE)
                indicator.config(bg=self.PRIMARY)
                lbl.config(bg=self.SIDEBAR_ACTIVE, fg="#FFFFFF", font=self.font_subheading)
            else:
                row.config(bg=self.SIDEBAR_BG)
                indicator.config(bg=self.SIDEBAR_BG)
                lbl.config(bg=self.SIDEBAR_BG, fg=self.SIDEBAR_TEXT, font=self.font_normal)

    def create_topbar(self, parent):
        topbar_wrap = tk.Frame(parent, bg=self.TOPBAR_BG)
        topbar_wrap.pack(fill="x")

        topbar = tk.Frame(topbar_wrap, bg=self.TOPBAR_BG, height=70)
        topbar.pack(fill="x", padx=28)
        topbar.pack_propagate(False)

        left = tk.Frame(topbar, bg=self.TOPBAR_BG)
        left.pack(side="left", pady=12)

        tk.Label(
            left, text="Dashboard Overview",
            bg=self.TOPBAR_BG, fg=self.TEXT_DARK, font=self.font_title
        ).pack(anchor="w")
        tk.Label(
            left, text="Manage your reading list, log pages, and stay on target",
            bg=self.TOPBAR_BG, fg=self.TEXT_MUTED, font=self.font_small
        ).pack(anchor="w")

        right = tk.Frame(topbar, bg=self.TOPBAR_BG)
        right.pack(side="right", pady=16)

        # Quick Save CTA in Topbar
        save_btn = self.make_button(
            right, "Save Library", self.save_books, variant="primary", padx=14, pady=7
        )
        save_btn.pack(side="left", padx=(0, 14))

        # Segmented Zoom Pill
        zoom_box = tk.Frame(
            right, bg=self.SUBTLE_BG,
            highlightbackground=self.BORDER, highlightthickness=1
        )
        zoom_box.pack(side="left")

        self.topbar_icon_btn(zoom_box, "−", self.zoom_out).pack(side="left")
        self.zoom_label = tk.Label(
            zoom_box, text="100%", bg=self.SUBTLE_BG,
            fg=self.TEXT_DARK, font=self.font_button, width=5
        )
        self.zoom_label.pack(side="left")
        self.topbar_icon_btn(zoom_box, "+", self.zoom_in).pack(side="left")
        tk.Frame(zoom_box, bg=self.BORDER, width=1).pack(side="left", fill="y", pady=4)
        self.topbar_icon_btn(zoom_box, "Reset", self.reset_zoom).pack(side="left")

        # Bottom divider
        tk.Frame(topbar_wrap, bg=self.BORDER, height=1).pack(fill="x")

    def topbar_icon_btn(self, parent, text, command):
        btn = tk.Button(
            parent, text=text, command=command,
            bg=self.SUBTLE_BG, fg=self.TEXT_BODY,
            activebackground="#E2E8F0", activeforeground=self.TEXT_DARK,
            relief="flat", bd=0, font=self.font_button,
            padx=10, pady=6, cursor="hand2"
        )
        btn.bind("<Enter>", lambda _e: btn.config(bg="#E2E8F0"))
        btn.bind("<Leave>", lambda _e: btn.config(bg=self.SUBTLE_BG))
        return btn

    def create_workspace(self, parent):
        workspace = tk.Frame(parent, bg=self.BG)
        workspace.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(workspace, bg=self.BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(workspace, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.content = tk.Frame(self.canvas, bg=self.BG)
        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.content, anchor="nw"
        )

        self.content.bind("<Configure>", self.update_scroll_region)
        self.canvas.bind("<Configure>", self.resize_canvas_content)

        self.create_dashboard_content()

    def create_statusbar(self, parent):
        wrap = tk.Frame(parent, bg=self.TOPBAR_BG)
        wrap.pack(fill="x", side="bottom")
        tk.Frame(wrap, bg=self.BORDER, height=1).pack(fill="x")

        bar = tk.Frame(wrap, bg=self.TOPBAR_BG, height=30)
        bar.pack(fill="x", padx=24)
        bar.pack_propagate(False)

        self.status_lbl = tk.Label(
            bar, text="Ready • Select a book in the table to quick-fill its title",
            bg=self.TOPBAR_BG, fg=self.TEXT_MUTED, font=self.font_small
        )
        self.status_lbl.pack(side="left", pady=4)

        tk.Label(
            bar, text="Shortcuts: Ctrl + / − Zoom  •  Ctrl + 0 Reset",
            bg=self.TOPBAR_BG, fg=self.SIDEBAR_MUTED, font=self.font_small
        ).pack(side="right", pady=4)

    def set_status(self, message, color=None):
        self.status_lbl.config(text=message, fg=color or self.TEXT_MUTED)

    def update_scroll_region(self, _event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def resize_canvas_content(self, event):
        self.canvas.itemconfigure(self.canvas_window, width=event.width)

    # ==========================================
    # SCROLLING
    # ==========================================

    def _is_scrollable_child(self, widget):
        return widget in (getattr(self, "book_table", None), getattr(self, "output", None))

    def mouse_scroll(self, event):
        if self._is_scrollable_child(event.widget):
            return
        if event.delta:
            direction = -1 if event.delta > 0 else 1
            self.canvas.yview_scroll(direction * 3, "units")
        return "break"

    def linux_scroll(self, event):
        if self._is_scrollable_child(event.widget):
            return
        if event.num == 4:
            self.canvas.yview_scroll(-3, "units")
        elif event.num == 5:
            self.canvas.yview_scroll(3, "units")
        return "break"

    def page_down(self, _event=None):
        self.canvas.yview_scroll(1, "pages")
        return "break"

    def page_up(self, _event=None):
        self.canvas.yview_scroll(-1, "pages")
        return "break"

    def scroll_to(self, widget):
        self.root.update_idletasks()
        y = widget.winfo_y()
        total = max(1, self.content.winfo_height())
        self.canvas.yview_moveto(y / total)

    def go_top(self):
        self.canvas.yview_moveto(0)

    def go_books(self):
        self.scroll_to(self.book_card)

    def go_library(self):
        self.scroll_to(self.library_card)

    def go_goals(self):
        self.scroll_to(self.goal_card)

    def go_results(self):
        self.scroll_to(self.results_card)

    # ==========================================
    # DASHBOARD CONTENT
    # ==========================================

    def create_dashboard_content(self):
        container = tk.Frame(self.content, bg=self.BG)
        container.pack(fill="both", expand=True, padx=28, pady=24)

        # KPI Cards Row (Equal-width 4-column grid)
        kpi_row = tk.Frame(container, bg=self.BG)
        kpi_row.pack(fill="x", pady=(0, 22))
        for col in range(4):
            kpi_row.columnconfigure(col, weight=1, uniform="kpi")

        self.stat_books = self.stat_card(
            kpi_row, 0, "TOTAL BOOKS", "0", "Books in library", self.PRIMARY
        )
        self.stat_pages = self.stat_card(
            kpi_row, 1, "PAGES READ", "0", "Cumulative pages", self.INDIGO
        )
        self.stat_completed = self.stat_card(
            kpi_row, 2, "COMPLETED BOOKS", "0", "Finished 100%", self.SUCCESS
        )
        self.stat_average = self.stat_card(
            kpi_row, 3, "AVERAGE PROGRESS", "0.0%", "Overall completion", self.WARNING
        )

        # Two-Column Workspace
        columns = tk.Frame(container, bg=self.BG)
        columns.pack(fill="both", expand=True)
        columns.columnconfigure(0, weight=4, minsize=340)
        columns.columnconfigure(1, weight=8, minsize=560)

        left_col = tk.Frame(columns, bg=self.BG)
        left_col.grid(row=0, column=0, sticky="new", padx=(0, 18))

        right_col = tk.Frame(columns, bg=self.BG)
        right_col.grid(row=0, column=1, sticky="nsew")

        self.create_book_form(left_col)
        self.create_goal_form(left_col)
        self.create_library(right_col)
        self.create_results(right_col)

    # ==========================================
    # REUSABLE UI COMPONENTS
    # ==========================================

    def stat_card(self, parent, col, title, value, subtitle, accent_color):
        padx = (0, 12) if col < 3 else (0, 0)
        card = tk.Frame(
            parent, bg=self.CARD_BG,
            highlightbackground=self.BORDER, highlightthickness=1
        )
        card.grid(row=0, column=col, sticky="nsew", padx=padx)

        # Top colored accent bar
        tk.Frame(card, bg=accent_color, height=4).pack(fill="x")

        body = tk.Frame(card, bg=self.CARD_BG)
        body.pack(fill="both", expand=True, padx=18, pady=(14, 16))

        tk.Label(
            body, text=title, bg=self.CARD_BG,
            fg=self.TEXT_MUTED, font=self.font_micro
        ).pack(anchor="w")

        val_lbl = tk.Label(
            body, text=value, bg=self.CARD_BG,
            fg=self.TEXT_DARK, font=self.font_stat
        )
        val_lbl.pack(anchor="w", pady=(6, 2))

        tk.Label(
            body, text=subtitle, bg=self.CARD_BG,
            fg=self.TEXT_MUTED, font=self.font_small
        ).pack(anchor="w")

        return val_lbl

    def create_card(self, parent, title, subtitle=None):
        card = tk.Frame(
            parent, bg=self.CARD_BG,
            highlightbackground=self.BORDER, highlightthickness=1
        )

        header = tk.Frame(card, bg=self.CARD_BG)
        header.pack(fill="x", padx=20, pady=(18, 12))

        title_wrap = tk.Frame(header, bg=self.CARD_BG)
        title_wrap.pack(side="left", fill="x", expand=True)

        tk.Label(
            title_wrap, text=title, bg=self.CARD_BG,
            fg=self.TEXT_DARK, font=self.font_heading
        ).pack(anchor="w")

        if subtitle:
            tk.Label(
                title_wrap, text=subtitle, bg=self.CARD_BG,
                fg=self.TEXT_MUTED, font=self.font_small
            ).pack(anchor="w", pady=(2, 0))

        tk.Frame(card, bg=self.BORDER, height=1).pack(fill="x")
        return card, header

    def make_button(self, parent, text, command, variant="primary", padx=14, pady=9):
        palette = {
            "primary": (self.PRIMARY, "#FFFFFF", self.PRIMARY_HOVER, "#FFFFFF"),
            "dark": (self.NAVY, "#FFFFFF", self.NAVY_HOVER, "#FFFFFF"),
            "secondary": (self.SUBTLE_BG, self.TEXT_DARK, "#E2E8F0", self.TEXT_DARK),
            "soft": (self.PRIMARY_SOFT, self.PRIMARY, "#DBEAFE", self.PRIMARY_HOVER),
        }
        bg, fg, hover_bg, hover_fg = palette.get(variant, palette["primary"])

        btn = tk.Button(
            parent, text=text, command=command,
            bg=bg, fg=fg, activebackground=hover_bg, activeforeground=hover_fg,
            relief="flat", bd=0, font=self.font_button,
            padx=padx, pady=pady, cursor="hand2"
        )
        btn.bind("<Enter>", lambda _e: btn.config(bg=hover_bg, fg=hover_fg))
        btn.bind("<Leave>", lambda _e: btn.config(bg=bg, fg=fg))
        return btn

    def add_field(self, parent, label_text, textvariable=None):
        tk.Label(
            parent, text=label_text, bg=self.CARD_BG,
            fg=self.TEXT_BODY, font=self.font_small
        ).pack(anchor="w", pady=(0, 5))

        box = tk.Frame(
            parent, bg=self.CARD_BG,
            highlightbackground=self.BORDER, highlightthickness=1
        )
        box.pack(fill="x", pady=(0, 12))

        entry = tk.Entry(
            box, bg=self.CARD_BG, fg=self.TEXT_DARK,
            insertbackground=self.PRIMARY, relief="flat", bd=0,
            font=self.font_normal, textvariable=textvariable
        )
        entry.pack(fill="x", padx=10, pady=8)

        entry.bind("<FocusIn>", lambda _e: box.config(highlightbackground=self.PRIMARY))
        entry.bind("<FocusOut>", lambda _e: box.config(highlightbackground=self.BORDER))
        return entry

    # ==========================================
    # LEFT COLUMN: BOOK MANAGEMENT
    # ==========================================

    def create_book_form(self, parent):
        self.book_card, _ = self.create_card(
            parent,
            "Book Management",
            "Add new books or log pages read"
        )
        self.book_card.pack(fill="x", pady=(0, 18))

        body = tk.Frame(self.book_card, bg=self.CARD_BG)
        body.pack(fill="x", padx=20, pady=16)

        self.title_entry = self.add_field(body, "Book Title")
        self.author_entry = self.add_field(body, "Author Name")

        # Two-column mini grid for Total Pages & Pages Read
        num_row = tk.Frame(body, bg=self.CARD_BG)
        num_row.pack(fill="x")
        num_row.columnconfigure(0, weight=1, uniform="nums")
        num_row.columnconfigure(1, weight=1, uniform="nums")

        left_num = tk.Frame(num_row, bg=self.CARD_BG)
        left_num.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.pages_entry = self.add_field(left_num, "Total Pages")

        right_num = tk.Frame(num_row, bg=self.CARD_BG)
        right_num.grid(row=0, column=1, sticky="ew", padx=(8, 0))
        self.progress_entry = self.add_field(right_num, "Pages to Add")

        # Primary Action Pair
        btn_row1 = tk.Frame(body, bg=self.CARD_BG)
        btn_row1.pack(fill="x", pady=(4, 8))
        btn_row1.columnconfigure(0, weight=1, uniform="b1")
        btn_row1.columnconfigure(1, weight=1, uniform="b1")

        self.make_button(btn_row1, "+ Add Book", self.add_book, "primary").grid(
            row=0, column=0, sticky="ew", padx=(0, 5)
        )
        self.make_button(btn_row1, "Update Progress", self.update_progress, "dark").grid(
            row=0, column=1, sticky="ew", padx=(5, 0)
        )

        # Secondary Action Trio
        btn_row2 = tk.Frame(body, bg=self.CARD_BG)
        btn_row2.pack(fill="x")
        btn_row2.columnconfigure(0, weight=1, uniform="b2")
        btn_row2.columnconfigure(1, weight=1, uniform="b2")
        btn_row2.columnconfigure(2, weight=1, uniform="b2")

        self.make_button(btn_row2, "Save", self.save_books, "secondary").grid(
            row=0, column=0, sticky="ew", padx=(0, 4)
        )
        self.make_button(btn_row2, "Reload", self.load_books, "secondary").grid(
            row=0, column=1, sticky="ew", padx=4
        )
        self.make_button(btn_row2, "Clear", self.clear_book_form, "secondary").grid(
            row=0, column=2, sticky="ew", padx=(4, 0)
        )

    def clear_book_form(self):
        self.title_entry.delete(0, tk.END)
        self.author_entry.delete(0, tk.END)
        self.pages_entry.delete(0, tk.END)
        self.progress_entry.delete(0, tk.END)
        self.book_table.selection_remove(self.book_table.selection())
        self.set_status("Form cleared")

    # ==========================================
    # LEFT COLUMN: READING GOALS
    # ==========================================

    def create_goal_form(self, parent):
        self.goal_card, _ = self.create_card(
            parent,
            "Monthly Reading Goals",
            "Set targets and track live goal progress"
        )
        self.goal_card.pack(fill="x")

        body = tk.Frame(self.goal_card, bg=self.CARD_BG)
        body.pack(fill="x", padx=20, pady=16)

        goal_inputs = tk.Frame(body, bg=self.CARD_BG)
        goal_inputs.pack(fill="x")
        goal_inputs.columnconfigure(0, weight=1, uniform="g")
        goal_inputs.columnconfigure(1, weight=1, uniform="g")

        g1 = tk.Frame(goal_inputs, bg=self.CARD_BG)
        g1.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.book_goal_entry = self.add_field(g1, "Book Target")

        g2 = tk.Frame(goal_inputs, bg=self.CARD_BG)
        g2.grid(row=0, column=1, sticky="ew", padx=(8, 0))
        self.page_goal_entry = self.add_field(g2, "Page Target")

        # Visual Goal Progress Preview
        progress_panel = tk.Frame(
            body, bg=self.BG,
            highlightbackground=self.BORDER, highlightthickness=1
        )
        progress_panel.pack(fill="x", pady=(2, 14))

        # Book goal bar
        b_head = tk.Frame(progress_panel, bg=self.BG)
        b_head.pack(fill="x", padx=12, pady=(10, 4))
        tk.Label(
            b_head, text="Book Goal", bg=self.BG,
            fg=self.TEXT_BODY, font=self.font_small
        ).pack(side="left")
        self.book_goal_lbl = tk.Label(
            b_head, text="Not set", bg=self.BG,
            fg=self.TEXT_MUTED, font=self.font_micro
        )
        self.book_goal_lbl.pack(side="right")

        self.book_goal_bar = ttk.Progressbar(
            progress_panel, style="GoalBlue.Horizontal.TProgressbar",
            mode="determinate", maximum=100
        )
        self.book_goal_bar.pack(fill="x", padx=12, pady=(0, 10))

        # Page goal bar
        p_head = tk.Frame(progress_panel, bg=self.BG)
        p_head.pack(fill="x", padx=12, pady=(0, 4))
        tk.Label(
            p_head, text="Page Goal", bg=self.BG,
            fg=self.TEXT_BODY, font=self.font_small
        ).pack(side="left")
        self.page_goal_lbl = tk.Label(
            p_head, text="Not set", bg=self.BG,
            fg=self.TEXT_MUTED, font=self.font_micro
        )
        self.page_goal_lbl.pack(side="right")

        self.page_goal_bar = ttk.Progressbar(
            progress_panel, style="GoalGreen.Horizontal.TProgressbar",
            mode="determinate", maximum=100
        )
        self.page_goal_bar.pack(fill="x", padx=12, pady=(0, 12))

        btn_row = tk.Frame(body, bg=self.CARD_BG)
        btn_row.pack(fill="x")
        btn_row.columnconfigure(0, weight=1, uniform="gb")
        btn_row.columnconfigure(1, weight=1, uniform="gb")

        self.make_button(btn_row, "Set Goals", self.set_goals, "primary").grid(
            row=0, column=0, sticky="ew", padx=(0, 5)
        )
        self.make_button(btn_row, "Goal Report", self.show_goals, "soft").grid(
            row=0, column=1, sticky="ew", padx=(5, 0)
        )

    # ==========================================
    # RIGHT COLUMN: READING LIBRARY
    # ==========================================

    def create_library(self, parent):
        self.library_card, header = self.create_card(
            parent,
            "My Reading Library",
            "Click any row to autofill the book title for quick progress updates"
        )
        self.library_card.pack(fill="both", expand=True, pady=(0, 18))

        self.library_badge = tk.Label(
            header, text="0 books", bg=self.PRIMARY_SOFT,
            fg=self.PRIMARY, font=self.font_micro, padx=10, pady=5
        )
        self.library_badge.pack(side="right")

        # Search & Filter Toolbar
        toolbar = tk.Frame(self.library_card, bg=self.CARD_BG)
        toolbar.pack(fill="x", padx=20, pady=(14, 10))

        search_box = tk.Frame(
            toolbar, bg=self.BG,
            highlightbackground=self.BORDER, highlightthickness=1
        )
        search_box.pack(side="left", fill="x", expand=True, padx=(0, 12))

        tk.Label(
            search_box, text="Search:", bg=self.BG,
            fg=self.TEXT_MUTED, font=self.font_small
        ).pack(side="left", padx=(10, 4))

        search_entry = tk.Entry(
            search_box, textvariable=self.search_var,
            bg=self.BG, fg=self.TEXT_DARK,
            insertbackground=self.PRIMARY, relief="flat", bd=0,
            font=self.font_normal
        )
        search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10), pady=6)
        search_entry.bind("<FocusIn>", lambda _e: search_box.config(highlightbackground=self.PRIMARY))
        search_entry.bind("<FocusOut>", lambda _e: search_box.config(highlightbackground=self.BORDER))

        # Segmented Status Filter Pills
        filter_box = tk.Frame(
            toolbar, bg=self.SUBTLE_BG,
            highlightbackground=self.BORDER, highlightthickness=1
        )
        filter_box.pack(side="right")

        for status in ("All", "Reading", "Completed"):
            btn = tk.Button(
                filter_box, text=status,
                command=lambda s=status: self.set_filter(s),
                relief="flat", bd=0, font=self.font_button,
                padx=11, pady=5, cursor="hand2"
            )
            btn.pack(side="left")
            self.filter_buttons[status] = btn
        self.update_filter_styles()

        # Table Container
        table_wrap = tk.Frame(self.library_card, bg=self.CARD_BG)
        table_wrap.pack(fill="both", expand=True, padx=20, pady=(0, 18))

        columns = ("title", "author", "pages", "progress", "status")
        self.book_table = ttk.Treeview(
            table_wrap, columns=columns, show="headings",
            style="Library.Treeview", height=9
        )

        self.book_table.heading("title", text="BOOK TITLE", anchor="w")
        self.book_table.heading("author", text="AUTHOR", anchor="w")
        self.book_table.heading("pages", text="PAGES", anchor="center")
        self.book_table.heading("progress", text="PROGRESS", anchor="w")
        self.book_table.heading("status", text="STATUS", anchor="center")

        self.book_table.column("title", width=210, minwidth=130, anchor="w")
        self.book_table.column("author", width=155, minwidth=100, anchor="w")
        self.book_table.column("pages", width=95, minwidth=80, anchor="center")
        self.book_table.column("progress", width=170, minwidth=130, anchor="w")
        self.book_table.column("status", width=105, minwidth=85, anchor="center")

        self.book_table.tag_configure("even", background="#FFFFFF")
        self.book_table.tag_configure("odd", background="#F8FAFC")
        self.book_table.tag_configure("completed", background=self.SUCCESS_SOFT, foreground="#065F46")

        tree_scroll = ttk.Scrollbar(
            table_wrap, orient="vertical", command=self.book_table.yview
        )
        self.book_table.configure(yscrollcommand=tree_scroll.set)

        self.book_table.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")

        self.book_table.bind("<<TreeviewSelect>>", self.on_book_select)

    def set_filter(self, status):
        self.filter_var.set(status)
        self.update_filter_styles()
        self.refresh_table()

    def update_filter_styles(self):
        current = self.filter_var.get()
        for status, btn in self.filter_buttons.items():
            if status == current:
                btn.config(bg=self.CARD_BG, fg=self.PRIMARY)
            else:
                btn.config(bg=self.SUBTLE_BG, fg=self.TEXT_MUTED)

    def on_book_select(self, _event=None):
        selected = self.book_table.selection()
        if not selected:
            return
        values = self.book_table.item(selected[0], "values")
        if not values:
            return
        title = values[0]
        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, title)
        self.set_status(f"Selected '{title}' — enter pages to add and click Update Progress")

    # ==========================================
    # RIGHT COLUMN: INSIGHTS & ACTIVITY OUTPUT
    # ==========================================

    def create_results(self, parent):
        self.results_card, header = self.create_card(
            parent,
            "Insights & Activity Output",
            "Formatted summaries of your books, authors, and monthly goals"
        )
        self.results_card.pack(fill="both", expand=True)

        tabs = tk.Frame(header, bg=self.CARD_BG)
        tabs.pack(side="right")

        self.make_button(tabs, "Books", self.show_books, "secondary", padx=10, pady=5).pack(
            side="left", padx=3
        )
        self.make_button(tabs, "Goals", self.show_goals, "secondary", padx=10, pady=5).pack(
            side="left", padx=3
        )
        self.make_button(tabs, "Authors", self.show_authors, "secondary", padx=10, pady=5).pack(
            side="left", padx=(3, 0)
        )

        text_wrap = tk.Frame(
            self.results_card, bg=self.BG,
            highlightbackground=self.BORDER, highlightthickness=1
        )
        text_wrap.pack(fill="both", expand=True, padx=20, pady=16)

        self.output = tk.Text(
            text_wrap, height=10, bg=self.BG, fg=self.TEXT_BODY,
            font=self.font_normal, relief="flat", bd=0,
            padx=16, pady=14, wrap="word", state="disabled"
        )
        out_scroll = ttk.Scrollbar(text_wrap, orient="vertical", command=self.output.yview)
        self.output.configure(yscrollcommand=out_scroll.set)

        self.output.pack(side="left", fill="both", expand=True)
        out_scroll.pack(side="right", fill="y")

        # Rich formatting tags
        self.output.tag_configure("heading", font=self.font_heading, foreground=self.TEXT_DARK)
        self.output.tag_configure("subheading", font=self.font_subheading, foreground=self.PRIMARY)
        self.output.tag_configure("success", font=self.font_subheading, foreground=self.SUCCESS)
        self.output.tag_configure("muted", font=self.font_small, foreground=self.TEXT_MUTED)
        self.output.tag_configure("mono", font=self.font_mono, foreground=self.TEXT_DARK)

    def _write_output(self, segments):
        self.output.config(state="normal")
        self.output.delete("1.0", tk.END)
        for text, tag in segments:
            self.output.insert(tk.END, text, tag)
        self.output.config(state="disabled")

    # ==========================================
    # STATISTICS & TABLE REFRESH
    # ==========================================

    def update_stats(self):
        books = self.tracker.books
        total = len(books)
        pages = self.tracker.total_pages_read()
        completed = sum(1 for book in books if book.get_progress() >= 100)
        average = (sum(book.get_progress() for book in books) / total) if total else 0.0

        self.stat_books.config(text=str(total))
        self.stat_pages.config(text=f"{pages:,}")
        self.stat_completed.config(text=str(completed))
        self.stat_average.config(text=f"{average:.1f}%")

        unit = "book" if total == 1 else "books"
        self.sidebar_count_lbl.config(text=f"{total} {unit} tracked")
        self.library_badge.config(text=f"{total} {unit}")

        self.update_goal_bars(completed, pages)

    def update_goal_bars(self, completed, pages):
        if self.tracker.book_goal:
            bp = self.tracker.book_goal.calculate_progress(completed)
            self.book_goal_bar["value"] = bp
            self.book_goal_lbl.config(
                text=f"{completed} / {self.tracker.book_goal.target} ({bp:.0f}%)",
                fg=self.SUCCESS if bp >= 100 else self.PRIMARY
            )
        else:
            self.book_goal_bar["value"] = 0
            self.book_goal_lbl.config(text="Not set", fg=self.TEXT_MUTED)

        if self.tracker.page_goal:
            pp = self.tracker.page_goal.calculate_progress(pages)
            self.page_goal_bar["value"] = pp
            self.page_goal_lbl.config(
                text=f"{pages:,} / {self.tracker.page_goal.target:,} ({pp:.0f}%)",
                fg=self.SUCCESS if pp >= 100 else self.SUCCESS
            )
        else:
            self.page_goal_bar["value"] = 0
            self.page_goal_lbl.config(text="Not set", fg=self.TEXT_MUTED)

    @staticmethod
    def _progress_bar_text(pct):
        filled = int(round(pct / 10))
        bar = "█" * filled + "░" * (10 - filled)
        return f"{bar}  {pct:5.1f}%"

    def refresh_table(self):
        for item in self.book_table.get_children():
            self.book_table.delete(item)

        query = self.search_var.get().strip().lower()
        status_filter = self.filter_var.get()

        visible_index = 0
        for book in self.tracker.books:
            pct = book.get_progress()

            if status_filter == "Completed" and pct < 100:
                continue
            if status_filter == "Reading" and pct >= 100:
                continue

            if query and query not in book.title.lower() and query not in book.author.lower():
                continue

            if pct >= 100:
                status_text = "Completed"
                row_tag = "completed"
            elif pct > 0:
                status_text = "In Progress"
                row_tag = "even" if visible_index % 2 == 0 else "odd"
            else:
                status_text = "Not Started"
                row_tag = "even" if visible_index % 2 == 0 else "odd"

            self.book_table.insert(
                "", tk.END,
                values=(
                    book.title,
                    book.author,
                    f"{book.pages_read} / {book.total_pages}",
                    self._progress_bar_text(pct),
                    status_text,
                ),
                tags=(row_tag,)
            )
            visible_index += 1

    # ==========================================
    # ACTIONS
    # ==========================================

    def add_book(self):
        try:
            title = self.title_entry.get().strip()
            author = self.author_entry.get().strip()
            pages_raw = self.pages_entry.get().strip()

            if not title or not author:
                raise ValueError("Please enter both the book title and author.")
            if not pages_raw:
                raise ValueError("Please enter total pages.")

            pages = int(pages_raw)
            if pages <= 0:
                raise ValueError("Total pages must be greater than zero.")
            if self.tracker.find_book(title=title, author=author):
                raise ValueError("This book by this author already exists.")

            self.tracker.add_book(title, author, pages)
            self.refresh_table()
            self.update_stats()
            self.show_books()

            self.title_entry.delete(0, tk.END)
            self.author_entry.delete(0, tk.END)
            self.pages_entry.delete(0, tk.END)

            self.set_status(f"Added '{title}' by {author}", self.SUCCESS)
        except ValueError as error:
            messagebox.showerror("Invalid Input", str(error))

    def update_progress(self):
        try:
            title = self.title_entry.get().strip()
            pages_raw = self.progress_entry.get().strip()

            if not title:
                raise ValueError("Enter a book title or click a book in the table.")
            if not pages_raw:
                raise ValueError("Enter the number of pages read.")

            pages = int(pages_raw)
            if pages <= 0:
                raise ValueError("Pages must be greater than zero.")

            book = self.tracker.find_book(title)
            if book is None:
                raise ValueError("Book not found in library.")
            if book.pages_read + pages > book.total_pages:
                remaining = book.total_pages - book.pages_read
                raise ValueError(f"Pages exceed remaining pages ({remaining} left).")

            self.tracker.update_book_progress(title, pages)
            self.refresh_table()
            self.update_stats()
            self.show_books()

            self.progress_entry.delete(0, tk.END)
            self.set_status(
                f"Updated '{book.title}' (+{pages} pages • {book.get_progress():.1f}%)",
                self.PRIMARY
            )
        except ValueError as error:
            messagebox.showerror("Invalid Input", str(error))

    def set_goals(self):
        try:
            book_raw = self.book_goal_entry.get().strip()
            page_raw = self.page_goal_entry.get().strip()
            if not book_raw or not page_raw:
                raise ValueError("Please enter both monthly book and page targets.")

            book_target = int(book_raw)
            page_target = int(page_raw)
            if book_target <= 0 or page_target <= 0:
                raise ValueError("Goal targets must be greater than zero.")

            self.tracker.set_reading_goals(book_target, page_target)
            self.storage.save_goals(book_target, page_target)
            self.update_stats()
            self.show_goals()
            self.set_status(
                f"Monthly goals set: {book_target} books, {page_target:,} pages",
                self.SUCCESS
            )
        except ValueError as error:
            messagebox.showerror("Invalid Input", str(error))

    def show_goals(self):
        if not self.tracker.book_goal or not self.tracker.page_goal:
            self._write_output([
                ("Monthly Goal Progress\n", "heading"),
                ("No monthly goals configured yet. Set targets in the Monthly Reading Goals card on the left.", "muted")
            ])
            return

        completed = sum(1 for book in self.tracker.books if book.get_progress() >= 100)
        pages = self.tracker.total_pages_read()

        book_pct = self.tracker.book_goal.calculate_progress(completed)
        page_pct = self.tracker.page_goal.calculate_progress(pages)
        book_done = self.tracker.book_goal.is_achieved(completed)
        page_done = self.tracker.page_goal.is_achieved(pages)

        self._write_output([
            ("Monthly Goal Report\n\n", "heading"),
            ("BOOK TARGET\n", "subheading"),
            (f"Completed: {completed} / {self.tracker.book_goal.target} books   ({book_pct:.1f}%)\n", "mono"),
            ("Status: Goal Achieved!\n\n" if book_done else "Status: In Progress\n\n",
             "success" if book_done else "muted"),
            ("PAGE TARGET\n", "subheading"),
            (f"Pages Read: {pages:,} / {self.tracker.page_goal.target:,} pages   ({page_pct:.1f}%)\n", "mono"),
            ("Status: Goal Achieved!\n" if page_done else "Status: In Progress\n",
             "success" if page_done else "muted"),
        ])

    def show_books(self):
        if not self.tracker.books:
            self._write_output([
                ("Library Summary\n", "heading"),
                ("No books added yet. Use the Book Management form to add your first book.", "muted")
            ])
            return

        segments = [("Library Summary\n\n", "heading")]
        for book in self.tracker.books:
            pct = book.get_progress()
            tag = "success" if pct >= 100 else "subheading"
            segments.append((f"{book.title}", tag))
            segments.append((f"  by {book.author}\n", "muted"))
            segments.append((
                f"  Pages: {book.pages_read}/{book.total_pages}   |   {self._progress_bar_text(pct)}\n\n",
                "mono"
            ))
        self._write_output(segments)

    def show_authors(self):
        if not self.tracker.books:
            self._write_output([
                ("Author Breakdown\n", "heading"),
                ("Add books to view author statistics.", "muted")
            ])
            return

        author_books, unique_authors = self.tracker.get_author_summary()
        segments = [
            ("Author Breakdown\n", "heading"),
            (f"Total unique authors: {len(unique_authors)}\n\n", "muted")
        ]
        for author in sorted(unique_authors):
            titles = ", ".join(author_books[author])
            segments.append((f"{author}\n", "subheading"))
            segments.append((f"  Books ({len(author_books[author])}): {titles}\n\n", "mono"))
        self._write_output(segments)

    def save_books(self):
        try:
            self.storage.save_books(self.tracker.books)

            # Save goals too, so the Save button stores the complete dashboard state.
            if self.tracker.book_goal and self.tracker.page_goal:
                self.storage.save_goals(
                    self.tracker.book_goal.target,
                    self.tracker.page_goal.target
                )

            self.set_status("Library and goals saved in the data folder", self.SUCCESS)
            messagebox.showinfo("Saved", "Books and reading goals saved successfully!")
        except (OSError, IOError) as error:
            messagebox.showerror("Save Error", str(error))

    def load_books(self):
        try:
            self.tracker.books = self.storage.load_books()

            # Restore saved goals when Reload is clicked.
            book_target, page_target = self.storage.load_goals()
            if book_target is not None and page_target is not None:
                self.tracker.set_reading_goals(
                    int(book_target),
                    int(page_target)
                )
                self.book_goal_entry.delete(0, tk.END)
                self.book_goal_entry.insert(0, str(book_target))
                self.page_goal_entry.delete(0, tk.END)
                self.page_goal_entry.insert(0, str(page_target))
            else:
                self.tracker.book_goal = None
                self.tracker.page_goal = None
                self.book_goal_entry.delete(0, tk.END)
                self.page_goal_entry.delete(0, tk.END)

            self.refresh_table()
            self.update_stats()
            self.show_books()
            self.set_status("Books and goals reloaded from the data folder", self.PRIMARY)
        except (OSError, IOError, ValueError, TypeError) as error:
            messagebox.showerror("Load Error", str(error))


if __name__ == "__main__":
    window = tk.Tk()
    app = ReadingApp(window)
    window.mainloop()