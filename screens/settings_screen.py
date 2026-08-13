"""
Settings Screen (ADMIN ONLY)
System configuration and settings management
"""

import customtkinter as ctk
from tkinter import messagebox


class SettingsScreen(ctk.CTkFrame):
    """System settings screen for administrators"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="#F5F5F5")
        self.controller = controller
        self.pack(fill="both", expand=True)
        
        self.user = self.controller.current_user
        self.user_id = self.controller.current_user_id
        
        self.create_navbar()
        self.create_settings_content()
    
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
            ("Dashboard", lambda: self.controller.show_admin_dashboard()),
            ("Employees", lambda: self.controller.show_employees_screen()),
            ("Payroll", lambda: self.controller.show_admin_payroll_screen()),
            ("Leave Management", lambda: self.controller.show_leave_management_screen()),
            ("Reports", lambda: self.controller.show_admin_reports_screen()),
            ("Settings", self.show_settings)
        ]
        
        x_pos = 100
        for text, command in nav_buttons:
            btn = ctk.CTkButton(
                navbar, text=text, width=140, height=35,
                fg_color="transparent" if text != "Settings" else "#FFFFFF",
                hover_color="#FFFFFF", font=("Arial", 15),
                text_color="white" if text != "Settings" else "black", corner_radius=5, command=command
            )
            btn.place(x=x_pos, y=17)
            x_pos += 160
        
        user_frame = ctk.CTkFrame(navbar, fg_color="transparent")
        user_frame.place(x=1170, y=15)
        
        avatar = ctk.CTkFrame(user_frame, width=40, height=40, fg_color="#C3110C", corner_radius=20)
        avatar.pack(side="left", padx=(0, 12))
        
        avatar_label = ctk.CTkLabel(avatar, text="AD", font=("Arial", 14, "bold"), text_color="white")
        avatar_label.place(relx=0.5, rely=0.5, anchor="center")
        
        user_info = ctk.CTkFrame(user_frame, fg_color="transparent")
        user_info.pack(side="left", padx=(0, 20))
        
        name_label = ctk.CTkLabel(user_info, text="Admin User", font=("Arial", 14, "bold"), text_color="white")
        name_label.pack(anchor="w")
        
        role_label = ctk.CTkLabel(user_info, text="System Administrator", font=("Arial", 12), text_color="#FFFFFF")
        role_label.pack(anchor="w")
        
        logout_btn = ctk.CTkButton(navbar, text="Logout", width=80, height=35, fg_color="#E6501B", hover_color="#C3110C", font=("Arial", 14, "bold"), text_color="white", corner_radius=5, command=self.logout)
        logout_btn.place(x=1340, y=17)
    
    def create_settings_content(self):
        """Create settings content"""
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
        
        title = ctk.CTkLabel(header, text="System Settings", font=("Arial", 26, "bold"), text_color="#280905")
        title.place(x=30, y=20)
        
        subtitle = ctk.CTkLabel(header, text="Configure system preferences and settings", font=("Arial", 15), text_color="#666666")
        subtitle.place(x=30, y=55)
        
        # Settings categories
        self.create_settings_grid(container)
    
    def create_settings_grid(self, parent):
        """Create settings categories grid"""
        grid_frame = ctk.CTkFrame(parent, fg_color="transparent")
        grid_frame.pack(fill="both", expand=True)
        
        settings = [
            ("⚙ General Settings", "System-wide configurations", "#C3110C", self.general_settings),
            ("💰 Payroll Settings", "Payroll processing rules", "#28A745", self.payroll_settings),
            ("📅 Leave Policies", "Leave types and accrual rules", "#FFC107", self.leave_policies),
            ("🏢 Company Information", "Organization details", "#17A2B8", self.company_info),
            ("🔐 Security & Access", "User permissions and security", "#DC3545", self.security_settings),
            ("📧 Email Configuration", "SMTP and notification settings", "#6610F2", self.email_config),
            ("📊 Report Templates", "Custom report configurations", "#FD7E14", self.report_templates),
            ("🔄 Backup & Restore", "Data backup management", "#20C997", self.backup_restore),
            ("📱 Integrations", "Third-party integrations", "#E83E8C", self.integrations),
            ("🎨 Appearance", "Theme and branding", "#6F42C1", self.appearance),
            ("📜 Audit Logs", "System activity logs", "#868E96", self.audit_logs),
            ("⚡ Performance", "System optimization", "#FD7E14", self.performance)
        ]
        
        for i, (title_text, desc, color, command) in enumerate(settings):
            row = i // 3
            col = i % 3
            
            card = ctk.CTkFrame(grid_frame, fg_color="white", corner_radius=10, width=450, height=140)
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            card.pack_propagate(False)
            
            bar = ctk.CTkFrame(card, width=4, height=140, fg_color=color, corner_radius=0)
            bar.place(x=0, y=0)
            
            title_label = ctk.CTkLabel(card, text=title_text, font=("Arial", 17, "bold"), text_color="#280905")
            title_label.place(x=20, y=25)
            
            desc_label = ctk.CTkLabel(card, text=desc, font=("Arial", 14), text_color="#666666")
            desc_label.place(x=20, y=60)
            
            config_btn = ctk.CTkButton(card, text="Configure", width=400, height=40, fg_color=color, hover_color=color, font=("Arial", 14, "bold"), text_color="white", corner_radius=6, command=command)
            config_btn.place(x=20, y=90)
        
        for i in range(3):
            grid_frame.grid_columnconfigure(i, weight=1)
    
    # Settings methods
    def general_settings(self):
        """General settings"""
        messagebox.showinfo("General Settings", "General system settings:\n\n- Application name\n- Date/time format\n- Default language\n- Timezone\n- Currency format\n- Working hours\n- Week start day")
    
    def payroll_settings(self):
        """Payroll settings"""
        messagebox.showinfo("Payroll Settings", "Payroll configuration:\n\n- Pay frequency\n- Tax calculation rules\n- Overtime rates\n- Bonus structure\n- Deduction categories\n- Pay period settings")
    
    def leave_policies(self):
        """Leave policies"""
        messagebox.showinfo("Leave Policies", "Leave policy configuration:\n\n- Leave types\n- Accrual rates\n- Carry forward rules\n- Maximum balance\n- Approval workflow\n- Holiday calendar")
    
    def company_info(self):
        """Company information"""
        messagebox.showinfo("Company Information", "Organization details:\n\n- Company name\n- Address\n- Tax ID\n- Contact information\n- Logo and branding\n- Legal information")
    
    def security_settings(self):
        """Security settings"""
        messagebox.showinfo("Security & Access", "Security configuration:\n\n- Password policies\n- Session timeout\n- Two-factor authentication\n- Role permissions\n- IP restrictions\n- Login attempt limits")
    
    def email_config(self):
        """Email configuration"""
        messagebox.showinfo("Email Configuration", "Email settings:\n\n- SMTP server\n- Email templates\n- Notification triggers\n- Sender address\n- Email frequency\n- Signature")
    
    def report_templates(self):
        """Report templates"""
        messagebox.showinfo("Report Templates", "Report configuration:\n\n- Custom templates\n- Default layouts\n- Data fields\n- Schedule reports\n- Distribution lists\n- Format preferences")
    
    def backup_restore(self):
        """Backup and restore"""
        messagebox.showinfo("Backup & Restore", "Data management:\n\n- Automatic backups\n- Backup frequency\n- Retention period\n- Restore data\n- Export database\n- Download backups")
    
    def integrations(self):
        """Integrations"""
        messagebox.showinfo("Integrations", "Third-party integrations:\n\n- Accounting software\n- Time tracking\n- HR systems\n- API keys\n- Webhooks\n- SSO providers")
    
    def appearance(self):
        """Appearance"""
        messagebox.showinfo("Appearance", "Theme and branding:\n\n- Color scheme\n- Logo\n- Favicon\n- Font styles\n- Layout preferences\n- White labeling")
    
    def audit_logs(self):
        """Audit logs"""
        messagebox.showinfo("Audit Logs", "System activity logs:\n\n- User actions\n- Login history\n- Data changes\n- Export logs\n- Filter by date\n- Search logs")
    
    def performance(self):
        """Performance"""
        messagebox.showinfo("Performance", "System optimization:\n\n- Cache settings\n- Database optimization\n- Session management\n- Query performance\n- Log rotation\n- Resource monitoring")
    
    def show_settings(self):
        """Refresh settings"""
        self.controller.show_settings_screen()
    
    def logout(self):
        """Logout"""
        result = messagebox.askyesno("Logout", "Are you sure you want to logout?")
        if result:
            self.controller.logout()