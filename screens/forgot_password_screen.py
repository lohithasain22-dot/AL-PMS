"""
Forgot Password Screen
3-step flow: Enter email → Verify OTP → Set new password.
OTP is sent via SMTP (configured in config.py).
"""

import customtkinter as ctk
from tkinter import messagebox
import re
from datetime import datetime, timedelta
from functions import email_exists, generate_otp, send_otp_email, update_user_password


# How long the OTP is valid
OTP_VALIDITY_MINUTES = 10


class ForgotPasswordScreen(ctk.CTkFrame):
    """Multi-step forgot-password / OTP flow."""

    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="#5C2018")
        self.controller = controller
        self.pack(fill="both", expand=True)

        # State
        self._reset_email = ""
        self._otp_code    = ""
        self._otp_expiry  = None
        self._show_new    = False
        self._show_conf   = False

        # Container that holds whichever step-card is active
        self._card_holder = ctk.CTkFrame(self, fg_color="transparent")
        self._card_holder.place(relx=0.5, rely=0.5, anchor="center")

        self._show_step_1()

    # ================================================================== #
    #  STEP 1 – Email entry
    # ================================================================== #
    def _show_step_1(self):
        self._clear_card_holder()

        card = ctk.CTkFrame(self._card_holder, width=440, height=500,
                            fg_color="white", corner_radius=12)
        card.pack()

        # Logo
        logo = ctk.CTkFrame(card, width=80, height=80, fg_color="#C3110C", corner_radius=40)
        logo.place(x=180, y=40)
        ctk.CTkLabel(logo, text="P", font=("Arial", 36, "bold"), text_color="white").place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(card, text="Forgot Password?", font=("Arial", 26, "bold"), text_color="#280905").place(x=220, y=145, anchor="center")
        ctk.CTkLabel(
            card,
            text="Enter your registered email address.\nWe will send you a 6-digit OTP.",
            font=("Arial", 14), text_color="#666666", justify="center"
        ).place(x=220, y=190, anchor="center")

        # Info box
        info = ctk.CTkFrame(card, width=360, height=55, fg_color="#FFF5F5",
                            border_width=1, border_color="#FFDDDD", corner_radius=6)
        info.place(x=40, y=230)
        ctk.CTkLabel(
            info,
            text="📧 The OTP is valid for 10 minutes.",
            font=("Arial", 13), text_color="#666666"
        ).place(x=12, y=16)

        ctk.CTkLabel(card, text="Email Address", font=("Arial", 14, "bold"), text_color="#280905").place(x=40, y=302)
        self._email_entry_1 = ctk.CTkEntry(
            card, width=360, height=45, border_width=2, border_color="#DDDDDD",
            fg_color="white", text_color="#333333",
            placeholder_text="Enter your registered email", font=("Arial", 14)
        )
        self._email_entry_1.place(x=40, y=330)

        self._send_btn = ctk.CTkButton(
            card, text="Send OTP", width=360, height=45, corner_radius=6,
            fg_color="#C3110C", hover_color="#E6501B",
            font=("Arial", 16, "bold"), text_color="white",
            command=self._send_otp
        )
        self._send_btn.place(x=40, y=395)

        # Back to login
        back = ctk.CTkFrame(card, fg_color="transparent")
        back.place(x=220, y=460, anchor="center")
        ctk.CTkLabel(back, text="Remember your password?  ", font=("Arial", 14), text_color="#666666").pack(side="left")
        ctk.CTkButton(back, text="Back to Login", font=("Arial", 14, "bold"),
                      text_color="#C3110C", fg_color="#E0E0E0", hover_color="#E0E0E0",
                      width=110, command=self._go_login).pack(side="left")

        self._email_entry_1.bind("<Return>", lambda e: self._send_otp())

    def _send_otp(self):
        email = self._email_entry_1.get().strip()

        if not email:
            messagebox.showerror("Validation Error", "Please enter your email address.")
            return
        if not re.match(r'^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$', email):
            messagebox.showerror("Validation Error", "Please enter a valid email address.")
            return
        if not email_exists(email):
            messagebox.showerror("Not Found", "No account found with that email address.")
            return

        # Generate and send OTP
        otp = generate_otp()
        self._send_btn.configure(state="disabled", text="Sending…")
        self.update()

        success, message = send_otp_email(email, otp)

        self._send_btn.configure(state="normal", text="Send OTP")

        if success:
            self._reset_email = email
            self._otp_code    = otp
            self._otp_expiry  = datetime.now() + timedelta(minutes=OTP_VALIDITY_MINUTES)
            messagebox.showinfo("OTP Sent", f"A 6-digit OTP has been sent to:\n{email}\n\nPlease check your inbox (and spam folder).")
            self._show_step_2()
        else:
            # Show OTP on screen as fallback when SMTP is not yet configured
            answer = messagebox.askokcancel(
                "Email Not Sent",
                f"Could not send email:\n{message}\n\n"
                f"(SMTP not configured?)\n\n"
                f"For testing, the OTP is: {otp}\n\n"
                f"Click OK to continue with this OTP, or Cancel to stay here."
            )
            if answer:
                self._reset_email = email
                self._otp_code    = otp
                self._otp_expiry  = datetime.now() + timedelta(minutes=OTP_VALIDITY_MINUTES)
                self._show_step_2()

    # ================================================================== #
    #  STEP 2 – OTP verification
    # ================================================================== #
    def _show_step_2(self):
        self._clear_card_holder()

        card = ctk.CTkFrame(self._card_holder, width=440, height=520,
                            fg_color="white", corner_radius=12)
        card.pack()

        # Logo
        logo = ctk.CTkFrame(card, width=80, height=80, fg_color="#C3110C", corner_radius=40)
        logo.place(x=180, y=40)
        ctk.CTkLabel(logo, text="P", font=("Arial", 36, "bold"), text_color="white").place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(card, text="Verify OTP", font=("Arial", 26, "bold"), text_color="#280905").place(x=220, y=145, anchor="center")

        masked_email = self._mask_email(self._reset_email)
        ctk.CTkLabel(
            card,
            text=f"Enter the 6-digit OTP sent to:\n{masked_email}",
            font=("Arial", 14), text_color="#666666", justify="center"
        ).place(x=220, y=188, anchor="center")

        # Timer label (informational only)
        ctk.CTkLabel(
            card, text=f"⏱  OTP expires in {OTP_VALIDITY_MINUTES} minutes",
            font=("Arial", 13), text_color="#E6501B"
        ).place(x=220, y=230, anchor="center")

        ctk.CTkLabel(card, text="Enter OTP", font=("Arial", 14, "bold"), text_color="#280905").place(x=40, y=265)
        self._otp_entry = ctk.CTkEntry(
            card, width=360, height=55, border_width=2, border_color="#DDDDDD",
            fg_color="white", text_color="#280905",
            placeholder_text="• • • • • •",
            font=("Arial", 28), justify="center"
        )
        self._otp_entry.place(x=40, y=293)

        ctk.CTkButton(
            card, text="Verify OTP", width=360, height=45, corner_radius=6,
            fg_color="#C3110C", hover_color="#E6501B",
            font=("Arial", 16, "bold"), text_color="white",
            command=self._verify_otp
        ).place(x=40, y=370)

        # Resend + back
        resend_frame = ctk.CTkFrame(card, fg_color="transparent")
        resend_frame.place(x=220, y=435, anchor="center")
        ctk.CTkLabel(resend_frame, text="Didn't receive the code?  ", font=("Arial", 13), text_color="#666666").pack(side="left")
        ctk.CTkButton(resend_frame, text="Resend OTP", font=("Arial", 13, "bold"),
                      text_color="#C3110C", fg_color="transparent", hover_color="#E0E0E0",
                      width=90, command=self._resend_otp).pack(side="left")

        back_frame = ctk.CTkFrame(card, fg_color="transparent")
        back_frame.place(x=220, y=475, anchor="center")
        ctk.CTkButton(back_frame, text="← Change Email", font=("Arial", 13, "bold"),
                      text_color="#666666", fg_color="transparent", hover_color="#E0E0E0",
                      width=130, command=self._show_step_1).pack()

        self._otp_entry.bind("<Return>", lambda e: self._verify_otp())
        self._otp_entry.focus()

    def _verify_otp(self):
        entered = self._otp_entry.get().strip().replace(" ", "")

        if not entered:
            messagebox.showerror("Validation Error", "Please enter the OTP.")
            return
        if len(entered) != 6 or not entered.isdigit():
            messagebox.showerror("Validation Error", "OTP must be exactly 6 digits.")
            return
        if datetime.now() > self._otp_expiry:
            messagebox.showerror("Expired", "The OTP has expired. Please request a new one.")
            self._show_step_1()
            return
        if entered != self._otp_code:
            messagebox.showerror("Invalid OTP", "The OTP you entered is incorrect. Please try again.")
            self._otp_entry.delete(0, 'end')
            self._otp_entry.focus()
            return

        self._show_step_3()

    def _resend_otp(self):
        new_otp = generate_otp()
        success, message = send_otp_email(self._reset_email, new_otp)
        if success:
            self._otp_code   = new_otp
            self._otp_expiry = datetime.now() + timedelta(minutes=OTP_VALIDITY_MINUTES)
            messagebox.showinfo("OTP Resent", "A new OTP has been sent to your email.")
        else:
            answer = messagebox.askokcancel(
                "Email Not Sent",
                f"Could not send email:\n{message}\n\nFor testing, the new OTP is: {new_otp}\n\nClick OK to use it."
            )
            if answer:
                self._otp_code   = new_otp
                self._otp_expiry = datetime.now() + timedelta(minutes=OTP_VALIDITY_MINUTES)

    # ================================================================== #
    #  STEP 3 – New password
    # ================================================================== #
    def _show_step_3(self):
        self._clear_card_holder()

        card = ctk.CTkFrame(self._card_holder, width=440, height=560,
                            fg_color="white", corner_radius=12)
        card.pack()

        # Logo
        logo = ctk.CTkFrame(card, width=80, height=80, fg_color="#C3110C", corner_radius=40)
        logo.place(x=180, y=40)
        ctk.CTkLabel(logo, text="P", font=("Arial", 36, "bold"), text_color="white").place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(card, text="Set New Password", font=("Arial", 26, "bold"), text_color="#280905").place(x=220, y=145, anchor="center")
        ctk.CTkLabel(
            card,
            text="Create a strong password for your account.",
            font=("Arial", 14), text_color="#666666"
        ).place(x=220, y=182, anchor="center")

        # Password requirements box
        req_box = ctk.CTkFrame(card, width=360, height=90, fg_color="#F0F8FF",
                               border_width=1, border_color="#B0D0FF", corner_radius=6)
        req_box.place(x=40, y=208)
        ctk.CTkLabel(
            req_box,
            text="Requirements:\n• Minimum 8 characters\n• Uppercase, lowercase, digit & special character (!@#…)",
            font=("Arial", 12), text_color="#333366", justify="left"
        ).place(x=10, y=8)

        # New password
        ctk.CTkLabel(card, text="New Password", font=("Arial", 14, "bold"), text_color="#280905").place(x=40, y=313)
        self._new_pass_entry = ctk.CTkEntry(
            card, width=310, height=45, border_width=2, border_color="#DDDDDD",
            fg_color="white", text_color="#333333", show="•",
            placeholder_text="Create a strong password", font=("Arial", 14)
        )
        self._new_pass_entry.place(x=40, y=341)
        self._toggle_new_btn = ctk.CTkButton(
            card, text="👁", width=40, height=45, fg_color="#EEEEEE",
            hover_color="#DDDDDD", text_color="#555555", font=("Arial", 16),
            corner_radius=6, command=self._toggle_new_pass
        )
        self._toggle_new_btn.place(x=358, y=341)

        # Confirm password
        ctk.CTkLabel(card, text="Confirm Password", font=("Arial", 14, "bold"), text_color="#280905").place(x=40, y=400)
        self._conf_pass_entry = ctk.CTkEntry(
            card, width=310, height=45, border_width=2, border_color="#DDDDDD",
            fg_color="white", text_color="#333333", show="•",
            placeholder_text="Re-enter new password", font=("Arial", 14)
        )
        self._conf_pass_entry.place(x=40, y=428)
        self._toggle_conf_btn = ctk.CTkButton(
            card, text="👁", width=40, height=45, fg_color="#EEEEEE",
            hover_color="#DDDDDD", text_color="#555555", font=("Arial", 16),
            corner_radius=6, command=self._toggle_conf_pass
        )
        self._toggle_conf_btn.place(x=358, y=428)

        ctk.CTkButton(
            card, text="Reset Password", width=360, height=45, corner_radius=6,
            fg_color="#C3110C", hover_color="#E6501B",
            font=("Arial", 16, "bold"), text_color="white",
            command=self._do_reset
        ).place(x=40, y=495)

        self._new_pass_entry.focus()
        self._conf_pass_entry.bind("<Return>", lambda e: self._do_reset())

    def _toggle_new_pass(self):
        self._show_new = not self._show_new
        self._new_pass_entry.configure(show="" if self._show_new else "•")
        self._toggle_new_btn.configure(text="🔒" if self._show_new else "👁")

    def _toggle_conf_pass(self):
        self._show_conf = not self._show_conf
        self._conf_pass_entry.configure(show="" if self._show_conf else "•")
        self._toggle_conf_btn.configure(text="🔒" if self._show_conf else "👁")

    def _do_reset(self):
        new_pass  = self._new_pass_entry.get()
        conf_pass = self._conf_pass_entry.get()

        if not new_pass:
            messagebox.showerror("Validation Error", "Please enter a new password.")
            return

        ok, msg = self._password_strength(new_pass)
        if not ok:
            messagebox.showerror("Weak Password", msg)
            self._new_pass_entry.focus()
            return

        if new_pass != conf_pass:
            messagebox.showerror("Validation Error", "Passwords do not match.")
            self._conf_pass_entry.delete(0, 'end')
            self._conf_pass_entry.focus()
            return

        success, message = update_user_password(self._reset_email, new_pass)
        if success:
            messagebox.showinfo("Password Reset", "Your password has been reset successfully!\n\nPlease log in with your new password.")
            self._go_login()
        else:
            messagebox.showerror("Error", message)

    # ================================================================== #
    #  Helpers
    # ================================================================== #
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
            return False, "Password must contain at least one special character."
        return True, "OK"

    @staticmethod
    def _mask_email(email: str) -> str:
        """Return e.g. jo***@example.com"""
        parts = email.split("@")
        if len(parts) != 2:
            return email
        local = parts[0]
        masked = local[:2] + "*" * max(1, len(local) - 2)
        return f"{masked}@{parts[1]}"

    def _clear_card_holder(self):
        for w in self._card_holder.winfo_children():
            w.destroy()

    def _go_login(self):
        self.controller.show_login_screen()
