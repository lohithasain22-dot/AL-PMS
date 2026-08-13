"""
Leave Request Screen (Employee only)
Form with calendar date pickers, leave-balance sidebar, and history.
"""

import customtkinter as ctk
from tkinter import messagebox
import datetime
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from functions import (
    get_user_leave_balance, get_user_leave_requests, submit_leave_request
)
from screens.date_picker import DatePickerEntry


class LeaveRequestScreen(ctk.CTkFrame):
    """Leave request screen for employees."""

    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="#F5F5F5")
        self.controller = controller
        self.pack(fill="both", expand=True)

        self.user    = self.controller.current_user
        self.user_id = self.controller.current_user_id

        self.create_navbar()
        self.create_leave_content()

    # ================================================================== #
    #  Nav bar
    # ================================================================== #
    def create_navbar(self):
        navbar = ctk.CTkFrame(self, height=70, fg_color="#280905", corner_radius=0)
        navbar.pack(fill="x", side="top")
        navbar.pack_propagate(False)

        logo = ctk.CTkFrame(navbar, width=50, height=50, fg_color="#C3110C", corner_radius=25)
        logo.place(x=20, y=10)
        ctk.CTkLabel(logo, text="P", font=("Arial", 24, "bold"), text_color="white").place(relx=0.5, rely=0.5, anchor="center")

        nav_buttons = [
            ("Dashboard",      lambda: self.controller.show_employee_dashboard()),
            ("Payroll",        lambda: self.controller.show_payroll_screen()),
            ("Leave Requests", lambda: self.controller.show_leave_request_screen()),
            ("Reports",        self.show_reports),
            ("Profile",        self.show_profile),
        ]
        x_pos = 100
        for text, command in nav_buttons:
            ctk.CTkButton(
                navbar, text=text, width=120, height=35,
                fg_color="transparent" if text != "Leave Requests" else "#FFFFFF",
                hover_color="#FFFFFF", font=("Arial", 15),
                text_color="white" if text != "Leave Requests" else "black", corner_radius=5, command=command
            ).place(x=x_pos, y=17)
            x_pos += 140

        user_frame = ctk.CTkFrame(navbar, fg_color="transparent")
        user_frame.place(x=1640, y=15)

        avatar = ctk.CTkFrame(user_frame, width=40, height=40, fg_color="#C3110C", corner_radius=20)
        avatar.pack(side="left", padx=(0, 12))
        initials = f"{self.user['FirstName'][0]}{self.user['LastName'][0]}"
        ctk.CTkLabel(avatar, text=initials, font=("Arial", 14, "bold"), text_color="white").place(relx=0.5, rely=0.5, anchor="center")

        user_info = ctk.CTkFrame(user_frame, fg_color="transparent")
        user_info.pack(side="left", padx=(0, 20))
        ctk.CTkLabel(user_info, text=f"{self.user['FirstName']} {self.user['LastName']}", font=("Arial", 14, "bold"), text_color="white").pack(anchor="w")
        ctk.CTkLabel(user_info, text="Employee", font=("Arial", 12), text_color="#FFFFFF").pack(anchor="w")

        ctk.CTkButton(
            navbar, text="Logout", width=80, height=35,
            fg_color="#E6501B", hover_color="#C3110C",
            font=("Arial", 14, "bold"), text_color="white",
            corner_radius=5, command=self.logout
        ).place(x=1800, y=17)

    # ================================================================== #
    #  Content
    # ================================================================== #
    def create_leave_content(self):
        container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=30, pady=20)

        # Back button
        back_bar = ctk.CTkFrame(container, fg_color="transparent", height=40)
        back_bar.pack(fill="x", pady=(0, 6))
        back_bar.pack_propagate(False)
        ctk.CTkButton(
            back_bar, text="← Back to Dashboard", width=185, height=34,
            fg_color="#EEEEEE", hover_color="#DDDDDD", text_color="#280905",
            font=("Arial", 13, "bold"), corner_radius=6,
            command=lambda: self.controller.show_employee_dashboard()
        ).pack(side="left")

        # Page header
        header = ctk.CTkFrame(container, fg_color="white", corner_radius=10, height=80)
        header.pack(fill="x", pady=(0, 20))
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="Request Leave", font=("Arial", 26, "bold"), text_color="#280905").place(x=30, y=15)
        ctk.CTkLabel(header, text="Dashboard / Leave Requests / New Request", font=("Arial", 14), text_color="#666666").place(x=30, y=50)

        # Two-column layout
        main_grid = ctk.CTkFrame(container, fg_color="transparent")
        main_grid.pack(fill="both", expand=True)

        self.create_leave_form(main_grid)
        self.create_sidebar(main_grid)

    # ------------------------------------------------------------------ #
    def create_leave_form(self, parent):
        form = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        form.pack(side="left", fill="both", expand=True, padx=(0, 10))

        ctk.CTkLabel(form, text="New Leave Request", font=("Arial", 20, "bold"), text_color="#280905").pack(anchor="w", padx=30, pady=(25, 20))

        ctk.CTkFrame(form, height=2, fg_color="#F0F0F0").pack(fill="x", padx=30, pady=(0, 20))

        # Info box
        info_box = ctk.CTkFrame(form, fg_color="#FFF5F5", border_width=1, border_color="#FFDDDD", corner_radius=6, height=70)
        info_box.pack(fill="x", padx=30, pady=(0, 25))
        info_box.pack_propagate(False)
        ctk.CTkLabel(
            info_box,
            text="📌 Important Information\nPlease submit at least 3 days in advance. Emergency leaves can be submitted retrospectively.",
            font=("Arial", 13), text_color="#666666", justify="left"
        ).place(x=15, y=8)

        # Leave Type
        ctk.CTkLabel(form, text="Leave Type *", font=("Arial", 14, "bold"), text_color="#280905").pack(anchor="w", padx=30, pady=(0, 8))
        self.leave_type = ctk.CTkComboBox(
            form, width=680, height=40, border_width=2, border_color="#DDDDDD",
            fg_color="white", text_color="#333333", button_color="#C3110C",
            button_hover_color="#E6501B", dropdown_fg_color="white",
            values=["Select Leave Type", "Vacation", "Sick", "Personal", "Unpaid", "FMLA", "Bereavement"],
            font=("Arial", 14), state="readonly"
        )
        self.leave_type.set("Select Leave Type")
        self.leave_type.pack(padx=30, pady=(0, 20))

        # Date pickers — side by side
        date_row = ctk.CTkFrame(form, fg_color="transparent")
        date_row.pack(fill="x", padx=30, pady=(0, 20))

        self.start_picker = DatePickerEntry(
            date_row, label_text="Start Date *",
            initial_date=None, entry_width=310
        )
        self.start_picker.pack(side="left", padx=(0, 20))

        self.end_picker = DatePickerEntry(
            date_row, label_text="End Date *",
            initial_date=None, entry_width=310
        )
        self.end_picker.pack(side="left")

        # Total Days (auto-updated when dates change — display only)
        ctk.CTkLabel(form, text="Total Days (auto-calculated)", font=("Arial", 14, "bold"), text_color="#280905").pack(anchor="w", padx=30, pady=(0, 8))
        self.total_days_var = ctk.StringVar(value="Select dates above")
        total_days_entry = ctk.CTkEntry(
            form, width=680, height=40, border_width=2, border_color="#DDDDDD",
            fg_color="#F5F5F5", text_color="#333333", font=("Arial", 14),
            state="readonly", textvariable=self.total_days_var
        )
        total_days_entry.pack(padx=30, pady=(0, 20))

        # Reason
        ctk.CTkLabel(form, text="Reason for Leave *", font=("Arial", 14, "bold"), text_color="#280905").pack(anchor="w", padx=30, pady=(0, 8))
        self.reason = ctk.CTkTextbox(
            form, width=680, height=100, border_width=2, border_color="#DDDDDD",
            fg_color="white", text_color="#333333", font=("Arial", 14)
        )
        self.reason.pack(padx=30, pady=(0, 20))

        # Emergency contact
        ctk.CTkLabel(form, text="Contact During Leave (optional)", font=("Arial", 14, "bold"), text_color="#280905").pack(anchor="w", padx=30, pady=(0, 8))
        self.contact = ctk.CTkEntry(
            form, width=680, height=40, border_width=2, border_color="#DDDDDD",
            fg_color="white", text_color="#333333",
            placeholder_text="Emergency contact number", font=("Arial", 14)
        )
        self.contact.pack(padx=30, pady=(0, 20))

        # Backup person
        ctk.CTkLabel(form, text="Backup Person (optional)", font=("Arial", 14, "bold"), text_color="#280905").pack(anchor="w", padx=30, pady=(0, 8))
        self.backup = ctk.CTkComboBox(
            form, width=680, height=40, border_width=2, border_color="#DDDDDD",
            fg_color="white", text_color="#333333", button_color="#C3110C",
            button_hover_color="#E6501B", dropdown_fg_color="white",
            values=["Select a colleague", "Sarah Johnson", "Michael Brown", "Emily Davis", "David Wilson"],
            font=("Arial", 14), state="readonly"
        )
        self.backup.set("Select a colleague")
        self.backup.pack(padx=30, pady=(0, 25))

        # Submit
        ctk.CTkButton(
            form, text="Submit Leave Request", width=680, height=45,
            fg_color="#C3110C", hover_color="#E6501B",
            font=("Arial", 16, "bold"), text_color="white", corner_radius=6,
            command=self.submit_request
        ).pack(padx=30, pady=(0, 30))

    # ------------------------------------------------------------------ #
    def create_sidebar(self, parent):
        sidebar = ctk.CTkFrame(parent, fg_color="transparent", width=400)
        sidebar.pack(side="right", fill="y")
        sidebar.pack_propagate(False)

        # Leave Balance
        balance_frame = ctk.CTkFrame(sidebar, fg_color="white", corner_radius=10)
        balance_frame.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(balance_frame, text="Your Leave Balance", font=("Arial", 18, "bold"), text_color="#280905").pack(anchor="w", padx=25, pady=(20, 15))
        ctk.CTkFrame(balance_frame, height=2, fg_color="#F0F0F0").pack(fill="x", padx=25, pady=(0, 15))

        balance = get_user_leave_balance(self.user_id)
        for leave_type, days in balance.items():
            self._create_balance_card(balance_frame, leave_type, days)

        # Recent requests
        history_frame = ctk.CTkFrame(sidebar, fg_color="white", corner_radius=10)
        history_frame.pack(fill="both", expand=True)

        ctk.CTkLabel(history_frame, text="Recent Requests", font=("Arial", 18, "bold"), text_color="#280905").pack(anchor="w", padx=25, pady=(20, 15))
        ctk.CTkFrame(history_frame, height=2, fg_color="#F0F0F0").pack(fill="x", padx=25, pady=(0, 15))

        requests = get_user_leave_requests(self.user_id, limit=3)
        if requests:
            for req in requests:
                self._create_history_item(history_frame, req)
        else:
            ctk.CTkLabel(history_frame, text="No recent requests", font=("Arial", 14), text_color="#999999").pack(pady=30)

    # ------------------------------------------------------------------ #
    def _create_balance_card(self, parent, leave_type, days):
        card = ctk.CTkFrame(parent, fg_color="#FAFAFA", corner_radius=6, height=80)
        card.pack(fill="x", padx=25, pady=(0, 12))
        card.pack_propagate(False)

        ctk.CTkFrame(card, width=3, height=80, fg_color="#C3110C", corner_radius=0).place(x=0, y=0)
        ctk.CTkLabel(card, text=f"{leave_type} Leave", font=("Arial", 13), text_color="#666666").place(x=15, y=15)
        ctk.CTkLabel(card, text=str(days), font=("Arial", 24, "bold"), text_color="#280905").place(x=15, y=35)
        ctk.CTkLabel(card, text="days remaining", font=("Arial", 12), text_color="#666666").place(x=50, y=48)

    def _create_history_item(self, parent, req):
        item = ctk.CTkFrame(parent, fg_color="#FAFAFA", corner_radius=5, height=110)
        item.pack(fill="x", padx=25, pady=(0, 12))
        item.pack_propagate(False)

        ctk.CTkFrame(item, width=3, height=110, fg_color="#C3110C", corner_radius=0).place(x=0, y=0)
        ctk.CTkLabel(item, text=f"Requested on {req['CreatedAt'].strftime('%b %d, %Y')}", font=("Arial", 12), text_color="#666666").place(x=15, y=12)
        ctk.CTkLabel(item, text=f"{req['LeaveType']} Leave", font=("Arial", 14, "bold"), text_color="#280905").place(x=15, y=35)
        ctk.CTkLabel(item, text=f"{req['Start_date'].strftime('%b %d')} – {req['End_date'].strftime('%b %d, %Y')} ({req['TotalDays']} days)", font=("Arial", 13), text_color="#666666").place(x=15, y=60)

        colors_map = {'Pending': ('#FFF3CD', '#856404'), 'Approved': ('#D4EDDA', '#155724'), 'Denied': ('#F8D7DA', '#721C24')}
        bg, fg = colors_map.get(req['Status'], ('#F0F0F0', '#666666'))
        badge = ctk.CTkFrame(item, fg_color=bg, corner_radius=12, height=24)
        badge.place(x=15, y=80)
        ctk.CTkLabel(badge, text=req['Status'], font=("Arial", 11, "bold"), text_color=fg, padx=12).pack()

    # ================================================================== #
    #  Submit
    # ================================================================== #
    def submit_request(self):
        leave_type  = self.leave_type.get()
        start_date  = self.start_picker.get_date()
        end_date    = self.end_picker.get_date()
        reason_text = self.reason.get("1.0", "end-1c").strip()

        if leave_type == "Select Leave Type":
            messagebox.showerror("Validation", "Please select a leave type.")
            return
        if not start_date:
            messagebox.showerror("Validation", "Please select a start date.")
            return
        if not end_date:
            messagebox.showerror("Validation", "Please select an end date.")
            return
        if end_date < start_date:
            messagebox.showerror("Validation", "End date must be on or after the start date.")
            return
        if not reason_text:
            messagebox.showerror("Validation", "Please provide a reason for your leave.")
            return

        total_days = (end_date - start_date).days + 1
        self.total_days_var.set(f"{total_days} day{'s' if total_days != 1 else ''}")

        success, message = submit_leave_request(self.user_id, leave_type, start_date, end_date, reason_text)
        if success:
            messagebox.showinfo("Submitted", message)
            self.controller.show_leave_request_screen()
        else:
            messagebox.showerror("Error", message)

    # ================================================================== #
    #  Navigation
    # ================================================================== #
    def show_reports(self):
        self.controller.show_employee_reports_screen()

    def show_profile(self):
        self.controller.show_profile_screen()

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.controller.logout()
