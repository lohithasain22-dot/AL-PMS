"""
DatePickerEntry — a reusable date-picker composite widget.

Usage example
-------------
    picker = DatePickerEntry(parent_frame, label_text="Start Date *",
                             initial_date=datetime.date.today())
    picker.pack(...)

    # Reading
    d = picker.get_date()   # datetime.date object  (or None)
    s = picker.get()        # formatted string "mm/dd/yyyy"
"""

import customtkinter as ctk
import datetime
from typing import Optional

try:
    from tkcalendar import Calendar
    _HAS_TKCALENDAR = True
except ImportError:
    _HAS_TKCALENDAR = False


class DatePickerEntry(ctk.CTkFrame):
    """
    A label + entry row with a calendar-icon button.
    Clicking the button opens a modal popup with a tkcalendar Calendar.
    Falls back to a plain CTkEntry if tkcalendar is unavailable.
    """

    def __init__(self, parent, label_text: str = "Date",
                 initial_date: datetime.date = None,
                 entry_width: int = 310,
                 **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)

        self._date: datetime.date | None = initial_date

        # Label
        ctk.CTkLabel(
            self, text=label_text,
            font=("Arial", 14, "bold"), text_color="#280905"
        ).pack(anchor="w", pady=(0, 6))

        # Entry + button row
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x")

        self._entry = ctk.CTkEntry(
            row, width=entry_width, height=42,
            border_width=2, border_color="#DDDDDD",
            fg_color="white", text_color="#333333",
            placeholder_text="mm/dd/yyyy", font=("Arial", 14),
            state="readonly"
        )
        self._entry.pack(side="left")

        self._cal_btn = ctk.CTkButton(
            row, text="📅", width=44, height=42,
            fg_color="#C3110C", hover_color="#E6501B",
            text_color="white", font=("Arial", 18),
            corner_radius=6,
            command=self._open_calendar
        )
        self._cal_btn.pack(side="left", padx=(6, 0))

        if initial_date:
            self._set_display(initial_date)

    # ------------------------------------------------------------------ #
    def _set_display(self, d: datetime.date):
        self._date = d
        self._entry.configure(state="normal")
        self._entry.delete(0, "end")
        self._entry.insert(0, d.strftime("%m/%d/%Y"))
        self._entry.configure(state="readonly")

    def _open_calendar(self):
        if not _HAS_TKCALENDAR:
            ctk.CTkInputDialog(
                text="Enter date (mm/dd/yyyy):",
                title="Enter Date"
            )
            return

        top = ctk.CTkToplevel(self)
        top.title("Select Date")
        top.geometry("310x310")
        top.resizable(False, False)
        top.grab_set()
        top.lift()
        top.focus_force()

        # Position near the button
        try:
            bx = self._cal_btn.winfo_rootx()
            by = self._cal_btn.winfo_rooty() + self._cal_btn.winfo_height() + 4
            top.geometry(f"310x310+{bx}+{by}")
        except Exception:
            pass

        start = self._date or datetime.date.today()

        cal = Calendar(
            top,
            selectmode="day",
            year=start.year, month=start.month, day=start.day,
            date_pattern="mm/dd/yyyy",
            background="#280905", foreground="white",
            headersbackground="#C3110C", headersforeground="white",
            selectbackground="#E6501B", selectforeground="white",
            weekendbackground="#FFF5F5", weekendforeground="#C3110C",
            normalbackground="white", normalforeground="#333333",
            font=("Arial", 11)
        )
        cal.pack(fill="both", expand=True, padx=8, pady=8)

        def _confirm():
            date_str = cal.get_date()          # "mm/dd/yyyy"
            try:
                d = datetime.datetime.strptime(date_str, "%m/%d/%Y").date()
                self._set_display(d)
            except ValueError:
                pass
            top.destroy()

        ctk.CTkButton(
            top, text="Select Date",
            fg_color="#C3110C", hover_color="#E6501B",
            font=("Arial", 13, "bold"), text_color="white",
            height=36, command=_confirm
        ).pack(fill="x", padx=8, pady=(0, 8))

    # ------------------------------------------------------------------ #
    def get_date(self) -> Optional[datetime.date]:
        """Return the selected date as a datetime.date, or None."""
        return self._date

    def get(self) -> str:
        """Return the date as a formatted string 'mm/dd/yyyy', or ''."""
        return self._entry.get()

    def set_date(self, d: datetime.date):
        self._set_display(d)
