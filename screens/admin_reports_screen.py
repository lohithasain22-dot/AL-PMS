"""
Admin Reports Screen (Admin only)
Generates real PDF and Excel reports for all org data.
"""

import os
import subprocess
import platform
import customtkinter as ctk
from tkinter import messagebox
import datetime

from functions import (
    get_recent_reports, create_report,
    get_all_employees_report, get_all_payroll_report, get_all_leave_report,
    get_department_overview,
)
from report_generator import generate_pdf_report, generate_excel_report


def _open_file(path: str):
    try:
        if platform.system() == "Windows":
            os.startfile(path)
        elif platform.system() == "Darwin":
            subprocess.call(["open", path])
        else:
            subprocess.call(["xdg-open", path])
    except Exception:
        pass


class AdminReportsScreen(ctk.CTkFrame):
    """Admin reports generation and management screen."""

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
            ("Dashboard",       lambda: self.controller.show_admin_dashboard()),
            ("Employees",       lambda: self.controller.show_employees_screen()),
            ("Payroll",         lambda: self.controller.show_admin_payroll_screen()),
            ("Leave Management",lambda: self.controller.show_leave_management_screen()),
            ("Reports",         self.show_reports)
            #("Settings",        lambda: self.controller.show_settings_screen()),
        ]
        x_pos = 100
        for text, command in nav_buttons:
            ctk.CTkButton(
                navbar, text=text, width=140, height=35,
                fg_color="transparent" if text != "Reports" else "#FFFFFF",
                hover_color="#FFFFFF", font=("Arial", 15),
                text_color="white" if text != "Reports" else "black", corner_radius=5, command=command
            ).place(x=x_pos, y=17)
            x_pos += 160

        user_frame = ctk.CTkFrame(navbar, fg_color="transparent")
        user_frame.place(x=1640, y=15)

        avatar = ctk.CTkFrame(user_frame, width=40, height=40, fg_color="#C3110C", corner_radius=20)
        avatar.pack(side="left", padx=(0, 12))

        name = f"{self.user['FirstName']} {self.user['LastName']}" if self.user else "Admin"
        initials = "".join(w[0] for w in name.split()[:2])
        ctk.CTkLabel(avatar, text=initials, font=("Arial", 14, "bold"), text_color="white").place(relx=0.5, rely=0.5, anchor="center")

        user_info = ctk.CTkFrame(user_frame, fg_color="transparent")
        user_info.pack(side="left", padx=(0, 20))
        ctk.CTkLabel(user_info, text=name, font=("Arial", 14, "bold"), text_color="white").pack(anchor="w")
        ctk.CTkLabel(user_info, text="System Administrator", font=("Arial", 12), text_color="#FFFFFF").pack(anchor="w")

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
            command=lambda: self.controller.show_admin_dashboard()
        ).pack(side="left")

        # Header
        header = ctk.CTkFrame(container, fg_color="white", corner_radius=10, height=100)
        header.pack(fill="x", pady=(0, 20))
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="Reports & Analytics", font=("Arial", 26, "bold"), text_color="#280905").place(x=30, y=20)
        ctk.CTkLabel(header, text="Generate comprehensive organizational reports as PDF or Excel", font=("Arial", 15), text_color="#666666").place(x=30, y=58)

        self.create_report_templates(container)
        self.create_custom_report_builder(container)
        self.create_recent_reports(container)

    # ================================================================== #
    def create_report_templates(self, parent):
        templates_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        templates_frame.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(templates_frame, text="Report Templates", font=("Arial", 20, "bold"), text_color="#280905").pack(anchor="w", padx=25, pady=(25, 15))
        ctk.CTkFrame(templates_frame, height=2, fg_color="#F0F0F0").pack(fill="x", padx=25, pady=(0, 20))

        reports = [
            ("📊 Payroll Summary",  "Full payroll breakdown for all employees", "#28A745", "payroll"),
            ("👥 Employee Report",  "Workforce list with departments & roles",   "#C3110C", "employee"),
            ("📅 Leave Analytics",  "All leave requests and statuses",           "#FFC107", "leave"),
            ("🏢 Department Stats", "Employee count & budget per department",    "#17A2B8", "department"),
        ]

        grid = ctk.CTkFrame(templates_frame, fg_color="transparent")
        grid.pack(fill="x", padx=25, pady=(0, 25))

        for i, (title_text, desc, color, report_type) in enumerate(reports):
            card = ctk.CTkFrame(grid, fg_color="#FAFAFA", corner_radius=8)
            card.grid(row=i // 2, column=i % 2, padx=8, pady=8, sticky="nsew")

            bar = ctk.CTkFrame(card, width=4, fg_color=color, corner_radius=0)
            bar.pack(side="left", fill="y")

            body = ctk.CTkFrame(card, fg_color="transparent")
            body.pack(fill="both", expand=True, padx=15, pady=15)

            ctk.CTkLabel(body, text=title_text, font=("Arial", 16, "bold"), text_color="#280905").pack(anchor="w")
            ctk.CTkLabel(body, text=desc, font=("Arial", 13), text_color="#666666").pack(anchor="w", pady=(4, 12))

            btn_row = ctk.CTkFrame(body, fg_color="transparent")
            btn_row.pack(fill="x")

            ctk.CTkButton(
                btn_row, text="📄 PDF", width=150, height=36,
                fg_color=color, hover_color=color,
                font=("Arial", 13, "bold"), text_color="white", corner_radius=5,
                command=lambda rt=report_type: self._generate_report(rt, "pdf")
            ).pack(side="left", padx=(0, 8))

            ctk.CTkButton(
                btn_row, text="📊 Excel", width=150, height=36,
                fg_color="#EEEEEE", hover_color="#DDDDDD",
                font=("Arial", 13, "bold"), text_color="#280905", corner_radius=5,
                command=lambda rt=report_type: self._generate_report(rt, "excel")
            ).pack(side="left")

        grid.grid_columnconfigure(0, weight=1)
        grid.grid_columnconfigure(1, weight=1)

    # ================================================================== #
    def create_custom_report_builder(self, parent):
        builder = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        builder.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(builder, text="Custom Report Builder", font=("Arial", 20, "bold"), text_color="#280905").pack(anchor="w", padx=25, pady=(25, 5))
        ctk.CTkLabel(builder, text="Build a report with specific type and format", font=("Arial", 14), text_color="#666666").pack(anchor="w", padx=25, pady=(0, 20))

        row = ctk.CTkFrame(builder, fg_color="transparent")
        row.pack(fill="x", padx=25, pady=(0, 25))

        # Type
        type_col = ctk.CTkFrame(row, fg_color="transparent")
        type_col.pack(side="left", padx=(0, 20))
        ctk.CTkLabel(type_col, text="Report Type", font=("Arial", 13, "bold"), text_color="#280905").pack(anchor="w", pady=(0, 6))
        self.custom_type = ctk.CTkComboBox(
            type_col, width=220, height=40,
            values=["Payroll Summary", "Employee Report", "Leave Analytics", "Department Stats"],
            font=("Arial", 13), state="readonly",
            fg_color="white", button_color="#C3110C"
        )
        self.custom_type.set("Payroll Summary")
        self.custom_type.pack()

        # Format
        fmt_col = ctk.CTkFrame(row, fg_color="transparent")
        fmt_col.pack(side="left", padx=(0, 20))
        ctk.CTkLabel(fmt_col, text="Format", font=("Arial", 13, "bold"), text_color="#280905").pack(anchor="w", pady=(0, 6))
        self.custom_format = ctk.CTkComboBox(
            fmt_col, width=160, height=40,
            values=["PDF", "Excel"],
            font=("Arial", 13), state="readonly",
            fg_color="white", button_color="#C3110C"
        )
        self.custom_format.set("PDF")
        self.custom_format.pack()

        # Build button
        btn_col = ctk.CTkFrame(row, fg_color="transparent")
        btn_col.pack(side="left", padx=(20, 0))
        ctk.CTkLabel(btn_col, text=" ", font=("Arial", 13)).pack(pady=(0, 6))
        ctk.CTkButton(
            btn_col, text="🔨  Build Report", width=200, height=40,
            fg_color="#C3110C", hover_color="#E6501B",
            font=("Arial", 14, "bold"), text_color="white",
            corner_radius=6, command=self.build_custom_report
        ).pack()

    # ================================================================== #
    def create_recent_reports(self, parent):
        recent = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        recent.pack(fill="both", expand=True)

        hdr = ctk.CTkFrame(recent, fg_color="transparent", height=60)
        hdr.pack(fill="x", padx=25, pady=(20, 0))
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="Recent Reports", font=("Arial", 20, "bold"), text_color="#280905").pack(side="left")
        ctk.CTkFrame(recent, height=2, fg_color="#F0F0F0").pack(fill="x", padx=25, pady=(10, 15))

        reports = get_recent_reports(limit=5)
        if reports:
            for i, report in enumerate(reports):
                self._create_report_item(recent, report, i)
        else:
            ctk.CTkLabel(recent, text="No reports generated yet", font=("Arial", 14), text_color="#999999").pack(pady=30)

    def _create_report_item(self, parent, report, index):
        item = ctk.CTkFrame(parent, fg_color="#FAFAFA" if index % 2 == 0 else "white", corner_radius=5, height=75)
        item.pack(fill="x", padx=25, pady=(0, 10))
        item.pack_propagate(False)

        icon = ctk.CTkFrame(item, width=46, height=46, fg_color="#C3110C", corner_radius=8)
        icon.place(x=15, y=14)
        ctk.CTkLabel(icon, text="📊", font=("Arial", 20)).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(item, text=report['ReportType'], font=("Arial", 14, "bold"), text_color="#280905").place(x=80, y=14)
        ctk.CTkLabel(item, text=report['Description'] or "", font=("Arial", 12), text_color="#666666").place(x=80, y=38)
        ctk.CTkLabel(item, text=f"Generated: {report['ReportDate'].strftime('%b %d, %Y')}", font=("Arial", 12), text_color="#999999").place(x=680, y=28)
        ctk.CTkLabel(item, text=f"By: {report['GeneratedBy']}", font=("Arial", 12), text_color="#999999").place(x=900, y=28)

    # ================================================================== #
    _TYPE_MAP = {
        "payroll":    "Payroll Summary",
        "employee":   "Employee Report",
        "leave":      "Leave Analytics",
        "department": "Department Stats",
        "Payroll Summary":  "payroll",
        "Employee Report":  "employee",
        "Leave Analytics":  "leave",
        "Department Stats": "department",
    }

    def _generate_report(self, report_key: str, fmt: str):
        generated_by = f"{self.user['FirstName']} {self.user['LastName']}" if self.user else "Admin"

        try:
            if report_key == "payroll":
                title   = "Payroll Summary Report"
                headers = ["Employee", "Department", "Pay Period", "Pay Date",
                           "Hours", "Gross Pay", "Deductions", "Net Pay"]
                raw     = get_all_payroll_report()
                rows    = [
                    [r["Employee"], r["Department"], r["PayPeriod"],
                     r["PayDate"].strftime("%m/%d/%Y") if r["PayDate"] else "",
                     str(r["HoursWorked"] or 0),
                     f"${r['GrossPay']:,.2f}", f"${r['Deductions']:,.2f}", f"${r['NetPay']:,.2f}"]
                    for r in raw
                ]

            elif report_key == "employee":
                title   = "Employee Report"
                headers = ["ID", "First Name", "Last Name", "Email", "Phone",
                           "Department", "Position", "Role", "Salary", "Hire Date", "Status"]
                raw     = get_all_employees_report()
                rows    = [
                    [str(r["UserID"]), r["FirstName"], r["LastName"], r["Email"],
                     r["Phone"] or "", r["Department"], r["Position"], r["Role"],
                     f"${r['Salary']:,.2f}" if r["Salary"] else "$0.00",
                     r["HireDate"].strftime("%m/%d/%Y") if r["HireDate"] else "",
                     r["Status"]]
                    for r in raw
                ]

            elif report_key == "leave":
                title   = "Leave Analytics Report"
                headers = ["Employee", "Department", "Leave Type", "Start Date",
                           "End Date", "Days", "Status", "Requested On"]
                raw     = get_all_leave_report()
                rows    = [
                    [r["Employee"], r["Department"], r["LeaveType"],
                     r["Start_date"].strftime("%m/%d/%Y") if r["Start_date"] else "",
                     r["End_date"].strftime("%m/%d/%Y")   if r["End_date"]   else "",
                     str(r["Days"] or 1), r["Status"],
                     r["CreatedAt"].strftime("%m/%d/%Y")  if r["CreatedAt"]  else ""]
                    for r in raw
                ]

            else:  # department
                title   = "Department Overview Report"
                headers = ["Department Name", "Employees", "Total Budget"]
                raw     = get_department_overview()
                rows    = [[r["DepartmentName"], str(r["Employees"]), r["Budget"]] for r in raw]

            if fmt == "pdf":
                path = generate_pdf_report(title, generated_by, headers, rows)
            else:
                path = generate_excel_report(title, generated_by, headers, rows)

            # Log to DB
            create_report(title, self.user_id, f"Generated via Reports screen ({fmt.upper()})")

            if messagebox.askyesno("Report Generated", f"Report saved to:\n{path}\n\nOpen it now?"):
                _open_file(path)

        except Exception as e:
            messagebox.showerror("Error", f"Could not generate report:\n{e}")

    def build_custom_report(self):
        type_label = self.custom_type.get()
        fmt        = self.custom_format.get().lower()
        key        = self._TYPE_MAP.get(type_label, "payroll")
        self._generate_report(key, fmt)

    # ================================================================== #
    def generate_report(self, report_type):
        self._generate_report(report_type, "pdf")

    def show_reports(self):
        self.controller.show_admin_reports_screen()

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.controller.logout()
