import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
from datetime import datetime, date, timedelta
import calendar
import database as db

# -------------------------
# APPLICATION SETTINGS
# -------------------------

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

APP_NAME = "STUDY PLANNER"
APP_VERSION = "2.0"

BG = "#10131C"
SIDEBAR = "#171C29"
CARD = "#1D2433"
ACCENT = "#6485FF"
TEXT = "#F1F4FA"
MUTED = "#929DB2"
GREEN = "#35C98A"
RED = "#FF647C"
YELLOW = "#F4BD58"

class StudyPlanner(ctk.CTk):

    def __init__(self):
        super().__init__()

        db.initialize_database()

        self.title(f"{APP_NAME} | {APP_VERSION}")
        self.geometry("1150x750")
        self.minsize(850, 600)
        self.configure(fg_color=BG)

        self.current_page = None
        self.reminded_tasks = set()
        self.calendar_date = date.today()

        self.create_layout()
        self.show_dashboard()

        self.check_reminders()

# --------------------------
# MAIN LAYOUT
# --------------------------

    def create_layout(self):
        """Create the sidebar and the main content area."""

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(
            self,
            width=220,
            corner_radius=0,
            fg_color=SIDEBAR
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        self.content = ctk.CTkFrame(
            self,
            fg_color=BG,
            corner_radius=0
        )
        self.content.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=12,
            pady=12
        )

        self.create_sidebar()

    def create_sidebar(self):
        """Populate the sidebar with navigation and application details."""

        logo = ctk.CTkLabel(
            self.sidebar,
            text="STUDY\nPLANNER",
            font=("Arial", 25, "bold"),
            text_color=ACCENT
        )
        logo.pack(pady=(35, 10))

        version = ctk.CTkLabel(
            self.sidebar,
            text="ACADEMIC PRODUCTIVITY 2.0",
            font=("Arial", 9),
            text_color=MUTED
        )
        version.pack(pady=(0, 35))

        navigation = [
            ("⌂   Dashboard", self.show_dashboard),
            ("▣   Assignments", self.show_assignments),
            ("◷   Study Sessions", self.show_sessions),
            ("▦   Calendar", self.show_calendar),
            ("▤   Analytics", self.show_analytics),
        ]

        for label, command in navigation:
            button = ctk.CTkButton(
                self.sidebar,
                text=label,
                command=command,
                anchor="w",
                height=45,
                corner_radius=9,
                fg_color="transparent",
                hover_color=CARD,
                text_color=TEXT,
                font=("Arial", 13)
            )
            button.pack(fill="x", padx=15, pady=5)

        footer = ctk.CTkLabel(
            self.sidebar,
            text="STUDY PLANNER v2.0\nBuilt with Python",
            text_color=MUTED,
            font=("Arial", 10)
        )
        footer.pack(side="bottom", pady=25)

# ----------------------------
# PAGE MANAGEMENT
# ----------------------------

    def clear_page(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def page_header(self, title, subtitle):
        header = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        header.pack(fill="x", pady=(10, 25))

        ctk.CTkLabel(
            header,
            text=title,
            font=("Arial", 27, "bold"),
            text_color=TEXT
        ).pack(anchor="w", pady=(5, 0))

    def create_scroll_area(self):
        area = ctk.CTkScrollableFrame(
            self.content,
            fg_color="transparent"
        )

        area.pack(fill="both", expand=True)

        return area

# -----------------------
# DASHBOARD
# -----------------------

    def show_dashboard(self):
        self.clear_page()

        self.page_header(
            "Dashboard",
            "Your academic overview and daily productivity."
        )

        stats = db.get_statistics()

        cards = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        cards.pack(fill="x", pady=5)

        values = [
            ("Assignments", stats["total"], ACCENT),
            ("Completed", stats["completed"], GREEN),
            ("Pending", stats["pending"], YELLOW),
            ("Study Hours", f"{stats['hours']:.1f}", ACCENT)
        ]

        for i, (title, value, color) in enumerate(values):
            cards.grid_columnconfigure(i, weight=1)

            card = ctk.CTkFrame(
                cards,
                fg_color=CARD,
                corner_radius=14
            )
            card.grid(
                row=0,
                column=i,
                sticky="ew",
                padx=5,
                pady=5
            )

            ctk.CTkLabel(
                card,
                text=str(value),
                text_color=color,
                font=("Arial", 27, "bold")
            ).pack(anchor="w", padx=15, pady=(0, 15))

        area = self.create_scroll_area()

        ctk.CTkLabel(
            area,
            text="Upcoming Assignments",
            font=("Arial", 19, "bold"),
            text_color=TEXT
        ).pack(anchor="w", pady=(15, 12))

        today = date.today()
        upcoming = [
            task for task in db.get_assignments()
            if task[5] == "Pending"
            and datetime.strptime(task[3], "%Y-%m-%d").date() >= today
        ]

        if not upcoming:
            ctk.CTkLabel(
                area,
                text="No upcoming assignments. You're all caught up!",
                text_color=MUTED
            ).pack(anchor="w", pady=15)
        else:
            for task in upcoming[:8]:
                card = ctk.CTkFrame(
                    area,
                    fg_color=CARD,
                    corner_radius=10
                )
                card.pack(fill="x", pady=5)

                remaining = (
                    datetime.strptime(task[3], "%Y-%m-%d").date() - today
                ).days

                ctk.CTkLabel(
                    card,
                    text=f"{task[2]} | {task[1]}",
                    font=("Arial", 14, "bold"),
                    text_color=TEXT
                ).pack(anchor="w", padx=15, pady=(12, 4))

                ctk.CTkLabel(
                    card,
                    text=f"Deadline: {task[3]} | {remaining} days remaining",
                    text_color=MUTED
                ).pack(anchor="w", padx=15, pady=(0, 12))

        if stats["overdue"] > 0:
            ctk.CTkLabel(
                area,
                text=f"Warning: {stats['overdue']} overdue assignments.",
                text_color=RED,
                font=("Arial", 13, "bold")
            ).pack(anchor="w", pady=15)

# --------------------------------
# ASSIGNMENTS PAGE
# --------------------------------

    def show_assignments(self):

        self.clear_page()

        self.page_header(
            "Assignments",
            "Manage your accademic tasks and deadlines."
        )

        toolbar = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        toolbar.pack(fill="x", pady=10)

        ctk.CTkButton(
            toolbar,
            text="+ Add Assignment",
            command=self.assignment_dialog,
            fg_color=ACCENT
        ).pack(side="left")

        self.assignment_search = ctk.CTkEntry(
            toolbar,
            placeholder_text="Search assignments...",
            width=230
        )

        self.assignment_search.pack(side="right")

        self.assignment_search.bind(
            "<KeyRelease>",
            lambda event:
            self.refresh_assignments()
        )

        self.assignment_area = ctk.CTkScrollableFrame(
            self.content,
            fg_color="transparent"
        )

        self.assignment_area.pack(fill="both", expand=True)

        self.refresh_assignments()

    def refresh_assignments(self):

        if not hasattr(self, "assignment_area"):
            return

        for widget in self.assignment_area.winfo_children():
            widget.destroy()

        search = self.assignment_search.get().lower()

        for task in db.get_assignments():

            if search and search not in (
                task[1] + " " + task[2]
            ).lower():
                continue

            card = ctk.CTkFrame(
                self.assignment_area,
                fg_color=CARD,
                corner_radius=12
            )

            card.pack(fill="x", pady=6)

            top = ctk.CTkFrame(
                card,
                fg_color="transparent"
            )

            top.pack(fill="x", padx=15, pady=(12, 5))

            ctk.CTkLabel(
                top,
                text=task[2],
                font=("Arial", 15, "bold"),
                text_color=TEXT
            ).pack(side="left")

            status_color = (
                GREEN if task[5] == "Completed" else YELLOW
            )

            ctk.CTkLabel(
                top,
                text=task[5],
                text_color=status_color
            ).pack(side="right")

            ctk.CTkLabel(
                card,
                text=(
                    f"Subject: {task[1]}  "
                    f"Deadline: {task[3]}  "
                    f"Priority: {task[4]}"
                ),
                text_color=MUTED
            ).pack(anchor="w", padx=15, pady=5)

            buttons = ctk.CTkFrame(
                card,
                fg_color="transparent"
            )

            buttons.pack(anchor="e", padx=10, pady=8)

            if task[5] != "Completed":

                ctk.CTkButton(
                    buttons,
                    text="Complete",
                    width=85,
                    fg_color=GREEN,
                    command=lambda i=task[0]: self.complete_task(i)
                ).pack(side="left", padx=3)

                ctk.CTkButton(
                    buttons,
                    text="Edit",
                    width=65,
                    fg_color=ACCENT,
                    command=lambda t=task: self.assignment_dialog(t)
                ).pack(side="left", padx=3)

                ctk.CTkButton(
                    buttons,
                    text="Delete",
                    width=65,
                    fg_color=RED,
                    command=lambda i=task[0]: self.remove_task(i)
                ).pack(side="left", padx=3)

    def assignment_dialog(self, task=None):

        window = ctk.CTkToplevel(self)
        window.title("Assignment Details")
        window.geometry("420x510")
        window.resizable(False, False)

        window.configure(fg_color=BG)
        window.transient(self)
        window.grab_set()

        ctk.CTkLabel(
            window,
            text="Edit Assignment"
            if task else "New Assignment",
            font=("Arial", 23, "bold")
        ).pack(pady=20)

        subject = ctk.CTkEntry(
            window,
            placeholder_text="Subject name",
            width=320
        )
        subject.pack(pady=10)

        title = ctk.CTkEntry(
            window,
            placeholder_text="Assignment title",
            width=320
        )
        title.pack(pady=10)

        deadline = ctk.CTkEntry(
            window,
            placeholder_text="Deadline YYYY-MM-DD",
            width=320
        )
        deadline.pack(pady=10)

        priority = ctk.CTkOptionMenu(
            window,
            values=["Low", "Medium", "High"],
            width=320
        )
        priority.pack(pady=10)

        if task:
            subject.insert(0, task[1])
            title.insert(0, task[2])
            deadline.insert(0, task[3])
            priority.set(task[4])

        def save():
            s = subject.get().strip()
            t = title.get().strip()
            d = deadline.get().strip()
            p = priority.get().strip()

            if not s or not t:
                messagebox.showerror(
                    "Missing information",
                    "Enter both subject and assignment title.",
                    parent=window
                )
                return

            try:
                datetime.strptime(d, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror(
                    "Invalid date",
                    "Use YYYY-MM-DD for the deadline.",
                    parent=window
                )
                return

            db.add_subject(s)

            if task:
                db.update_assignment(
                    task[0], s, t, d, p
                )
            else:
                db.add_assignment(s, t, d, p)

            window.destroy()
            self.show_assignments()

        ctk.CTkButton(
            window,
            text="Save Assignment",
            width=320,
            height=42,
            command=save,
            fg_color=ACCENT
        ).pack(pady=25)

    def complete_task(self, task_id):

        db.complete_assignment(task_id)
        self.show_assignments()

    def remove_task(self, task_id):

        confirm = messagebox.askyesno(
            "Delete Assignment",
            "Are you sure you want to delete thi assignment?"
        )

        if confirm:

            db.delete_assignment(task_id)
            self.show_assignments()

# ----------------------------
# STUDY SESSIONS
# ----------------------------

    def show_sessions(self):

        self.clear_page()

        self.page_header(
            "Study Sessions",
            "Record and monitor your study activities."
        )

        ctk.CTkButton(
            self.content,
            text="+ Add Study Session",
            command=self.session_dialog,
            fg_color=ACCENT
        ).pack(anchor="w", pady=(0, 15))

        area = self.create_scroll_area()
        sessions = db.get_sessions()

        if not sessions:
            ctk.CTkLabel(
                area,
                text="No study sessions recorded yet.",
                text_color=MUTED
            ).pack(pady=30)
        else:
            for session in sessions:
                card = ctk.CTkFrame(
                    area,
                    fg_color=CARD,
                    corner_radius=10
                )

                card.pack(fill="x", pady=5)

                ctk.CTkLabel(
                    card,
                    text=session[2],
                    font=("Arial", 16, "bold")
                ).pack(anchor="w", padx=15, pady=(12, 5))

                ctk.CTkLabel(
                    card,
                    text=(
                        f"Subject: {session[1]} | "
                        f"Date: {session[3]} | "
                        f"Duration: {session[4]} hours"
                    ),
                    text_color=MUTED
                ).pack(anchor="w", padx=15, pady=(0, 12))

    def session_dialog(self):

        window = ctk.CTkToplevel(self)
        window.title("New Study Session")
        window.geometry("400x440")

        window.configure(fg_color=BG)
        window.transient(self)
        window.grab_set()

        ctk.CTkLabel(
            window,
            text="New Study Session",
            font=("Arial", 22, "bold")
        ).pack(pady=20)

        subject = ctk.CTkEntry(
            window,
            placeholder_text="Subject",
            width=300
        )
        subject.pack(pady=10)

        topic = ctk.CTkEntry(
            window,
            placeholder_text="Topic studied",
            width=300
        )
        topic.pack(pady=10)

        session_date = ctk.CTkEntry(
            window,
            placeholder_text="Date YYYY-MM-DD",
            width=300
        )
        session_date.pack(pady=10)

        session_date.insert(0, date.today().isoformat())

        duration = ctk.CTkEntry(
            window,
            placeholder_text="Duration in hours",
            width=300
        )
        duration.pack(pady=10)

        def save():

            s = subject.get().strip()
            t = topic.get().strip()
            d = session_date.get().strip()

            try:
                datetime.strptime(d, "%Y-%m-%d")
                h = float(duration.get())

                if h <= 0:
                    raise ValueError

            except ValueError:
                messagebox.showerror(
                    "Invalid input",
                    "Enter a valid date and positive duration.",
                    parent=window
                )
                return

            if not s or not t:
                messagebox.showerror(
                    "Missing information",
                    "Enter a subject and topic.",
                    parent=window
                )
                return

            db.add_subject(s)
            db.add_session(s, t, d, h)

            window.destroy()
            self.show_sessions()

        ctk.CTkButton(
            window,
            text="Save Session",
            command=save,
            width=300,
            fg_color=ACCENT
        ).pack(pady=20)

# ----------------------------
# CALENDAR
# ----------------------------

    def show_calendar(self):

        self.clear_page()

        self.page_header(
            "Academic Calendar",
            "Keep an eye on your upcoming deadlines."
        )

        navigation = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        navigation.pack(fill="x", pady=10)

        ctk.CTkButton(
            navigation,
            text="< Previous",
            width=100,
            command=lambda: self.change_month(-1)
        ).pack(side="left")

        self.month_label = ctk.CTkLabel(
            navigation,
            text="",
            font=("Arial", 19, "bold")
        )
        self.month_label.pack(side="left", expand=True)

        ctk.CTkButton(
            navigation,
            text="Next >",
            width=100,
            command=lambda: self.change_month(1)
        ).pack(side="right")

        self.calendar_area = ctk.CTkFrame(
            self.content,
            fg_color=CARD,
            corner_radius=12
        )
        self.calendar_area.pack(
            fill="both",
            expand=True,
            pady=10
        )

        self.render_calendar()

    def change_month(self, direction):

        year = self.calendar_date.year
        month = self.calendar_date.month + direction

        if month > 12:
            month = 1
            year += 1
        elif month < 1:
            month = 12
            year -= 1

        self.calendar_date = date(year, month, 1)
        self.render_calendar()

    def render_calendar(self):

        for widget in self.calendar_area.winfo_children():
            widget.destroy()

        year = self.calendar_date.year
        month = self.calendar_date.month

        self.month_label.configure(
            text=f"{calendar.month_name[month]} {year}"
        )

        weekdays = ["Mon", "Tue", "Wed", "Thur", "Fri", "Sat", "Sun"]

        for column, day_name in enumerate(weekdays):
            self.calendar_area.grid_columnconfigure(column, weight=1)

            ctk.CTkLabel(
                self.calendar_area,
                text=day_name,
                font=("Arial", 12, "bold"),
                text_color=ACCENT
            ).grid(
                row=0,
                column=column,
                padx=3,
                pady=12
            )

        month_data = calendar.monthcalendar(year, month)
        assignments = db.get_assignments()
        deadline_dates = {
            task[3] for task in assignments
            if task[5] == "Pending"
        }

        for row, week in enumerate(month_data, start=1):
            self.calendar_area.grid_rowconfigure(row, weight=1)

            for column, day_number in enumerate(week):
                if day_number == 0:
                    continue

                current = date(year, month, day_number)
                key = current.isoformat()
                is_today = current == date.today()
                has_deadline = key in deadline_dates

                color = (
                    RED if has_deadline
                    else ACCENT if is_today
                    else BG
                )

                day = ctk.CTkButton(
                    self.calendar_area,
                    text=str(day_number),
                    fg_color=color,
                    hover_color=ACCENT,
                    height=48,
                    command=lambda d=key: self.show_day_details(d)
                )
                day.grid(
                    row=row,
                    column=column,
                    padx=3,
                    pady=3,
                    sticky="nsew"
                )

    def show_day_details(self, selected_date):

        tasks = [
            task for task in db.get_assignments()
            if task[3] == selected_date
        ]
        sessions = [
            session for session in db.get_sessions()
            if session[3] == selected_date
        ]

        details = []
        for task in tasks:
            details.append(
                f"Assignment: {task[2]} ({task[5]})"
            )

        for session in sessions:
            details.append(
                f"Study: {session[2]} ({session[4]} hours)"
            )

        message = "\n".join(details) if details else "Nothing scheduled."
        messagebox.showinfo(selected_date, message)

# ------------------------
# ANALYTICS
# ------------------------

    def show_analytics(self):

        self.clear_page()

        self.page_header(
            "Academic Analytics",
            "Understand your academic performance."
        )

        area = self.scrollable_area()

        stats = db.get_statistics()

        completion = (
            stats["completed"] / stats["total"] * 100
            if stats["total"] > 0 else 0
        )

        self.analytics_card(
            area,
            "Assignment Completion",
            f"{completion:.1f}%"
        )

        self.analytics_card(
            area,
            "Pending Assignments",
            str(stats["pending"])
        )

        self.analytics_card(
            area,
            "Overdue Assignments",
            str(stats["overdue"])
        )

        ctk.CTkLabel(
            area,
            text="Completion Progress",
            font=("Arial", 17, "bold")
        ).pack(anchor="w", pady=(20, 10))

        progress = ctk.CTkProgressBar(
            area,
            width=400,
            height=18,
            progress_color=GREEN
        )

        progress.pack(anchor="w", pady=10)

        progress.set(completion / 100)

    def analytics_card(self, parent, title, value):
        card = ctk.CTkFrame(
            parent,
            fg_color=CARD,
            corner_radius=12
        )

        card.pack(fill="x", pady=6)

        ctk.CTkLabel(
            card,
            text=title,
            text_color=MUTED
        ).pack(anchor="w", padx=15, pady=(12, 5))

        ctk.CTkLabel(
            card,
            text=value,
            font=("Arial", 24, "bold"),
            text_color=ACCENT
        ).pack(anchor="w", padx=15, pady=(0, 12))

# -----------------------------
# REMINDERS 
# -----------------------------

    def check_reminders(self):

        today = date.today()

        for task in db.get_assignments():
            if task[5] == "Completed":
                continue

            try:
                deadline = datetime.strptime(
                    task[3],
                    "%Y-%m-%d"
                ).date()

            except ValueError:
                continue

            remaining = (deadline - today).days

            if 0 <= remaining <= 2:
                key = task[0]

                if key not in self.reminded_tasks:

                    self.reminded_tasks.add(key)

                    messagebox.showwarning(
                        "Assignment Reminder",
                        f"{task[2]}\n"
                        f"Subject: {task[1]}\n"
                        f"Deadline: {task[3]}\n"
                        f"Days remaining: {remaining}",
                        parent=self
                    )

                    self.after(60000, self.check_reminders)

# -----------------------------
# START APPLICATION
# -----------------------------

if __name__ == "__main__":

    app = StudyPlanner()
    app.mainloop()

    