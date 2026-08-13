"""
Employees Management Screen (ADMIN ONLY)
Real add / edit / view / deactivate / filter / CSV-export functionality.
"""

import csv
import os
import re
import datetime
import customtkinter as ctk
from tkinter import messagebox, filedialog
from functions import (
    get_all_employees, get_all_departments,
    get_employees_filtered, add_employee, update_employee,
    deactivate_employee, activate_employee, get_user_details,
)
from screens.date_picker import DatePickerEntry


# ══════════════════════════════════════════════════════════════════════ #
#  Helpers
# ══════════════════════════════════════════════════════════════════════ #

def _lbl(parent, text, **kw):
    ctk.CTkLabel(parent, text=text, font=("Arial", 13, "bold"),
                 text_color="#280905", anchor="w", **kw).pack(anchor="w", pady=(8, 2))


def _entry(parent, **kw):
    e = ctk.CTkEntry(parent, height=36, border_width=2, border_color="#DDDDDD",
                     fg_color="white", text_color="#333333", font=("Arial", 13), **kw)
    e.pack(fill="x", pady=(0, 0))
    return e


def _combo(parent, values, **kw):
    c = ctk.CTkComboBox(parent, height=36, border_width=2, border_color="#DDDDDD",
                        fg_color="white", text_color="#333333",
                        button_color="#C3110C", button_hover_color="#E6501B",
                        dropdown_fg_color="white", font=("Arial", 13),
                        values=values, state="readonly", **kw)
    c.pack(fill="x", pady=(0, 0))
    return c


# ══════════════════════════════════════════════════════════════════════ #
#  Main Screen
# ══════════════════════════════════════════════════════════════════════ #

class EmployeesScreen(ctk.CTkFrame):

    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="#F5F5F5")
        self.controller = controller
        self.pack(fill="both", expand=True)
        self.user    = self.controller.current_user
        self.user_id = self.controller.current_user_id
        self._departments = get_all_departments() or []
        self.create_navbar()
        self.create_employees_content()

    # ── Navbar ────────────────────────────────────────────────────────── #
    def create_navbar(self):
        navbar = ctk.CTkFrame(self, height=70, fg_color="#280905", corner_radius=0)
        navbar.pack(fill="x", side="top")
        navbar.pack_propagate(False)

        logo = ctk.CTkFrame(navbar, width=50, height=50, fg_color="#C3110C", corner_radius=25)
        logo.place(x=20, y=10)
        ctk.CTkLabel(logo, text="P", font=("Arial", 24, "bold"), text_color="white").place(
            relx=0.5, rely=0.5, anchor="center")

        nav_buttons = [
            ("Dashboard",       lambda: self.controller.show_admin_dashboard()),
            ("Employees",       lambda: self.controller.show_employees_screen()),
            ("Payroll",         lambda: self.controller.show_admin_payroll_screen()),
            ("Leave Management",lambda: self.controller.show_leave_management_screen()),
            ("Reports",         lambda: self.controller.show_admin_reports_screen())
           # ("Settings",        lambda: self.controller.show_settings_screen()),
        ]
        x = 100
        for text, cmd in nav_buttons:
            ctk.CTkButton(navbar, text=text, width=140, height=35,
                          fg_color="transparent" if text != "Employees" else "#FFFFFF",
                          hover_color="#FFFFFF", font=("Arial", 15),
                          text_color="white" if text != "Employees" else "black", corner_radius=5, command=cmd).place(x=x, y=17)
            x += 160

        user_frame = ctk.CTkFrame(navbar, fg_color="transparent")
        user_frame.place(x=1640, y=15)
        avatar = ctk.CTkFrame(user_frame, width=40, height=40, fg_color="#C3110C", corner_radius=20)
        avatar.pack(side="left", padx=(0, 12))
        initials = f"{self.user['FirstName'][0]}{self.user['LastName'][0]}"
        ctk.CTkLabel(avatar, text=initials, font=("Arial", 14, "bold"), text_color="white").place(
            relx=0.5, rely=0.5, anchor="center")
        user_info = ctk.CTkFrame(user_frame, fg_color="transparent")
        user_info.pack(side="left", padx=(0, 20))
        ctk.CTkLabel(user_info, text=f"{self.user['FirstName']} {self.user['LastName']}",
                     font=("Arial", 14, "bold"), text_color="white").pack(anchor="w")
        ctk.CTkLabel(user_info, text=self.user['Role'],
                     font=("Arial", 12), text_color="#FFFFFF").pack(anchor="w")
        ctk.CTkButton(navbar, text="Logout", width=80, height=35,
                      fg_color="#E6501B", hover_color="#C3110C",
                      font=("Arial", 14, "bold"), text_color="white",
                      corner_radius=5, command=self.logout).place(x=1800, y=17)

    # ── Content ───────────────────────────────────────────────────────── #
    def create_employees_content(self):
        container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=30, pady=20)

        # Back button
        back_bar = ctk.CTkFrame(container, fg_color="transparent", height=40)
        back_bar.pack(fill="x", pady=(0, 6))
        back_bar.pack_propagate(False)
        ctk.CTkButton(back_bar, text="← Back to Dashboard", width=185, height=34,
                      fg_color="#EEEEEE", hover_color="#DDDDDD", text_color="#280905",
                      font=("Arial", 13, "bold"), corner_radius=6,
                      command=lambda: self.controller.show_admin_dashboard()).pack(side="left")

        # Header
        header = ctk.CTkFrame(container, fg_color="white", corner_radius=10, height=100)
        header.pack(fill="x", pady=(0, 20))
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="Employee Management",
                     font=("Arial", 26, "bold"), text_color="#280905").place(x=30, y=20)
        ctk.CTkLabel(header, text="Manage your organisation's workforce",
                     font=("Arial", 15), text_color="#666666").place(x=30, y=55)
        ctk.CTkButton(header, text="+ Add Employee", width=160, height=40,
                      fg_color="#C3110C", hover_color="#E6501B",
                      font=("Arial", 15, "bold"), text_color="white",
                      corner_radius=6, command=self.add_employee).place(x=1080, y=30)
        ctk.CTkButton(header, text="📥 Export CSV", width=140, height=40,
                      fg_color="transparent", hover_color="#F0F0F0",
                      border_width=2, border_color="#C3110C",
                      font=("Arial", 15, "bold"), text_color="#C3110C",
                      corner_radius=6, command=self.export_csv).place(x=1260, y=30)

        self._create_filters(container)
        self._table_container = container
        self._build_table(container, get_all_employees() or [])

    # ── Filters ───────────────────────────────────────────────────────── #
    def _create_filters(self, parent):
        f = ctk.CTkFrame(parent, fg_color="white", corner_radius=10, height=80)
        f.pack(fill="x", pady=(0, 20))
        f.pack_propagate(False)

        ctk.CTkLabel(f, text="Search:", font=("Arial", 14, "bold"), text_color="#280905").place(x=30, y=25)
        self.search_entry = ctk.CTkEntry(f, width=350, height=40, border_width=2,
                                         border_color="#DDDDDD", fg_color="white",
                                         text_color="#333333",
                                         placeholder_text="Name, email or position…",
                                         font=("Arial", 14))
        self.search_entry.place(x=110, y=20)

        ctk.CTkLabel(f, text="Department:", font=("Arial", 14, "bold"), text_color="#280905").place(x=490, y=25)
        dept_values = ["All Departments"] + [d['DepartmentName'] for d in self._departments]
        self.dept_filter = ctk.CTkComboBox(f, width=200, height=40, border_width=2,
                                            border_color="#DDDDDD", fg_color="white",
                                            text_color="#333333", button_color="#C3110C",
                                            button_hover_color="#E6501B",
                                            dropdown_fg_color="white",
                                            values=dept_values, font=("Arial", 14), state="readonly")
        self.dept_filter.set("All Departments")
        self.dept_filter.place(x=610, y=20)

        ctk.CTkLabel(f, text="Status:", font=("Arial", 14, "bold"), text_color="#280905").place(x=840, y=25)
        self.status_filter = ctk.CTkComboBox(f, width=150, height=40, border_width=2,
                                              border_color="#DDDDDD", fg_color="white",
                                              text_color="#333333", button_color="#C3110C",
                                              button_hover_color="#E6501B",
                                              dropdown_fg_color="white",
                                              values=["All Status", "Active", "Inactive"],
                                              font=("Arial", 14), state="readonly")
        self.status_filter.set("All Status")
        self.status_filter.place(x=910, y=20)

        ctk.CTkButton(f, text="🔍 Filter", width=120, height=40,
                      fg_color="#C3110C", hover_color="#E6501B",
                      font=("Arial", 14, "bold"), text_color="white",
                      corner_radius=6, command=self.apply_filters).place(x=1090, y=20)
        ctk.CTkButton(f, text="↻ Reset", width=120, height=40,
                      fg_color="transparent", hover_color="#F0F0F0",
                      border_width=2, border_color="#C3110C",
                      font=("Arial", 14, "bold"), text_color="#C3110C",
                      corner_radius=6, command=self.reset_filters).place(x=1230, y=20)

    # ── Table builder ─────────────────────────────────────────────────── #
    def _build_table(self, parent, employees):
        if hasattr(self, '_table_frame') and self._table_frame.winfo_exists():
            self._table_frame.destroy()

        self._table_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        self._table_frame.pack(fill="both", expand=True)

        # Title row
        hdr = ctk.CTkFrame(self._table_frame, fg_color="transparent", height=60)
        hdr.pack(fill="x", padx=25, pady=(20, 0))
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="All Employees",
                     font=("Arial", 20, "bold"), text_color="#280905").pack(side="left")
        ctk.CTkLabel(hdr, text=f"Total: {len(employees)} employees",
                     font=("Arial", 14), text_color="#666666").pack(side="right")

        ctk.CTkFrame(self._table_frame, height=2, fg_color="#F0F0F0").pack(fill="x", padx=25, pady=(10, 15))

        # Column headers
        col_row = ctk.CTkFrame(self._table_frame, fg_color="#FAFAFA", height=50)
        col_row.pack(fill="x", padx=25)
        col_row.pack_propagate(False)
        cols = [("ID", 55), ("Name", 190), ("Email", 215), ("Department", 145),
                ("Position", 145), ("Role", 115), ("Status", 95), ("Actions", 210)]
        x = 15
        for text, w in cols:
            ctk.CTkLabel(col_row, text=text, font=("Arial", 13, "bold"),
                         text_color="#666666", width=w, anchor="w").place(x=x, y=15)
            x += w

        if not employees:
            ctk.CTkLabel(self._table_frame, text="No employees found",
                         font=("Arial", 16), text_color="#999999").pack(pady=50)
            return

        for i, emp in enumerate(employees):
            self._create_row(self._table_frame, emp, i)

    def _create_row(self, parent, emp, idx):
        row = ctk.CTkFrame(parent, fg_color="white" if idx % 2 == 0 else "#FAFAFA", height=68)
        row.pack(fill="x", padx=25)
        row.pack_propagate(False)
        if idx > 0:
            ctk.CTkFrame(row, height=1, fg_color="#F0F0F0").pack(fill="x")

        name = f"{emp['FirstName']} {emp['LastName']}"
        x = 15
        for val, w in [
            (str(emp['UserID']), 55),
            (name,              190),
            (emp['Email'],      215),
            (emp.get('DepartmentName', 'N/A'), 145),
            (emp.get('Position', ''),          145),
            (emp.get('Role', ''),              115),
        ]:
            ctk.CTkLabel(row, text=val, font=("Arial", 13 if x > 55 else 13),
                         text_color="#280905" if x == 75 else "#333333",
                         width=w, anchor="w").place(x=x, y=24)
            x += w

        # Status badge
        is_active = emp.get('IsActive', True)
        badge = ctk.CTkFrame(row, fg_color="#D4EDDA" if is_active else "#F8D7DA",
                             corner_radius=12, height=26)
        badge.place(x=x, y=21)
        ctk.CTkLabel(badge, text="Active" if is_active else "Inactive",
                     font=("Arial", 11, "bold"),
                     text_color="#155724" if is_active else "#721C24", padx=14).pack()
        x += 95

        # Action buttons
        af = ctk.CTkFrame(row, fg_color="transparent")
        af.place(x=x, y=17)
        ctk.CTkButton(af, text="👁", width=46, height=32, fg_color="#28A745",
                      hover_color="#218838", font=("Arial", 13), text_color="white",
                      corner_radius=5,
                      command=lambda uid=emp['UserID']: self.view_employee(uid)).pack(side="left", padx=2)
        ctk.CTkButton(af, text="✏", width=46, height=32, fg_color="#FFC107",
                      hover_color="#E0A800", font=("Arial", 13), text_color="white",
                      corner_radius=5,
                      command=lambda uid=emp['UserID']: self.edit_employee(uid)).pack(side="left", padx=2)
        toggle_text = "🟢" if not is_active else "🗑"
        toggle_color = "#28A745" if not is_active else "#DC3545"
        toggle_hover = "#218838" if not is_active else "#C82333"
        ctk.CTkButton(af, text=toggle_text, width=46, height=32,
                      fg_color=toggle_color, hover_color=toggle_hover,
                      font=("Arial", 13), text_color="white", corner_radius=5,
                      command=lambda uid=emp['UserID'], n=name, a=is_active: self._toggle_status(uid, n, a)
                      ).pack(side="left", padx=2)

    # ── Filter / Reset ────────────────────────────────────────────────── #
    def apply_filters(self):
        employees = get_employees_filtered(
            search=self.search_entry.get().strip(),
            department=self.dept_filter.get(),
            status=self.status_filter.get()
        )
        self._build_table(self._table_container, employees)

    def reset_filters(self):
        self.search_entry.delete(0, 'end')
        self.dept_filter.set("All Departments")
        self.status_filter.set("All Status")
        self._build_table(self._table_container, get_all_employees() or [])

    # ── Toggle active / inactive ──────────────────────────────────────── #
    def _toggle_status(self, user_id, name, currently_active):
        if currently_active:
            if not messagebox.askyesno("Deactivate Employee",
                                       f"Deactivate {name}?\n\nThey will lose system access but data is preserved."):
                return
            ok, msg = deactivate_employee(user_id)
        else:
            if not messagebox.askyesno("Activate Employee", f"Re-activate {name}?"):
                return
            ok, msg = activate_employee(user_id)

        if ok:
            messagebox.showinfo("Success", msg)
            self.controller.show_employees_screen()
        else:
            messagebox.showerror("Error", msg)

    # ── View employee ─────────────────────────────────────────────────── #
    def view_employee(self, user_id):
        details = get_user_details(user_id)
        if not details:
            messagebox.showerror("Error", "Could not load employee details.")
            return

        dlg = ctk.CTkToplevel(self)
        dlg.title("Employee Details")
        dlg.geometry("520x580")
        dlg.resizable(False, False)
        dlg.grab_set()

        ctk.CTkLabel(dlg, text="Employee Details",
                     font=("Arial", 20, "bold"), text_color="#280905").pack(padx=30, pady=(20, 10), anchor="w")
        ctk.CTkFrame(dlg, height=2, fg_color="#EEEEEE").pack(fill="x", padx=30, pady=(0, 15))

        body = ctk.CTkScrollableFrame(dlg, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=30)

        hire = details.get('HireDate')
        hire_str = hire.strftime('%B %d, %Y') if hire else 'N/A'

        fields = [
            ("Employee ID",  str(details['UserID'])),
            ("Full Name",    f"{details['FirstName']} {details['LastName']}"),
            ("Email",        details['Email']),
            ("Phone",        details.get('Phone') or "Not provided"),
            ("Department",   details.get('DepartmentName') or "N/A"),
            ("Position",     details.get('Position') or "N/A"),
            ("Role",         details.get('Role') or "N/A"),
            ("Salary",       f"${float(details.get('Salary') or 0):,.2f}"),
            ("Hire Date",    hire_str),
            ("Location",     details.get('Location') or "N/A"),
            ("Status",       "Active" if details.get('IsActive') else "Inactive"),
        ]
        for label, val in fields:
            row = ctk.CTkFrame(body, fg_color="#FAFAFA", corner_radius=6, height=62)
            row.pack(fill="x", pady=(0, 8))
            row.pack_propagate(False)
            ctk.CTkLabel(row, text=label, font=("Arial", 12, "bold"),
                         text_color="#666666").place(x=16, y=10)
            ctk.CTkLabel(row, text=val, font=("Arial", 14),
                         text_color="#280905").place(x=16, y=33)

        ctk.CTkButton(dlg, text="Close", width=120, height=36,
                      fg_color="#C3110C", hover_color="#E6501B",
                      font=("Arial", 13, "bold"), text_color="white",
                      corner_radius=6, command=dlg.destroy).pack(pady=16)

    # ── Edit employee ─────────────────────────────────────────────────── #
    def edit_employee(self, user_id):
        details = get_user_details(user_id)
        if not details:
            messagebox.showerror("Error", "Could not load employee details.")
            return

        dlg = ctk.CTkToplevel(self)
        dlg.title(f"Edit Employee — {details['FirstName']} {details['LastName']}")
        dlg.geometry("560x660")
        dlg.resizable(False, False)
        dlg.grab_set()

        ctk.CTkLabel(dlg, text="Edit Employee",
                     font=("Arial", 20, "bold"), text_color="#280905").pack(padx=30, pady=(20, 6), anchor="w")
        ctk.CTkFrame(dlg, height=2, fg_color="#EEEEEE").pack(fill="x", padx=30, pady=(0, 10))

        body = ctk.CTkScrollableFrame(dlg, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=30)

        # Helper lambdas scoped to `body`
        def field(label, placeholder="", initial=""):
            ctk.CTkLabel(body, text=label, font=("Arial", 13, "bold"),
                         text_color="#280905", anchor="w").pack(anchor="w", pady=(8, 2))
            e = ctk.CTkEntry(body, height=36, border_width=2, border_color="#DDDDDD",
                             fg_color="white", text_color="#333333",
                             placeholder_text=placeholder, font=("Arial", 13))
            e.pack(fill="x")
            if initial:
                e.insert(0, initial)
            return e

        f_first  = field("First Name *", initial=details['FirstName'])
        f_last   = field("Last Name *",  initial=details['LastName'])
        f_email  = field("Email *",      initial=details['Email'])
        f_phone  = field("Phone",        initial=details.get('Phone') or "")
        f_pos    = field("Position *",   initial=details.get('Position') or "")

        ctk.CTkLabel(body, text="Department *", font=("Arial", 13, "bold"),
                     text_color="#280905", anchor="w").pack(anchor="w", pady=(8, 2))
        dept_names = [d['DepartmentName'] for d in self._departments]
        dept_combo = ctk.CTkComboBox(body, height=36, border_width=2, border_color="#DDDDDD",
                                      fg_color="white", text_color="#333333",
                                      button_color="#C3110C", button_hover_color="#E6501B",
                                      dropdown_fg_color="white",
                                      values=dept_names if dept_names else ["N/A"],
                                      font=("Arial", 13), state="readonly")
        dept_combo.pack(fill="x")
        current_dept = details.get('DepartmentName', '')
        if current_dept in dept_names:
            dept_combo.set(current_dept)
        elif dept_names:
            dept_combo.set(dept_names[0])

        ctk.CTkLabel(body, text="Role *", font=("Arial", 13, "bold"),
                     text_color="#280905", anchor="w").pack(anchor="w", pady=(8, 2))
        role_combo = ctk.CTkComboBox(body, height=36, border_width=2, border_color="#DDDDDD",
                                      fg_color="white", text_color="#333333",
                                      button_color="#C3110C", button_hover_color="#E6501B",
                                      dropdown_fg_color="white",
                                      values=["Employee", "HR Manager", "Payroll Admin", "Admin"],
                                      font=("Arial", 13), state="readonly")
        role_combo.pack(fill="x")
        role_combo.set(details.get('Role') or "Employee")

        f_salary = field("Salary ($) *", initial=str(details.get('Salary') or "50000"))

        def save():
            first  = f_first.get().strip()
            last   = f_last.get().strip()
            email  = f_email.get().strip()
            phone  = f_phone.get().strip()
            pos    = f_pos.get().strip()
            dept   = dept_combo.get()
            role   = role_combo.get()
            salary = f_salary.get().strip()

            if not all([first, last, email, pos, dept, role, salary]):
                messagebox.showerror("Validation", "All required fields must be filled.", parent=dlg)
                return
            if not re.match(r'^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$', email):
                messagebox.showerror("Validation", "Invalid email address.", parent=dlg)
                return
            try:
                salary_val = float(salary)
                if salary_val < 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Validation", "Salary must be a positive number.", parent=dlg)
                return

            dept_id = next((d['DepartmentID'] for d in self._departments
                            if d['DepartmentName'] == dept), None)

            ok, msg = update_employee(user_id, first, last, email,
                                      phone or None, dept_id, pos, role, salary_val)
            if ok:
                messagebox.showinfo("Success", msg, parent=dlg)
                dlg.destroy()
                self.controller.show_employees_screen()
            else:
                messagebox.showerror("Error", msg, parent=dlg)

        ctk.CTkButton(dlg, text="Save Changes", height=40,
                      fg_color="#C3110C", hover_color="#E6501B",
                      font=("Arial", 15, "bold"), text_color="white",
                      corner_radius=6, command=save).pack(fill="x", padx=30, pady=14)

    # ── Add employee ──────────────────────────────────────────────────── #
    def add_employee(self):
        dlg = ctk.CTkToplevel(self)
        dlg.title("Add New Employee")
        dlg.geometry("560x760")
        dlg.resizable(False, False)
        dlg.grab_set()

        ctk.CTkLabel(dlg, text="Add New Employee",
                     font=("Arial", 20, "bold"), text_color="#280905").pack(padx=30, pady=(20, 6), anchor="w")
        ctk.CTkFrame(dlg, height=2, fg_color="#EEEEEE").pack(fill="x", padx=30, pady=(0, 10))

        body = ctk.CTkScrollableFrame(dlg, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=30)

        def field(label, placeholder=""):
            ctk.CTkLabel(body, text=label, font=("Arial", 13, "bold"),
                         text_color="#280905", anchor="w").pack(anchor="w", pady=(8, 2))
            e = ctk.CTkEntry(body, height=36, border_width=2, border_color="#DDDDDD",
                             fg_color="white", text_color="#333333",
                             placeholder_text=placeholder, font=("Arial", 13))
            e.pack(fill="x")
            return e

        # Side-by-side name row
        name_row = ctk.CTkFrame(body, fg_color="transparent")
        name_row.pack(fill="x", pady=(8, 0))
        fn = ctk.CTkFrame(name_row, fg_color="transparent")
        fn.pack(side="left", fill="x", expand=True, padx=(0, 6))
        ctk.CTkLabel(fn, text="First Name *", font=("Arial", 13, "bold"),
                     text_color="#280905", anchor="w").pack(anchor="w", pady=(0, 2))
        f_first = ctk.CTkEntry(fn, height=36, border_width=2, border_color="#DDDDDD",
                               fg_color="white", text_color="#333333",
                               placeholder_text="John", font=("Arial", 13))
        f_first.pack(fill="x")
        ln = ctk.CTkFrame(name_row, fg_color="transparent")
        ln.pack(side="left", fill="x", expand=True, padx=(6, 0))
        ctk.CTkLabel(ln, text="Last Name *", font=("Arial", 13, "bold"),
                     text_color="#280905", anchor="w").pack(anchor="w", pady=(0, 2))
        f_last = ctk.CTkEntry(ln, height=36, border_width=2, border_color="#DDDDDD",
                              fg_color="white", text_color="#333333",
                              placeholder_text="Doe", font=("Arial", 13))
        f_last.pack(fill="x")

        f_email  = field("Email *",           "john.doe@company.com")
        f_phone  = field("Phone",             "555-0123")
        f_pos    = field("Position *",        "e.g. Software Engineer")

        ctk.CTkLabel(body, text="Department *", font=("Arial", 13, "bold"),
                     text_color="#280905", anchor="w").pack(anchor="w", pady=(8, 2))
        dept_names = [d['DepartmentName'] for d in self._departments] or ["N/A"]
        dept_combo = ctk.CTkComboBox(body, height=36, border_width=2, border_color="#DDDDDD",
                                      fg_color="white", text_color="#333333",
                                      button_color="#C3110C", button_hover_color="#E6501B",
                                      dropdown_fg_color="white",
                                      values=dept_names, font=("Arial", 13), state="readonly")
        dept_combo.set(dept_names[0])
        dept_combo.pack(fill="x")

        ctk.CTkLabel(body, text="Role *", font=("Arial", 13, "bold"),
                     text_color="#280905", anchor="w").pack(anchor="w", pady=(8, 2))
        role_combo = ctk.CTkComboBox(body, height=36, border_width=2, border_color="#DDDDDD",
                                      fg_color="white", text_color="#333333",
                                      button_color="#C3110C", button_hover_color="#E6501B",
                                      dropdown_fg_color="white",
                                      values=["Employee", "HR Manager", "Payroll Admin", "Admin"],
                                      font=("Arial", 13), state="readonly")
        role_combo.set("Employee")
        role_combo.pack(fill="x")

        f_salary = field("Salary ($) *", "50000")

        ctk.CTkLabel(body, text="Hire Date *", font=("Arial", 13, "bold"),
                     text_color="#280905", anchor="w").pack(anchor="w", pady=(8, 2))
        hire_picker = DatePickerEntry(body, label_text="", entry_width=460)
        hire_picker.pack(fill="x")

        f_pass = field("Temporary Password *", "Min 8 chars")

        def save():
            first  = f_first.get().strip()
            last   = f_last.get().strip()
            email  = f_email.get().strip()
            phone  = f_phone.get().strip()
            pos    = f_pos.get().strip()
            dept   = dept_combo.get()
            role   = role_combo.get()
            salary = f_salary.get().strip()
            hdate  = hire_picker.get_date()
            pwd    = f_pass.get()

            if not all([first, last, email, pos, dept, role, salary, hdate, pwd]):
                messagebox.showerror("Validation", "All required fields must be filled.", parent=dlg)
                return
            if not re.match(r'^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$', email):
                messagebox.showerror("Validation", "Invalid email address.", parent=dlg)
                return
            if len(pwd) < 8:
                messagebox.showerror("Validation", "Password must be at least 8 characters.", parent=dlg)
                return
            try:
                salary_val = float(salary)
            except ValueError:
                messagebox.showerror("Validation", "Salary must be a number.", parent=dlg)
                return

            dept_id = next((d['DepartmentID'] for d in self._departments
                            if d['DepartmentName'] == dept), None)
            ok, msg = add_employee(first, last, email, pwd, phone or None,
                                   dept_id, pos, role, salary_val, hdate)
            if ok:
                messagebox.showinfo("Success", msg, parent=dlg)
                dlg.destroy()
                self.controller.show_employees_screen()
            else:
                messagebox.showerror("Error", msg, parent=dlg)

        ctk.CTkButton(dlg, text="Add Employee", height=40,
                      fg_color="#C3110C", hover_color="#E6501B",
                      font=("Arial", 15, "bold"), text_color="white",
                      corner_radius=6, command=save).pack(fill="x", padx=30, pady=14)

    # ── CSV Export ────────────────────────────────────────────────────── #
    def export_csv(self):
        employees = get_employees_filtered(
            search=self.search_entry.get().strip() if hasattr(self, 'search_entry') else '',
            department=self.dept_filter.get() if hasattr(self, 'dept_filter') else '',
            status=self.status_filter.get() if hasattr(self, 'status_filter') else ''
        )
        if not employees:
            messagebox.showinfo("Export", "No employees to export.")
            return

        os.makedirs("reports", exist_ok=True)
        default = os.path.join("reports",
                               f"employees_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV files", "*.csv")],
            initialfile=default, title="Save CSV"
        )
        if not path:
            return

        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "First Name", "Last Name", "Email", "Phone",
                             "Department", "Position", "Role", "Salary", "Hire Date", "Status"])
            for emp in employees:
                writer.writerow([
                    emp['UserID'], emp['FirstName'], emp['LastName'], emp['Email'],
                    emp.get('Phone') or '', emp.get('DepartmentName') or 'N/A',
                    emp.get('Position') or '', emp.get('Role') or '',
                    emp.get('Salary') or 0,
                    emp['HireDate'].strftime('%Y-%m-%d') if emp.get('HireDate') else '',
                    "Active" if emp.get('IsActive') else "Inactive"
                ])
        messagebox.showinfo("Export Complete", f"Exported {len(employees)} employees to:\n{path}")

    # ── Navigation ────────────────────────────────────────────────────── #
    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.controller.logout()
