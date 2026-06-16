
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import webbrowser
import pandas as pd
from scraper import scrape_all_jobs
from datetime import datetime
import threading

# Professional color scheme
BG_COLOR = "#f8f9fa"
PRIMARY_COLOR = "#2c3e50"
SECONDARY_COLOR = "#34495e"
ACCENT_COLOR = "#2980b9"
TEXT_COLOR = "#2c3e50"
LIGHT_TEXT = "#ecf0f1"
SUCCESS_COLOR = "#27ae60"
ERROR_COLOR = "#e74c3c"
FILTER_COLOR = "#f1c40f"
FILTER_BG = "#eaeaea"

class JobScraperApp:
    def __init__(self, root):
        self.root = root
        self.setup_window()
        self.job_links = {}
        self.all_jobs = []
        self.current_jobs = []
        self.setup_ui()

        self.source_vars = {}
        self.location_var = tk.StringVar()
        self.min_salary_var = tk.StringVar()
        self.max_salary_var = tk.StringVar()
        self.date_var = tk.StringVar(value="Any Time")

    def setup_window(self):
        self.root.title("Professional Job Scraper")
        self.root.geometry("1400x800")
        self.root.configure(bg=BG_COLOR)
        self.root.minsize(1200, 700)

    def setup_ui(self):
        self.create_header()
        self.create_search_frame()
        self.create_progress_bar()
        self.setup_treeview()
        self.create_status_bar()

    def create_header(self):
        self.header_frame = tk.Frame(self.root, bg=PRIMARY_COLOR)
        self.header_frame.pack(fill="x", pady=(0, 15))

        self.title_label = tk.Label(
            self.header_frame,
            text="Professional Job Scraper",
            font=("Helvetica", 20, "bold"),
            bg=PRIMARY_COLOR,
            fg=LIGHT_TEXT,
            padx=20,
            pady=15
        )
        self.title_label.pack(side=tk.LEFT)

    def create_search_frame(self):
        self.search_frame = tk.Frame(self.root, bg=BG_COLOR)
        self.search_frame.pack(pady=(0, 15), padx=20, fill="x")

        tk.Label(
            self.search_frame,
            text="Job Keyword:",
            font=("Helvetica", 12),
            bg=BG_COLOR,
            fg=TEXT_COLOR
        ).pack(side=tk.LEFT)

        self.entry_keyword = tk.Entry(
            self.search_frame,
            font=("Helvetica", 12),
            width=40,
            bg="white",
            fg=TEXT_COLOR,
            insertbackground=TEXT_COLOR,
            relief="solid",
            borderwidth=1
        )
        self.entry_keyword.pack(side=tk.LEFT, padx=10)
        self.entry_keyword.bind("<Return>", lambda e: self.fetch_jobs())

        self.button_search = tk.Button(
            self.search_frame,
            text="Search Jobs",
            font=("Helvetica", 11, "bold"),
            bg=ACCENT_COLOR,
            fg="white",
            relief="flat",
            padx=20,
            pady=5,
            command=self.fetch_jobs
        )
        self.button_search.pack(side=tk.LEFT, padx=5)

        self.filter_button_frame = tk.Frame(self.search_frame, bg=BG_COLOR)
        self.filter_button_frame.pack(side=tk.LEFT, padx=5)

        self.button_filter = tk.Button(
            self.filter_button_frame,
            text="Filters",
            font=("Helvetica", 11),
            bg=FILTER_COLOR,
            fg=TEXT_COLOR,
            relief="flat",
            padx=20,
            pady=5,
            command=self.show_filter_panel
        )
        self.button_filter.pack(side=tk.LEFT)

        self.filter_count_label = tk.Label(
            self.filter_button_frame,
            text="0",
            font=("Helvetica", 10, "bold"),
            bg=ACCENT_COLOR,
            fg="white",
            padx=6,
            pady=1,
            bd=0,
            relief="flat"
        )
        self.filter_count_label.pack(side=tk.LEFT, padx=(5, 0))

        self.button_export = tk.Button(
            self.search_frame,
            text="Export CSV",
            font=("Helvetica", 11),
            bg=SECONDARY_COLOR,
            fg="white",
            relief="flat",
            padx=20,
            pady=5,
            command=self.export_to_csv
        )
        self.button_export.pack(side=tk.LEFT)

    def create_progress_bar(self):
        self.progress_bar = ttk.Progressbar(
            self.root,
            orient='horizontal',
            mode='indeterminate',
            length=400
        )
        self.progress_bar.pack(pady=(0, 15))

    def setup_treeview(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.style.configure("Treeview",
                             background="white",
                             foreground=TEXT_COLOR,
                             fieldbackground="white",
                             rowheight=30,
                             borderwidth=1,
                             font=("Helvetica", 10))

        self.style.configure("Treeview.Heading",
                             font=("Helvetica", 11, "bold"),
                             background=PRIMARY_COLOR,
                             foreground=LIGHT_TEXT,
                             relief="flat")

        self.style.map("Treeview",
                       background=[("selected", ACCENT_COLOR)],
                       foreground=[("selected", "white")])

        self.columns = ("Title", "Company", "Location", "Salary", "Source", "Date")
        self.tree = ttk.Treeview(self.root, columns=self.columns, show="headings", selectmode="browse")

        for col in self.columns:
            self.tree.heading(col, text=col, anchor="center")

        self.tree.column("Title", width=350, anchor="w")
        self.tree.column("Company", width=200, anchor="center")
        self.tree.column("Location", width=150, anchor="center")
        self.tree.column("Salary", width=150, anchor="center")
        self.tree.column("Source", width=150, anchor="center")
        self.tree.column("Date", width=100, anchor="center")

        self.scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=self.scrollbar.set)
        self.scrollbar.pack(side="right", fill="y")

        self.tree.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        self.tree.bind("<Double-1>", lambda e: self.open_job_link())

    def create_status_bar(self):
        self.status_label = tk.Label(
            self.root,
            text="Enter a job keyword and click Search",
            font=("Helvetica", 10),
            bg=BG_COLOR,
            fg=TEXT_COLOR
        )
        self.status_label.pack(pady=(0, 10))

    def create_location_filter(self):
        section_frame = tk.Frame(self.filter_panel, bg=FILTER_BG)
        section_frame.pack(fill="x", padx=15, pady=10)

        tk.Label(
            section_frame,
            text="Location Contains...",
            font=("Helvetica", 12, "bold"),
            bg=FILTER_BG,
            fg=TEXT_COLOR
        ).pack(anchor="w")

        location_entry = tk.Entry(
            section_frame,
            font=("Helvetica", 11),
            textvariable=self.location_var,
            relief="solid",
            borderwidth=1,
            width=25
        )
        location_entry.pack(pady=5)


