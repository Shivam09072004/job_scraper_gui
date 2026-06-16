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
        
        # Filter variables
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
        
        # Keyword entry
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
        
        # Search button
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
        
        # Filter button with counter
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
        self.filter_count_label.pack(side=tk.LEFT, padx=(5,0))
        
        # Export button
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
        
        # Table Setup
        self.columns = ("Title", "Company", "Location", "Salary", "Source", "Date")
        self.tree = ttk.Treeview(self.root, columns=self.columns, show="headings", selectmode="browse")
        
        # Configure columns
        for col in self.columns:
            self.tree.heading(col, text=col, anchor="center")
        
        self.tree.column("Title", width=350, anchor="w")
        self.tree.column("Company", width=200, anchor="center")
        self.tree.column("Location", width=150, anchor="center")
        self.tree.column("Salary", width=150, anchor="center")
        self.tree.column("Source", width=150, anchor="center")
        self.tree.column("Date", width=100, anchor="center")
        
        # Scrollbar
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
    
    def fetch_jobs(self):
        keyword = self.entry_keyword.get().strip()
        if not keyword:
            messagebox.showwarning("Input Error", "Please enter a job keyword to search")
            return
        
        self.clear_results()
        self.status_label.config(text="Searching for jobs...", fg=PRIMARY_COLOR)
        self.progress_bar.start()
        self.button_search.config(state=tk.DISABLED, text="Searching...")
        
        threading.Thread(target=self.scraping_thread, args=(keyword,), daemon=True).start()
    
    def clear_results(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
    
    def scraping_thread(self, keyword):
        try:
            jobs = scrape_all_jobs(keyword)
            self.root.after(0, lambda: self.display_results(jobs))
        except Exception as e:
            self.root.after(0, lambda: self.show_error(f"Error during scraping: {str(e)}"))
    
    def display_results(self, jobs):
        self.progress_bar.stop()
        self.button_search.config(state=tk.NORMAL, text="Search Jobs")
        
        if not jobs:
            self.status_label.config(text="No jobs found. Try a different keyword.", fg=ERROR_COLOR)
            return
        
        self.all_jobs = jobs
        self.current_jobs = jobs
        
        for i, job in enumerate(jobs):
            self.tree.insert("", "end", iid=i, values=(
                job["Title"][:100] + "..." if len(job["Title"]) > 100 else job["Title"],
                job["Company"],
                job["Location"],
                job["Salary"],
                job["Source"],
                job["Date"]
            ))
            self.job_links[i] = job["URL"]

        # Update filter options
        self.update_filter_options()
        
        self.status_label.config(
            text=f"Found {len(jobs)} jobs | Last updated: {datetime.now().strftime('%H:%M:%S')}", 
            fg=SUCCESS_COLOR
        )
        self.apply_filters()
    
    def update_filter_options(self):
        # Get unique sources from jobs
        sources = list(set(job["Source"] for job in self.all_jobs))
        
        # Initialize source checkboxes if not already done
        if not self.source_vars:
            for source in sources:
                self.source_vars[source] = tk.BooleanVar(value=True)
    
    def show_filter_panel(self):
        if not self.all_jobs:
            messagebox.showwarning("Filter", "No jobs to filter. Please search first.")
            return
        
        # Create filter panel as a right sidebar
        if hasattr(self, 'filter_panel') and self.filter_panel.winfo_exists():
            self.filter_panel.destroy()
        
        self.filter_panel = tk.Frame(self.root, bg=FILTER_BG, width=300, bd=1, relief="solid")
        self.filter_panel.place(relx=1, x=-310, rely=0, y=150, anchor="ne", height=600)
        self.filter_panel.pack_propagate(False)
        
        # Close button
        close_btn = tk.Button(
            self.filter_panel,
            text="×",
            font=("Helvetica", 14),
            bg=FILTER_BG,
            fg=TEXT_COLOR,
            bd=0,
            command=self.filter_panel.destroy
        )
        close_btn.pack(anchor="ne", padx=10, pady=5)
        
        # Filter title
        tk.Label(
            self.filter_panel,
            text="FILTERS",
            font=("Helvetica", 14, "bold"),
            bg=FILTER_BG,
            fg=PRIMARY_COLOR
        ).pack(pady=(0, 15), fill="x")
        
        # Source filter section
        self.create_filter_section("Job Sources", self.source_vars)
        
        # Location filter
        self.create_location_filter()
        
        # Salary range filter
        self.create_salary_filter()
        
        # Date posted filter
        self.create_date_filter()
        
        # Apply button
        apply_btn = tk.Button(
            self.filter_panel,
            text="Apply Filters",
            font=("Helvetica", 12, "bold"),
            bg=ACCENT_COLOR,
            fg="white",
            relief="flat",
            padx=20,
            pady=5,
            command=self.apply_filters
        )
        apply_btn.pack(pady=20, ipadx=30)
    
    def create_filter_section(self, title, options_dict):
        section_frame = tk.Frame(self.filter_panel, bg=FILTER_BG)
        section_frame.pack(fill="x", padx=15, pady=10)
        
        tk.Label(
            section_frame,
            text=title,
            font=("Helvetica", 12, "bold"),
            bg=FILTER_BG,
            fg=TEXT_COLOR
        ).pack(anchor="w")
        
        for source, var in options_dict.items():
            cb = tk.Checkbutton(
                section_frame,
                text=source,
                font=("Helvetica", 11),
                bg=FILTER_BG,
                fg=TEXT_COLOR,
                variable=var,
                onvalue=True,
                offvalue=False,
                anchor="w"
            )
            cb.pack(fill="x", pady=2)
    
    def create_location_filter(self):
        section_frame = tk.Frame(self.filter_panel, bg=FILTER_BG)
        section_frame.pack(fill="x", padx=15, pady=10)
        
        tk.Label(
            section_frame,
            text="Location Contains",
            font=("Helvetica", 12, "bold"),
            bg=FILTER_BG,
            fg=TEXT_COLOR
        ).pack(anchor="w")
        
        tk.Entry(
            section_frame,
            textvariable=self.location_var,
            font=("Helvetica", 11),
            bg="white",
            fg=TEXT_COLOR
        ).pack(fill="x", pady=5)
    
    def create_salary_filter(self):
        section_frame = tk.Frame(self.filter_panel, bg=FILTER_BG)
        section_frame.pack(fill="x", padx=15, pady=10)
        
        tk.Label(
            section_frame,
            text="Salary Range",
            font=("Helvetica", 12, "bold"),
            bg=FILTER_BG,
            fg=TEXT_COLOR
        ).pack(anchor="w")
        
        salary_frame = tk.Frame(section_frame, bg=FILTER_BG)
        salary_frame.pack(fill="x", pady=5)
        
        tk.Label(salary_frame, text="Min:", bg=FILTER_BG).pack(side=tk.LEFT)
        tk.Entry(
            salary_frame,
            textvariable=self.min_salary_var,
            width=10,
            font=("Helvetica", 11),
            bg="white",
            fg=TEXT_COLOR
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Label(salary_frame, text="Max:", bg=FILTER_BG).pack(side=tk.LEFT, padx=(10,0))
        tk.Entry(
            salary_frame,
            textvariable=self.max_salary_var,
            width=10,
            font=("Helvetica", 11),
            bg="white",
            fg=TEXT_COLOR
        ).pack(side=tk.LEFT, padx=5)
    
    def create_date_filter(self):
        section_frame = tk.Frame(self.filter_panel, bg=FILTER_BG)
        section_frame.pack(fill="x", padx=15, pady=10)
        
        tk.Label(
            section_frame,
            text="Date Posted",
            font=("Helvetica", 12, "bold"),
            bg=FILTER_BG,
            fg=TEXT_COLOR
        ).pack(anchor="w")
        
        date_options = ["Any Time", "Last 24 hours", "Last 3 days", "Last week", "Last month"]
        date_menu = ttk.Combobox(
            section_frame,
            textvariable=self.date_var,
            values=date_options,
            state="readonly",
            font=("Helvetica", 11)
        )
        date_menu.pack(fill="x", pady=5)
    
    def apply_filters(self):
        if not self.all_jobs:
            return
        
        filtered_jobs = self.all_jobs.copy()
        
        # Apply source filters
        active_sources = [source for source, var in self.source_vars.items() if var.get()]
        if active_sources:
            filtered_jobs = [job for job in filtered_jobs if job["Source"] in active_sources]
        
        # Apply location filter
        location_filter = self.location_var.get().lower()
        if location_filter:
            filtered_jobs = [job for job in filtered_jobs 
                           if location_filter in job["Location"].lower()]
        
        # Apply salary filters
        try:
            min_salary = float(self.min_salary_var.get()) if self.min_salary_var.get() else 0
            max_salary = float(self.max_salary_var.get()) if self.max_salary_var.get() else float('inf')
            
            def parse_salary(job):
                salary = job["Salary"]
                if salary == "Not specified":
                    return 0
                try:
                    # Extract numbers from salary string
                    numbers = [int(s.replace(',', '')) for s in salary.split() if s.replace(',', '').isdigit()]
                    return max(numbers) if numbers else 0
                except:
                    return 0
            
            filtered_jobs = [job for job in filtered_jobs 
                           if min_salary <= parse_salary(job) <= max_salary]
        except ValueError:
            messagebox.showerror("Filter Error", "Please enter valid numbers for salary range")
            return
        
        # Apply date filter
        date_filter = self.date_var.get()
        if date_filter != "Any Time":
            days = {
                "Last 24 hours": 1,
                "Last 3 days": 3,
                "Last week": 7,
                "Last month": 30
            }.get(date_filter, 0)
            
            if days > 0:
                cutoff_date = datetime.now() - timedelta(days=days)
                filtered_jobs = [job for job in filtered_jobs 
                               if datetime.strptime(job["Date"], "%Y-%m-%d") >= cutoff_date]
        
        # Update display
        self.clear_results()
        self.current_jobs = filtered_jobs
        
        for i, job in enumerate(filtered_jobs):
            self.tree.insert("", "end", iid=i, values=(
                job["Title"][:100] + "..." if len(job["Title"]) > 100 else job["Title"],
                job["Company"],
                job["Location"],
                job["Salary"],
                job["Source"],
                job["Date"]
            ))
            self.job_links[i] = job["URL"]
        
        # Update filter count
        active_filter_count = sum([
            len(active_sources) < len(self.source_vars),
            bool(location_filter),
            bool(self.min_salary_var.get() or self.max_salary_var.get()),
            date_filter != "Any Time"
        ])
        self.filter_count_label.config(text=str(active_filter_count))
        
        self.status_label.config(
            text=f"Showing {len(filtered_jobs)} of {len(self.all_jobs)} jobs", 
            fg=PRIMARY_COLOR
        )
    
    def show_error(self, message):
        self.progress_bar.stop()
        self.button_search.config(state=tk.NORMAL, text="Search Jobs")
        self.status_label.config(text=message, fg=ERROR_COLOR)
        messagebox.showerror("Error", message)
    
    def open_job_link(self, event=None):
        selected = self.tree.focus()
        if selected and int(selected) in self.job_links:
            webbrowser.open(self.job_links[int(selected)])
    
    def export_to_csv(self):
        if not self.current_jobs:
            messagebox.showwarning("Export", "No jobs to export")
            return
        
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv")],
                initialfile=f"job_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            )
            if filename:
                df = pd.DataFrame(self.current_jobs)
                df.to_csv(filename, index=False)
                self.status_label.config(text=f"Saved to {filename}", fg=SUCCESS_COLOR)
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export: {str(e)}")

if __name__ == "__main__":
    from datetime import timedelta
    root = tk.Tk()
    app = JobScraperApp(root)
    root.mainloop()