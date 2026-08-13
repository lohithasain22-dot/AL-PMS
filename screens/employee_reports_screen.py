"""
Employee Reports Screen (Employee only)
Generates real PDF and Excel reports from live data.
"""

import os
import subprocess
import platform
import customtkinter as ctk
from tkinter import messagebox
import datetime

from functions import (
    get_user_details,
    get_employee_payroll_report,
    get_employee_leave_report,
    get_user_ytd_summary,
)
from report_generator import generate_pdf_report, generate_excel_report


def _open_file(path: str):
    """Open a file with the system default application."""
    try:
        if platform.system() == "Windows":
            os.startfile(path)
        elif platform.system() == "Darwin":
            subprocess.call(["open", path])
        else:
            subprocess.call(["xdg-open", path])
    except Exception:
        pass


class EmployeeReportsScreen(ctk.CTkFrame):
    """Employee reports screen with real PDF / Excel generation."""

    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="#F5F5F5")
        self.controller = controller
        self.pack(fill="both", expand=True)

        self.user    = self.controller.current_user
        self.user_id = self.controller.current_user_id

        self.create_navbar()
        self.create_reports_content()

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
            ("Profile",        lambda: self.controller.show_profile_screen()),
        ]
        x_pos = 100
        for text, command in nav_buttons:
            ctk.CTkButton(
                navbar, text=text, width=120, height=35,
                fg_color="transparent" if text != "Reports" else "#FFFFFF",
                hover_color="#FFFFFF", font=("Arial", 15),
                text_color="white" if text != "Reports" else "black", corner_radius=5, command=command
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

        ctk.CTkButton(navbar, text="Logout", width=80, height=35, fg_color="#E6501B", hover_color="#C3110C", font=("Arial", 14, "bold"), text_color="white", corner_radius=5, command=self.logout).place(x=1800, y=17)

    # ================================================================== #
    def create_reports_content(self):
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
        header = ctk.CTkFrame(container, fg_color="white", corner_radius=10, height=100)
        header.pack(fill="x", pady=(0, 20))
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="My Reports & Documents", font=("Arial", 26, "bold"), text_color="#280905").place(x=30, y=20)
        ctk.CTkLabel(header, text="Generate and download your personal reports as PDF or Excel", font=("Arial", 15), text_color="#666666").place(x=30, y=58)

        # Report cards
        categories_frame = ctk.CTkFrame(container, fg_color="transparent")
        categories_frame.pack(fill="x", pady=(0, 20))

        categories = [
            ("📊 Payroll Report",  "Full salary history, gross/net pay, deductions", "#28A745", "payroll"),
            ("📅 Leave Report",    "Leave history, types, statuses and balances",     "#C3110C", "leave"),
            ("📈 YTD Summary",     "Year-to-date earnings, deductions, net pay",       "#FFC107", "ytd"),
            ("📝 Tax Documents",   "Annual tax summary based on payroll data",         "#DC3545", "tax"),
        ]

        for i, (title_text, desc, color, report_key) in enumerate(categories):
            card = ctk.CTkFrame(categories_frame, fg_color="white", corner_radius=10)
            card.grid(row=i // 2, column=i % 2, padx=10, pady=10, sticky="ew")

            bar = ctk.CTkFrame(card, width=4, fg_color=color, corner_radius=0)
            bar.pack(side="left", fill="y")

            body = ctk.CTkFrame(card, fg_color="transparent")
            body.pack(fill="both", expand=True, padx=20, pady=20)

            ctk.CTkLabel(body, text=title_text, font=("Arial", 18, "bold"), text_color="#280905").pack(anchor="w")
            ctk.CTkLabel(body, text=desc, font=("Arial", 13), text_color="#666666").pack(anchor="w", pady=(4, 14))

            btn_row = ctk.CTkFrame(body, fg_color="transparent")
            btn_row.pack(fill="x")

            ctk.CTkButton(
                btn_row, text="📄 Download PDF", width=200, height=38,
                fg_color=color, hover_color=color,
                font=("Arial", 13, "bold"), text_color="white", corner_radius=6,
                command=lambda rk=report_key: self._generate_report(rk, "pdf")
            ).pack(side="left", padx=(0, 10))

            ctk.CTkButton(
                btn_row, text="📊 Download Excel", width=200, height=38,
                fg_color="#EEEEEE", hover_color="#DDDDDD",
                font=("Arial", 13, "bold"), text_color="#280905", corner_radius=6,
                command=lambda rk=report_key: self._generate_report(rk, "excel")
            ).pack(side="left")

        categories_frame.grid_columnconfigure(0, weight=1)
        categories_frame.grid_columnconfigure(1, weight=1)

    # ================================================================== #
    def _generate_report(self, report_key: str, fmt: str):
        generated_by = f"{self.user['FirstName']} {self.user['LastName']}"

        try:
            if report_key == "payroll":
                title   = "My Payroll History"
                headers = ["Pay Period", "Pay Date", "Hours Worked", "Gross Pay", "Deductions", "Net Pay"]
                raw     = get_employee_payroll_report(self.user_id)
                rows    = [
                    [r["PayPeriod"],
                     r["PayDate"].strftime("%m/%d/%Y") if r["PayDate"] else "",
                     str(r["HoursWorked"] or 0),
                     f"${r['GrossPay']:,.2f}" if r["GrossPay"] else "$0.00",
                     f"${r['Deductions']:,.2f}" if r["Deductions"] else "$0.00",
                     f"${r['NetPay']:,.2f}"    if r["NetPay"]    else "$0.00"]
                    for r in raw
                ]

            elif report_key == "leave":
                title   = "My Leave History"
                headers = ["Leave Type", "Start Date", "End Date", "Days", "Status", "Requested On"]
                raw     = get_employee_leave_report(self.user_id)
                rows    = [
                    [r["LeaveType"],
                     r["Start_date"].strftime("%m/%d/%Y") if r["Start_date"] else "",
                     r["End_date"].strftime("%m/%d/%Y")   if r["End_date"]   else "",
                     str(r["Days"] or 1),
                     r["Status"],
                     r["CreatedAt"].strftime("%m/%d/%Y")  if r["CreatedAt"]  else ""]
                    for r in raw
                ]

            elif report_key == "ytd":
                title   = "Year-To-Date Summary"
                headers = ["Category", "Amount"]
                ytd     = get_user_ytd_summary(self.user_id) or {}
                rows    = [
                    ["YTD Gross Pay",    f"${ytd.get('YTDGross', 0) or 0:,.2f}"],
                    ["YTD Deductions",   f"${ytd.get('YTDDeductions', 0) or 0:,.2f}"],
                    ["YTD Net Pay",      f"${ytd.get('YTDNet', 0) or 0:,.2f}"],
                ]

            else:  # tax
                title   = "Annual Tax Summary"
                headers = ["Category", "Amount"]
                ytd     = get_user_ytd_summary(self.user_id) or {}
                gross   = float(ytd.get("YTDGross", 0) or 0)
                rows    = [
                    ["Total Gross Income", f"${gross:,.2f}"],
                    ["Estimated Federal Tax (22%)", f"${gross * 0.22:,.2f}"],
                    ["Estimated State Tax (6%)",    f"${gross * 0.06:,.2f}"],
                    ["Social Security (6.2%)",      f"${gross * 0.062:,.2f}"],
                    ["Medicare (1.45%)",             f"${gross * 0.0145:,.2f}"],
                ]

            if fmt == "pdf":
                path = generate_pdf_report(title, generated_by, headers, rows)
            else:
                path = generate_excel_report(title, generated_by, headers, rows)

            if messagebox.askyesno(
                "Report Generated",
                f"Report saved to:\n{path}\n\nDo you want to open it now?"
            ):
                _open_file(path)

        except Exception as e:
            messagebox.showerror("Error", f"Could not generate report:\n{e}")

    # ================================================================== #
    def show_reports(self):
        self.controller.show_employee_reports_screen()

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.controller.logout()
