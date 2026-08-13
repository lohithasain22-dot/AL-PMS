"""
Profile Screen (EMPLOYEE ONLY)
Manage personal profile and settings
"""

import re
import customtkinter as ctk
from tkinter import messagebox
from functions import get_user_details, update_user_contact, change_user_password


class ProfileScreen(ctk.CTkFrame):
    """Profile management screen for employees"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="#F5F5F5")
        self.controller = controller
        self.pack(fill="both", expand=True)
        
        self.user = self.controller.current_user
        self.user_id = self.controller.current_user_id
        
        self.create_navbar()
        self.create_profile_content()
    
    def create_navbar(self):
        """Create navigation bar"""
        navbar = ctk.CTkFrame(self, height=70, fg_color="#280905", corner_radius=0)
        navbar.pack(fill="x", side="top")
        navbar.pack_propagate(False)
        
        logo_frame = ctk.CTkFrame(navbar, width=50, height=50, fg_color="#C3110C", corner_radius=25)
        logo_frame.place(x=20, y=10)
        
        logo_label = ctk.CTkLabel(logo_frame, text="P", font=("Arial", 24, "bold"), text_color="white")
        logo_label.place(relx=0.5, rely=0.5, anchor="center")
        
        nav_buttons = [
            ("Dashboard", lambda: self.controller.show_employee_dashboard()),
            ("Payroll", lambda: self.controller.show_payroll_screen()),
            ("Leave Requests", lambda: self.controller.show_leave_request_screen()),
            ("Reports", lambda: self.controller.show_employee_reports_screen()),
            ("Profile", self.show_profile)
        ]
        
        x_pos = 100
        for text, command in nav_buttons:
            btn = ctk.CTkButton(
                navbar, text=text, width=120, height=35,
                fg_color="transparent" if text != "Profile" else "#FFFFFF",
                hover_color="#FFFFFF", font=("Arial", 15),
                text_color="white" if text != "Profile" else "black", corner_radius=5, command=command
            )
            btn.place(x=x_pos, y=17)
            x_pos += 140
        
        user_frame = ctk.CTkFrame(navbar, fg_color="transparent")
        user_frame.place(x=1640, y=15)
        
        avatar = ctk.CTkFrame(user_frame, width=40, height=40, fg_color="#C3110C", corner_radius=20)
        avatar.pack(side="left", padx=(0, 12))
        
        initials = f"{self.user['FirstName'][0]}{self.user['LastName'][0]}"
        avatar_label = ctk.CTkLabel(avatar, text=initials, font=("Arial", 14, "bold"), text_color="white")
        avatar_label.place(relx=0.5, rely=0.5, anchor="center")
        
        user_info = ctk.CTkFrame(user_frame, fg_color="transparent")
        user_info.pack(side="left", padx=(0, 20))
        
        name_label = ctk.CTkLabel(user_info, text=f"{self.user['FirstName']} {self.user['LastName']}", font=("Arial", 14, "bold"), text_color="white")
        name_label.pack(anchor="w")
        
        role_label = ctk.CTkLabel(user_info, text="Employee", font=("Arial", 12), text_color="#FFFFFF")
        role_label.pack(anchor="w")
        
        logout_btn = ctk.CTkButton(navbar, text="Logout", width=80, height=35, fg_color="#E6501B", hover_color="#C3110C", font=("Arial", 14, "bold"), text_color="white", corner_radius=5, command=self.logout)
        logout_btn.place(x=1800, y=17)
    
    def create_profile_content(self):
        """Create profile content"""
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

        # Header
        header = ctk.CTkFrame(container, fg_color="white", corner_radius=10, height=120)
        header.pack(fill="x", pady=(0, 20))
        header.pack_propagate(False)
        
        # Large avatar
        avatar_frame = ctk.CTkFrame(header, width=80, height=80, fg_color="#C3110C", corner_radius=40)
        avatar_frame.place(x=30, y=20)
        
        initials = f"{self.user['FirstName'][0]}{self.user['LastName'][0]}"
        avatar_label = ctk.CTkLabel(avatar_frame, text=initials, font=("Arial", 32, "bold"), text_color="white")
        avatar_label.place(relx=0.5, rely=0.5, anchor="center")
        
        title = ctk.CTkLabel(header, text=f"{self.user['FirstName']} {self.user['LastName']}", font=("Arial", 26, "bold"), text_color="#280905")
        title.place(x=130, y=30)
        
        subtitle = ctk.CTkLabel(header, text=f"{self.user['Position']} • {self.user['Role']}", font=("Arial", 16), text_color="#666666")
        subtitle.place(x=130, y=65)
        
        # Edit button
        edit_btn = ctk.CTkButton(header, text="✏ Edit Profile", width=150, height=40, fg_color="#C3110C", hover_color="#E6501B", font=("Arial", 14, "bold"), text_color="white", corner_radius=6, command=self.edit_profile)
        edit_btn.place(x=1230, y=40)
        
        # Main content grid
        main_grid = ctk.CTkFrame(container, fg_color="transparent")
        main_grid.pack(fill="both", expand=True)
        
        # Personal Information (left)
        self.create_personal_info(main_grid)
        
        # Security Settings (right)
        self.create_security_settings(main_grid)
    
    def create_personal_info(self, parent):
        """Create personal information section"""
        info_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        info_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        title = ctk.CTkLabel(info_frame, text="Personal Information", font=("Arial", 20, "bold"), text_color="#280905")
        title.pack(anchor="w", padx=25, pady=(25, 15))
        
        divider = ctk.CTkFrame(info_frame, height=2, fg_color="#F0F0F0")
        divider.pack(fill="x", padx=25, pady=(0, 20))
        
        user_details = get_user_details(self.user_id)
        
        fields = [
            ("Email Address", user_details['Email']),
            ("Phone Number", user_details['Phone'] or "Not provided"),
            ("Department", user_details['DepartmentName'] or "Not assigned"),
            ("Position", user_details['Position']),
            ("Location", user_details['Location'] or "Not specified"),
            ("Employee ID", str(user_details['UserID']))
        ]
        
        for label, value in fields:
            field_frame = ctk.CTkFrame(info_frame, fg_color="#FAFAFA", corner_radius=5, height=70)
            field_frame.pack(fill="x", padx=25, pady=(0, 12))
            field_frame.pack_propagate(False)
            
            label_widget = ctk.CTkLabel(field_frame, text=label, font=("Arial", 13, "bold"), text_color="#666666")
            label_widget.place(x=20, y=15)
            
            value_widget = ctk.CTkLabel(field_frame, text=value, font=("Arial", 15), text_color="#280905")
            value_widget.place(x=20, y=38)
    
    def create_security_settings(self, parent):
        """Create security settings section"""
        security_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        security_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        title = ctk.CTkLabel(security_frame, text="Security Settings", font=("Arial", 20, "bold"), text_color="#280905")
        title.pack(anchor="w", padx=25, pady=(25, 15))
        
        divider = ctk.CTkFrame(security_frame, height=2, fg_color="#F0F0F0")
        divider.pack(fill="x", padx=25, pady=(0, 20))
        
        # Change Password
        password_card = ctk.CTkFrame(security_frame, fg_color="#FAFAFA", corner_radius=8, height=100)
        password_card.pack(fill="x", padx=25, pady=(0, 15))
        password_card.pack_propagate(False)
        
        password_title = ctk.CTkLabel(password_card, text="🔒 Change Password", font=("Arial", 16, "bold"), text_color="#280905")
        password_title.place(x=20, y=20)
        
        password_desc = ctk.CTkLabel(password_card, text="Update your password to keep your account secure", font=("Arial", 13), text_color="#666666")
        password_desc.place(x=20, y=48)
        
        change_pwd_btn = ctk.CTkButton(password_card, text="Change Password", width=180, height=35, fg_color="#C3110C", hover_color="#E6501B", font=("Arial", 13, "bold"), text_color="white", corner_radius=5, command=self.change_password)
        change_pwd_btn.place(x=400, y=32)
        
        # # Two-Factor Authentication
        # tfa_card = ctk.CTkFrame(security_frame, fg_color="#FAFAFA", corner_radius=8, height=100)
        # tfa_card.pack(fill="x", padx=25, pady=(0, 15))
        # tfa_card.pack_propagate(False)
        
        # tfa_title = ctk.CTkLabel(tfa_card, text="🛡 Two-Factor Authentication", font=("Arial", 16, "bold"), text_color="#280905")
        # tfa_title.place(x=20, y=20)
        
        # tfa_desc = ctk.CTkLabel(tfa_card, text="Add an extra layer of security to your account", font=("Arial", 13), text_color="#666666")
        # tfa_desc.place(x=20, y=48)
        
        # enable_tfa_btn = ctk.CTkButton(tfa_card, text="Enable 2FA", width=180, height=35, fg_color="#28A745", hover_color="#218838", font=("Arial", 13, "bold"), text_color="white", corner_radius=5, command=self.enable_2fa)
        # enable_tfa_btn.place(x=400, y=32)
        
        # # Notifications
        # notif_card = ctk.CTkFrame(security_frame, fg_color="#FAFAFA", corner_radius=8, height=100)
        # notif_card.pack(fill="x", padx=25, pady=(0, 15))
        # notif_card.pack_propagate(False)
        
        # notif_title = ctk.CTkLabel(notif_card, text="🔔 Notification Preferences", font=("Arial", 16, "bold"), text_color="#280905")
        # notif_title.place(x=20, y=20)
        
        # notif_desc = ctk.CTkLabel(notif_card, text="Manage email and in-app notification settings", font=("Arial", 13), text_color="#666666")
        # notif_desc.place(x=20, y=48)
        
        # manage_notif_btn = ctk.CTkButton(notif_card, text="Manage Notifications", width=180, height=35, fg_color="#FFC107", hover_color="#E0A800", font=("Arial", 13, "bold"), text_color="white", corner_radius=5, command=self.manage_notifications)
        # manage_notif_btn.place(x=400, y=32)
    
    # ── Action methods ─────────────────────────────────────────────────── #
    def edit_profile(self):
        details = get_user_details(self.user_id)
        if not details:
            messagebox.showerror("Error", "Could not load profile data.")
            return

        dlg = ctk.CTkToplevel(self)
        dlg.title("Edit Contact Information")
        dlg.geometry("440x480")
        dlg.resizable(False, False)
        dlg.grab_set()

        ctk.CTkLabel(dlg, text="Edit Contact Information",
                     font=("Arial", 18, "bold"), text_color="#280905").pack(padx=30, pady=(20, 6), anchor="w")
        ctk.CTkFrame(dlg, height=2, fg_color="#EEEEEE").pack(fill="x", padx=30, pady=(0, 14))

        ctk.CTkLabel(dlg, text="Phone Number", font=("Arial", 13, "bold"),
                     text_color="#280905").pack(anchor="w", padx=30, pady=(0, 4))
        phone_entry = ctk.CTkEntry(dlg, height=38, border_width=2, border_color="#DDDDDD",
                                   fg_color="white", text_color="#333333", font=("Arial", 13))
        phone_entry.pack(fill="x", padx=30, pady=(0, 6))
        phone_entry.insert(0, details.get('Phone') or "")

        ctk.CTkLabel(dlg, text="Email (read-only)", font=("Arial", 13, "bold"),
                     text_color="#280905").pack(anchor="w", padx=30, pady=(8, 4))
        email_disp = ctk.CTkEntry(dlg, height=38, border_width=2, border_color="#EEEEEE",
                                  fg_color="#F5F5F5", text_color="#888888", font=("Arial", 13),
                                  state="readonly")
        email_disp.pack(fill="x", padx=30, pady=(0, 14))
        email_disp.configure(state="normal")
        email_disp.insert(0, details['Email'])
        email_disp.configure(state="readonly")

        def save():
            phone = phone_entry.get().strip()
            if phone and not re.match(r'^[\d\s\-\+\(\)]{7,15}$', phone):
                messagebox.showerror("Validation",
                                     "Phone must be 7–15 digits (spaces, -, +, () allowed).",
                                     parent=dlg)
                return
            ok, msg = update_user_contact(self.user_id, phone or None)
            if ok:
                messagebox.showinfo("Updated", msg, parent=dlg)
                dlg.destroy()
                self.controller.show_profile_screen()
            else:
                messagebox.showerror("Error", msg, parent=dlg)

        ctk.CTkButton(dlg, text="Save Changes", height=40,
                      fg_color="#C3110C", hover_color="#E6501B",
                      font=("Arial", 15, "bold"), text_color="white",
                      corner_radius=6, command=save).pack(fill="x", padx=30, pady=(0, 16))

    def change_password(self):
        dlg = ctk.CTkToplevel(self)
        dlg.title("Change Password")
        dlg.geometry("440x380")
        dlg.resizable(False, False)
        dlg.grab_set()

        ctk.CTkLabel(dlg, text="Change Password",
                     font=("Arial", 18, "bold"), text_color="#280905").pack(padx=30, pady=(20, 6), anchor="w")
        ctk.CTkFrame(dlg, height=2, fg_color="#EEEEEE").pack(fill="x", padx=30, pady=(0, 14))

        show_vars = {}

        def pw_row(label, key):
            ctk.CTkLabel(dlg, text=label, font=("Arial", 13, "bold"),
                         text_color="#280905").pack(anchor="w", padx=30, pady=(0, 4))
            row = ctk.CTkFrame(dlg, fg_color="transparent")
            row.pack(fill="x", padx=30, pady=(0, 10))
            e = ctk.CTkEntry(row, height=38, border_width=2, border_color="#DDDDDD",
                             fg_color="white", text_color="#333333", show="•", font=("Arial", 13))
            e.pack(side="left", fill="x", expand=True, padx=(0, 6))
            show_vars[key] = False

            def toggle(entry=e, k=key, btn_ref=[None]):
                show_vars[k] = not show_vars[k]
                entry.configure(show="" if show_vars[k] else "•")
                if btn_ref[0]:
                    btn_ref[0].configure(text="🔒" if show_vars[k] else "👁")

            btn = ctk.CTkButton(row, text="👁", width=38, height=38,
                                fg_color="#EEEEEE", hover_color="#DDDDDD",
                                text_color="#555555", font=("Arial", 14),
                                corner_radius=6, command=toggle)
            btn.pack(side="right")
            return e

        cur_entry  = pw_row("Current Password", "cur")
        new_entry  = pw_row("New Password",     "new")
        conf_entry = pw_row("Confirm New Password", "conf")

        def save():
            current = cur_entry.get()
            new_pw  = new_entry.get()
            confirm = conf_entry.get()

            if not all([current, new_pw, confirm]):
                messagebox.showerror("Validation", "All fields are required.", parent=dlg)
                return
            if len(new_pw) < 8:
                messagebox.showerror("Validation", "New password must be at least 8 characters.", parent=dlg)
                return
            if not re.search(r'[A-Z]', new_pw):
                messagebox.showerror("Validation", "New password must contain an uppercase letter.", parent=dlg)
                return
            if not re.search(r'[a-z]', new_pw):
                messagebox.showerror("Validation", "New password must contain a lowercase letter.", parent=dlg)
                return
            if not re.search(r'\d', new_pw):
                messagebox.showerror("Validation", "New password must contain a digit.", parent=dlg)
                return
            if not re.search(r'[!@#$%^&*()_+\-=\[\]{};\'\\:"|,.<>\/?]', new_pw):
                messagebox.showerror("Validation", "New password must contain a special character.", parent=dlg)
                return
            if new_pw != confirm:
                messagebox.showerror("Validation", "New passwords do not match.", parent=dlg)
                conf_entry.delete(0, 'end')
                return

            ok, msg = change_user_password(self.user_id, current, new_pw)
            if ok:
                messagebox.showinfo("Success", msg, parent=dlg)
                dlg.destroy()
            else:
                messagebox.showerror("Error", msg, parent=dlg)

        ctk.CTkButton(dlg, text="Change Password", height=40,
                      fg_color="#C3110C", hover_color="#E6501B",
                      font=("Arial", 15, "bold"), text_color="white",
                      corner_radius=6, command=save).pack(fill="x", padx=30, pady=(0, 16))

    def enable_2fa(self):
        messagebox.showinfo("Two-Factor Authentication",
                            "2FA is not currently configured in this system.\n\n"
                            "Contact your system administrator to enable "
                            "two-factor authentication for your account.")

    def manage_notifications(self):
        messagebox.showinfo("Notification Preferences",
                            "Notification settings are managed by your system administrator.\n\n"
                            "You will receive email notifications for:\n"
                            "• Leave request approvals / rejections\n"
                            "• Payroll processing\n"
                            "• Password reset confirmations")
    
    def show_profile(self):
        """Refresh profile"""
        self.controller.show_profile_screen()
    
    def logout(self):
        """Logout"""
        result = messagebox.askyesno("Logout", "Are you sure you want to logout?")
        if result:
            self.controller.logout()