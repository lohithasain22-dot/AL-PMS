"""
Login Screen
Centered card layout with show/hide password and validation.
"""

import customtkinter as ctk
from tkinter import messagebox
import re
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from functions import authenticate_user


class LoginScreen(ctk.CTkFrame):
    """Login screen with email and password authentication"""

    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="#5C2018")
        self.controller = controller
        self.pack(fill="both", expand=True)
        self._show_password = False
        self.create_login_card()

    def create_login_card(self):
        card = ctk.CTkFrame(self, width=420, height=580, fg_color="white", corner_radius=12)
        card.place(relx=0.5, rely=0.5, anchor="center")

        # Logo
        logo_frame = ctk.CTkFrame(card, width=80, height=80, fg_color="#C3110C", corner_radius=40)
        logo_frame.place(x=170, y=40)
        ctk.CTkLabel(logo_frame, text="P", font=("Arial", 36, "bold"), text_color="white").place(relx=0.5, rely=0.5, anchor="center")

        # Title
        ctk.CTkLabel(card, text="Welcome Back", font=("Arial", 28, "bold"), text_color="#280905").place(x=210, y=140, anchor="center")
        ctk.CTkLabel(card, text="Payroll Management System", font=("Arial", 14), text_color="#666666").place(x=210, y=175, anchor="center")

        # Email
        ctk.CTkLabel(card, text="Username or Email", font=("Arial", 14, "bold"), text_color="#280905").place(x=40, y=210)
        self.email_entry = ctk.CTkEntry(
            card, width=340, height=45, border_width=2, border_color="#DDDDDD",
            fg_color="white", text_color="#333333",
            placeholder_text="Enter your username or email", font=("Arial", 14)
        )
        self.email_entry.place(x=40, y=240)

        # Password row with show/hide toggle
        ctk.CTkLabel(card, text="Password", font=("Arial", 14, "bold"), text_color="#280905").place(x=40, y=300)

        self.password_entry = ctk.CTkEntry(
            card, width=295, height=45, border_width=2, border_color="#DDDDDD",
            fg_color="white", text_color="#333333",
            placeholder_text="Enter your password", show="•", font=("Arial", 14)
        )
        self.password_entry.place(x=40, y=330)

        self.toggle_btn = ctk.CTkButton(
            card, text="👁", width=40, height=45,
            fg_color="#EEEEEE", hover_color="#DDDDDD",
            text_color="#555555", font=("Arial", 16),
            corner_radius=6, command=self._toggle_password
        )
        self.toggle_btn.place(x=340, y=330)

        # Remember me + Forgot password
        self.remember_var = ctk.BooleanVar()
        ctk.CTkCheckBox(
            card, text="Remember me", variable=self.remember_var,
            font=("Arial", 13), text_color="#666666", fg_color="#C3110C",
            hover_color="#E6501B", checkbox_width=18, checkbox_height=18
        ).place(x=40, y=393)

        ctk.CTkButton(
            card, text="Forgot Password?", font=("Arial", 13, "bold"),
            text_color="#C3110C", fg_color="white", hover_color="#F5F5F5",
            width=140, command=self.show_forgot_password
        ).place(x=238, y=388)

        # Login button
        ctk.CTkButton(
            card, text="Login", width=340, height=45, corner_radius=6,
            fg_color="#C3110C", hover_color="#E6501B",
            font=("Arial", 16, "bold"), text_color="white", command=self.login
        ).place(x=40, y=445)

        # Sign-up link
        signup_frame = ctk.CTkFrame(card, fg_color="white")
        signup_frame.place(x=210, y=515, anchor="center")
        ctk.CTkLabel(signup_frame, text="Don't have an account?  ", font=("Arial", 14), text_color="#666666").pack(side="left")
        ctk.CTkButton(
            signup_frame, text="Sign Up", font=("Arial", 14, "bold"),
            text_color="#C3110C", fg_color="white", hover_color="white",
            width=60, command=self.show_signup
        ).pack(side="left")

        self.email_entry.bind("<Return>", lambda e: self.login())
        self.password_entry.bind("<Return>", lambda e: self.login())

    # ------------------------------------------------------------------ #
    def _toggle_password(self):
        self._show_password = not self._show_password
        self.password_entry.configure(show="" if self._show_password else "•")
        self.toggle_btn.configure(text="🔒" if self._show_password else "👁")

    @staticmethod
    def _valid_email(email: str) -> bool:
        return bool(re.match(r'^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$', email))

    def login(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get()

        if not email:
            messagebox.showerror("Validation Error", "Please enter your email address.")
            self.email_entry.focus()
            return
        if not self._valid_email(email):
            messagebox.showerror("Validation Error", "Please enter a valid email address (e.g. user@example.com).")
            self.email_entry.focus()
            return
        if not password:
            messagebox.showerror("Validation Error", "Please enter your password.")
            self.password_entry.focus()
            return

        user = authenticate_user(email, password)
        if user:
            self.controller.set_current_user(user['UserID'], user, user['Role'])
            if user['Role'] in ["Admin", "Payroll Admin", "HR Manager"]:
                self.controller.show_admin_dashboard()
            else:
                self.controller.show_employee_dashboard()
        else:
            messagebox.showerror("Login Failed", "Invalid email or password.\n\nPlease check your credentials and try again.")
            self.password_entry.delete(0, 'end')
            self.password_entry.focus()

    def show_signup(self):
        self.controller.show_signup_screen()

    def show_forgot_password(self):
        self.controller.show_forgot_password_screen()
