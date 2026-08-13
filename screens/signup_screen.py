"""
Sign Up Screen
Registration form with all schema fields, show/hide password, and full validation.
"""

import customtkinter as ctk
from tkinter import messagebox
import re
from functions import register_user, get_all_departments
from screens.date_picker import DatePickerEntry


class SignupScreen(ctk.CTkFrame):
    """Sign up screen for new user registration"""

    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="#5C2018")
        self.controller = controller
        self.pack(fill="both", expand=True)
        self._show_password = False
        self._show_confirm  = False
        self.departments = get_all_departments() or []
        self._create_layout()

    # ------------------------------------------------------------------ #
    @staticmethod
    def _valid_email(email: str) -> bool:
        return bool(re.match(r'^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$', email))

    @staticmethod
    def _valid_phone(phone: str) -> bool:
        return bool(re.match(r'^[\d\s\-\+\(\)]{7,15}$', phone))

    @staticmethod
    def _password_strength(password: str):
        if len(password) < 8:
            return False, "Password must be at least 8 characters long."
        if not re.search(r'[A-Z]', password):
            return False, "Password must contain at least one uppercase letter."
        if not re.search(r'[a-z]', password):
            return False, "Password must contain at least one lowercase letter."
        if not re.search(r'\d', password):
            return False, "Password must contain at least one digit."
        if not re.search(r'[!@#$%^&*()_+\-=\[\]{};\'\\:"|,.<>\/?]', password):
            return False, "Password must contain at least one special character (!@#$%^&* …)."
        return True, "OK"

    # ------------------------------------------------------------------ #
    def _create_layout(self):
        # Scrollable outer so the card never gets clipped on small windows
        scroll = ctk.CTkScrollableFrame(
            self, fg_color="#5C2018",
            scrollbar_button_color="#C3110C",
            scrollbar_button_hover_color="#E6501B"
        )
        scroll.pack(fill="both", expand=True)

        # Center the card horizontally
        wrapper = ctk.CTkFrame(scroll, fg_color="transparent")
        wrapper.pack(fill="x", pady=30)

        card = ctk.CTkFrame(wrapper, width=540, fg_color="white", corner_radius=12)
        card.pack(anchor="center")

        self._build_card(card)

    # ------------------------------------------------------------------ #
    def _build_card(self, card):
        PADX = 40
        W    = 460   # usable width inside card

        # ── Logo + title ─────────────────────────────────────────────── #
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=PADX, pady=(28, 0))

        logo = ctk.CTkFrame(header, width=64, height=64, fg_color="#C3110C", corner_radius=32)
        logo.pack(anchor="center")
        ctk.CTkLabel(logo, text="P", font=("Arial", 28, "bold"), text_color="white").place(
            relx=0.5, rely=0.5, anchor="center"
        )
        ctk.CTkLabel(card, text="Create Account", font=("Arial", 24, "bold"),
                     text_color="#280905").pack(anchor="center", pady=(10, 0))
        ctk.CTkLabel(card, text="Join Payroll Management System", font=("Arial", 13),
                     text_color="#666666").pack(anchor="center", pady=(2, 16))

        ctk.CTkFrame(card, height=1, fg_color="#EEEEEE").pack(fill="x", padx=PADX, pady=(0, 16))

        # ── Helper to create a labelled entry ────────────────────────── #
        def lbl(text):
            ctk.CTkLabel(card, text=text, font=("Arial", 13, "bold"),
                         text_color="#280905", anchor="w").pack(
                fill="x", padx=PADX, pady=(0, 4))

        def entry(**kw):
            e = ctk.CTkEntry(card, height=38, border_width=2, border_color="#DDDDDD",
                             fg_color="white", text_color="#333333", font=("Arial", 13), **kw)
            e.pack(fill="x", padx=PADX, pady=(0, 14))
            return e

        def combo(values, **kw):
            c = ctk.CTkComboBox(card, height=38, border_width=2, border_color="#DDDDDD",
                                fg_color="white", text_color="#333333",
                                button_color="#C3110C", button_hover_color="#E6501B",
                                dropdown_fg_color="white", font=("Arial", 13),
                                values=values, state="readonly", **kw)
            c.pack(fill="x", padx=PADX, pady=(0, 14))
            return c

        # ── First Name / Last Name (side-by-side) ─────────────────────── #
        name_row = ctk.CTkFrame(card, fg_color="transparent")
        name_row.pack(fill="x", padx=PADX, pady=(0, 14))

        fn_col = ctk.CTkFrame(name_row, fg_color="transparent")
        fn_col.pack(side="left", fill="x", expand=True, padx=(0, 8))
        ctk.CTkLabel(fn_col, text="First Name *", font=("Arial", 13, "bold"),
                     text_color="#280905", anchor="w").pack(anchor="w", pady=(0, 4))
        self.fname_entry = ctk.CTkEntry(fn_col, height=38, border_width=2,
                                        border_color="#DDDDDD", fg_color="white",
                                        text_color="#333333", placeholder_text="John",
                                        font=("Arial", 13))
        self.fname_entry.pack(fill="x")

        ln_col = ctk.CTkFrame(name_row, fg_color="transparent")
        ln_col.pack(side="left", fill="x", expand=True, padx=(8, 0))
        ctk.CTkLabel(ln_col, text="Last Name *", font=("Arial", 13, "bold"),
                     text_color="#280905", anchor="w").pack(anchor="w", pady=(0, 4))
        self.lname_entry = ctk.CTkEntry(ln_col, height=38, border_width=2,
                                         border_color="#DDDDDD", fg_color="white",
                                         text_color="#333333", placeholder_text="Doe",
                                         font=("Arial", 13))
        self.lname_entry.pack(fill="x")

        # ── Email ─────────────────────────────────────────────────────── #
        lbl("Email Address *")
        self.email_entry = entry(placeholder_text="john.doe@company.com")

        # ── Phone ─────────────────────────────────────────────────────── #
        lbl("Phone Number *")
        self.phone_entry = entry(placeholder_text="555-0123")

        # ── Department ────────────────────────────────────────────────── #
        lbl("Department *")
        dept_names = ["Select Department"] + [d['DepartmentName'] for d in self.departments]
        self.dept_dropdown = combo(dept_names)
        self.dept_dropdown.set("Select Department")

        # ── Position ──────────────────────────────────────────────────── #
        lbl("Position / Job Title *")
        self.position_entry = entry(placeholder_text="e.g. Software Engineer")

        # ── Role ──────────────────────────────────────────────────────── #
        lbl("Role *")
        self.role_dropdown = combo(["Employee", "HR Manager", "Payroll Admin"])
        self.role_dropdown.set("Employee")

        # ── Hire Date ─────────────────────────────────────────────────── #
        lbl("Hire Date *")
        self.hire_date_picker = DatePickerEntry(card, label_text="", entry_width=W)
        self.hire_date_picker.pack(fill="x", padx=PADX, pady=(0, 14))

        # ── Password ──────────────────────────────────────────────────── #
        lbl("Password *")
        pass_row = ctk.CTkFrame(card, fg_color="transparent")
        pass_row.pack(fill="x", padx=PADX, pady=(0, 14))
        self.password_entry = ctk.CTkEntry(
            pass_row, height=38, border_width=2, border_color="#DDDDDD",
            fg_color="white", text_color="#333333", show="•",
            placeholder_text="Min 8 chars, upper, lower, digit, symbol",
            font=("Arial", 13)
        )
        self.password_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.toggle_pass = ctk.CTkButton(
            pass_row, text="👁", width=38, height=38,
            fg_color="#EEEEEE", hover_color="#DDDDDD", text_color="#555555",
            font=("Arial", 14), corner_radius=6, command=self._toggle_password
        )
        self.toggle_pass.pack(side="right")

        # ── Confirm Password ──────────────────────────────────────────── #
        lbl("Confirm Password *")
        conf_row = ctk.CTkFrame(card, fg_color="transparent")
        conf_row.pack(fill="x", padx=PADX, pady=(0, 14))
        self.confirm_entry = ctk.CTkEntry(
            conf_row, height=38, border_width=2, border_color="#DDDDDD",
            fg_color="white", text_color="#333333", show="•",
            placeholder_text="Re-enter password", font=("Arial", 13)
        )
        self.confirm_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.toggle_conf = ctk.CTkButton(
            conf_row, text="👁", width=38, height=38,
            fg_color="#EEEEEE", hover_color="#DDDDDD", text_color="#555555",
            font=("Arial", 14), corner_radius=6, command=self._toggle_confirm
        )
        self.toggle_conf.pack(side="right")

        # ── Create Account button ─────────────────────────────────────── #
        ctk.CTkButton(
            card, text="Create Account", height=45, corner_radius=6,
            fg_color="#C3110C", hover_color="#E6501B",
            font=("Arial", 16, "bold"), text_color="white",
            command=self.create_account
        ).pack(fill="x", padx=PADX, pady=(6, 14))

        # ── Already have an account? ──────────────────────────────────── #
        login_row = ctk.CTkFrame(card, fg_color="transparent")
        login_row.pack(anchor="center", pady=(0, 28))
        ctk.CTkLabel(login_row, text="Already have an account?  ",
                     font=("Arial", 14), text_color="#666666").pack(side="left")
        ctk.CTkButton(
            login_row, text="Login", font=("Arial", 14, "bold"),
            text_color="#C3110C", fg_color="transparent",
            hover_color="#E0E0E0", width=50, command=self.show_login
        ).pack(side="left")

    # ------------------------------------------------------------------ #
    def _toggle_password(self):
        self._show_password = not self._show_password
        self.password_entry.configure(show="" if self._show_password else "•")
        self.toggle_pass.configure(text="🔒" if self._show_password else "👁")

    def _toggle_confirm(self):
        self._show_confirm = not self._show_confirm
        self.confirm_entry.configure(show="" if self._show_confirm else "•")
        self.toggle_conf.configure(text="🔒" if self._show_confirm else "👁")

    # ------------------------------------------------------------------ #
    def create_account(self):
        first_name = self.fname_entry.get().strip()
        last_name  = self.lname_entry.get().strip()
        email      = self.email_entry.get().strip()
        phone      = self.phone_entry.get().strip()
        department = self.dept_dropdown.get()
        position   = self.position_entry.get().strip()
        role       = self.role_dropdown.get()
        hire_date  = self.hire_date_picker.get_date()
        password   = self.password_entry.get()
        confirm    = self.confirm_entry.get()

        # Required fields
        if not all([first_name, last_name, email, phone, position, password, confirm]):
            messagebox.showerror("Validation Error", "All fields marked * are required.")
            return

        # Name validation
        if len(first_name) < 2 or not re.match(r'^[A-Za-z\s\-]+$', first_name):
            messagebox.showerror("Validation Error",
                                 "First name must be at least 2 letters (no digits or symbols).")
            return
        if len(last_name) < 2 or not re.match(r'^[A-Za-z\s\-]+$', last_name):
            messagebox.showerror("Validation Error",
                                 "Last name must be at least 2 letters (no digits or symbols).")
            return

        # Email
        if not self._valid_email(email):
            messagebox.showerror("Validation Error",
                                 "Please enter a valid email address (e.g. user@example.com).")
            self.email_entry.focus()
            return

        # Phone
        if not self._valid_phone(phone):
            messagebox.showerror("Validation Error",
                                 "Phone must be 7–15 digits (spaces, -, +, () allowed).")
            self.phone_entry.focus()
            return

        # Department
        if department == "Select Department":
            messagebox.showerror("Validation Error", "Please select a department.")
            return

        # Position
        if len(position) < 2:
            messagebox.showerror("Validation Error",
                                 "Position/Job title must be at least 2 characters.")
            self.position_entry.focus()
            return

        # Hire date
        if not hire_date:
            messagebox.showerror("Validation Error", "Please select a hire date.")
            return

        # Password strength
        ok, msg = self._password_strength(password)
        if not ok:
            messagebox.showerror("Weak Password", msg)
            self.password_entry.focus()
            return

        # Confirm match
        if password != confirm:
            messagebox.showerror("Validation Error", "Passwords do not match. Please re-enter.")
            self.confirm_entry.delete(0, 'end')
            self.confirm_entry.focus()
            return

        # Resolve department ID
        dept_id = next(
            (d['DepartmentID'] for d in self.departments if d['DepartmentName'] == department),
            None
        )

        success, message = register_user(
            first_name, last_name, email, password, phone, dept_id,
            position=position, role=role, hire_date=hire_date
        )
        if success:
            messagebox.showinfo("Account Created",
                                message + "\n\nYou can now log in with your credentials.")
            self.show_login()
        else:
            messagebox.showerror("Registration Failed", message)

    def show_login(self):
        self.controller.show_login_screen()
