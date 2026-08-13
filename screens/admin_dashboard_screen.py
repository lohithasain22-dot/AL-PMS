"""
Admin Dashboard Screen
Matches Figma design with extended navigation and admin features
"""

import customtkinter as ctk
from tkinter import messagebox
from functions import (
    get_total_employees, get_monthly_payroll_total, get_pending_approvals_count,
    get_active_departments_count, get_total_hours_mtd, get_all_employees,
    get_all_pending_approvals, approve_leave_request, reject_leave_request,
    get_department_overview, get_recent_payroll_activity
)


class AdminDashboardScreen(ctk.CTkFrame):
    """Admin dashboard with management features and approvals"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="#F5F5F5")
        self.controller = controller
        self.pack(fill="both", expand=True)
        
        # Get current user data
        self.user = self.controller.current_user
        self.user_id = self.controller.current_user_id
        
        # Create navigation bar
        self.create_navbar()
        
        # Create main content
        self.create_dashboard_content()
    
    def create_navbar(self):
        """Create top navigation bar for admin"""
        navbar = ctk.CTkFrame(
            self,
            height=70,
            fg_color="#280905",
            corner_radius=0
        )
        navbar.pack(fill="x", side="top")
        navbar.pack_propagate(False)
        
        # Logo
        logo_frame = ctk.CTkFrame(
            navbar,
            width=50,
            height=50,
            fg_color="#C3110C",
            corner_radius=25
        )
        logo_frame.place(x=20, y=10)
        
        logo_label = ctk.CTkLabel(
            logo_frame,
            text="P",
            font=("Arial", 24, "bold"),
            text_color="white"
        )
        logo_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Navigation buttons (more options for admin)
        nav_buttons = [
            ("Dashboard", self.show_dashboard),
            ("Employees", self.show_employees),
            ("Payroll", self.show_payroll),
            ("Leave Management", self.show_leave_management),
            ("Reports", self.show_reports)
           # ("Settings", self.show_settings)
        ]
        
        x_pos = 100
        for text, command in nav_buttons:
            btn = ctk.CTkButton(
                navbar,
                text=text,
                width=140,
                height=35,
                fg_color="transparent" if text != "Dashboard" else "#FFFFFF",
                hover_color="#FFFFFF",
                font=("Arial", 15),
                text_color="white" if text != "Dashboard" else "black",
                corner_radius=5,
                command=command
            )
            btn.place(x=x_pos, y=17)
            x_pos += 160
        
        # User info (right side)
        user_frame = ctk.CTkFrame(
            navbar,
            fg_color="transparent"
        )
        user_frame.place(x=1640, y=15)
        
        # User avatar
        avatar = ctk.CTkFrame(
            user_frame,
            width=40,
            height=40,
            fg_color="#C3110C",
            corner_radius=20
        )
        avatar.pack(side="left", padx=(0, 12))
        
        avatar_label = ctk.CTkLabel(
            avatar,
            text="AD",
            font=("Arial", 14, "bold"),
            text_color="white"
        )
        avatar_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # User name and role
        user_info = ctk.CTkFrame(user_frame, fg_color="transparent")
        user_info.pack(side="left", padx=(0, 25))
        
        name_label = ctk.CTkLabel(
            user_info,
            text="Admin User",
            font=("Arial", 14, "bold"),
            text_color="white"
        )
        name_label.pack(anchor="w")
        
        role_label = ctk.CTkLabel(
            user_info,
            text="System Administrator",
            font=("Arial", 12),
            text_color="#FFFFFF"
        )
        role_label.pack(anchor="w")
        
        # Logout button
        logout_btn = ctk.CTkButton(
            navbar,
            text="Logout",
            width=80,
            height=35,
            fg_color="#E6501B",
            hover_color="#C3110C",
            font=("Arial", 14, "bold"),
            text_color="white",
            corner_radius=5,
            command=self.logout
        )
        logout_btn.place(x=1800, y=17)
    
    def create_dashboard_content(self):
        """Create main admin dashboard content"""
        # Scrollable container
        container = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent"
        )
        container.pack(fill="both", expand=True, padx=30, pady=20)
        
        # Header section
        header_frame = ctk.CTkFrame(
            container,
            fg_color="white",
            corner_radius=10,
            height=100
        )
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        
        header_title = ctk.CTkLabel(
            header_frame,
            text="Admin Dashboard 📊",
            font=("Arial", 28, "bold"),
            text_color="#280905"
        )
        header_title.place(x=30, y=25)
        
        header_subtitle = ctk.CTkLabel(
            header_frame,
            text="Manage your organization's payroll and workforce",
            font=("Arial", 15),
            text_color="#666666"
        )
        header_subtitle.place(x=30, y=60)
        
        # Add Employee button
        add_btn = ctk.CTkButton(
            header_frame,
            text="+ Add New Employee",
            width=180,
            height=40,
            fg_color="#C3110C",
            hover_color="#E6501B",
            font=("Arial", 15, "bold"),
            text_color="white",
            corner_radius=6,
            command=self.add_employee
        )
        add_btn.place(x=1200, y=30)
        
        # Stats cards (5 cards for admin)
        self.create_stats_cards(container)
        
        # Main content grid
        self.create_main_content(container)
        
        # Bottom section
        self.create_bottom_section(container)
    
    def create_stats_cards(self, parent):
        """Create 5 statistics cards for admin"""
        stats_frame = ctk.CTkFrame(parent, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 20))
        
        # Get data
        total_emp = get_total_employees()
        monthly_payroll = get_monthly_payroll_total()
        pending_approvals = get_pending_approvals_count()
        active_depts = get_active_departments_count()
        total_hours = get_total_hours_mtd()
        
        payroll_formatted = f"${monthly_payroll/1000000:.1f}M" if monthly_payroll >= 1000000 else f"${monthly_payroll/1000:.0f}K"
        
        stats = [
            ("Total Employees", str(total_emp), "+12 this month", "#C3110C"),
            ("Monthly Payroll", payroll_formatted, "April 2026", "#E6501B"),
            ("Pending Approvals", str(pending_approvals), "Requires action", "#740A03"),
            ("Active Departments", str(active_depts), "All operational", "#280905"),
            ("Total Hours (MTD)", total_hours, "Across all employees", "#FF7F50")
        ]
        
        for i, (label, value, subtext, color) in enumerate(stats):
            card = ctk.CTkFrame(
                stats_frame,
                fg_color="white",
                corner_radius=10,
                width=268,
                height=120
            )
            card.grid(row=0, column=i, padx=8, sticky="ew")
            card.pack_propagate(False)
            
            # Color bar
            bar = ctk.CTkFrame(card, width=4, height=120, fg_color=color, corner_radius=0)
            bar.place(x=0, y=0)
            
            # Content
            label_widget = ctk.CTkLabel(
                card,
                text=label,
                font=("Arial", 13),
                text_color="#666666"
            )
            label_widget.place(x=20, y=20)
            
            value_widget = ctk.CTkLabel(
                card,
                text=value,
                font=("Arial", 32, "bold"),
                text_color="#280905"
            )
            value_widget.place(x=20, y=45)
            
            sub_widget = ctk.CTkLabel(
                card,
                text=subtext,
                font=("Arial", 12),
                text_color="#666666"
            )
            sub_widget.place(x=20, y=90)
        
        stats_frame.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)
    
    def create_main_content(self, parent):
        """Create main content grid with employees and approvals"""
        main_frame = ctk.CTkFrame(parent, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, pady=(0, 20))
        
        # Recent Employees (left, wider)
        employees_frame = ctk.CTkFrame(
            main_frame,
            fg_color="white",
            corner_radius=10
        )
        employees_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        emp_header = ctk.CTkFrame(employees_frame, fg_color="transparent", height=60)
        emp_header.pack(fill="x", padx=25, pady=(20, 10))
        emp_header.pack_propagate(False)
        
        emp_title = ctk.CTkLabel(
            emp_header,
            text="Recent Employees",
            font=("Arial", 18, "bold"),
            text_color="#280905"
        )
        emp_title.pack(side="left")
        
        view_all_btn = ctk.CTkButton(
            emp_header,
            text="View All →",
            font=("Arial", 13, "bold"),
            text_color="#C3110C",
            fg_color="transparent",
            hover_color="#F0F0F0",
            width=80,
            command=self.show_employees
        )
        view_all_btn.pack(side="right")
        
        # Divider
        divider = ctk.CTkFrame(employees_frame, height=2, fg_color="#F0F0F0")
        divider.pack(fill="x", padx=25, pady=(0, 10))
        
        # Table header
        self.create_employee_table(employees_frame)
        
        # Pending Approvals (right, narrower)
        approvals_frame = ctk.CTkFrame(
            main_frame,
            fg_color="white",
            corner_radius=10,
            width=400
        )
        approvals_frame.pack(side="right", fill="both", padx=(10, 0))
        approvals_frame.pack_propagate(False)
        
        app_header = ctk.CTkFrame(approvals_frame, fg_color="transparent", height=60)
        app_header.pack(fill="x", padx=25, pady=(20, 10))
        app_header.pack_propagate(False)
        
        app_title = ctk.CTkLabel(
            app_header,
            text="Pending Approvals",
            font=("Arial", 18, "bold"),
            text_color="#280905"
        )
        app_title.pack(side="left")
        
        view_all_btn2 = ctk.CTkButton(
            app_header,
            text="View All →",
            font=("Arial", 13, "bold"),
            text_color="#C3110C",
            fg_color="transparent",
            hover_color="#F0F0F0",
            width=80,
            command=self.show_leave_management
        )
        view_all_btn2.pack(side="right")
        
        # Divider
        divider2 = ctk.CTkFrame(approvals_frame, height=2, fg_color="#F0F0F0")
        divider2.pack(fill="x", padx=25, pady=(0, 10))
        
        # Approval items
        self.create_approval_items(approvals_frame)
    
    def create_employee_table(self, parent):
        """Create employee table"""
        # Table container
        table_frame = ctk.CTkFrame(parent, fg_color="#FAFAFA", corner_radius=0)
        table_frame.pack(fill="both", expand=True, padx=25, pady=(0, 20))
        
        # Header
        header_frame = ctk.CTkFrame(table_frame, fg_color="#FAFAFA", height=40)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        
        headers = [("Employee Name", 250), ("Department", 200), ("Position", 200), ("Status", 100)]
        x_pos = 12
        
        for text, width in headers:
            label = ctk.CTkLabel(
                header_frame,
                text=text,
                font=("Arial", 13, "bold"),
                text_color="#666666",
                width=width,
                anchor="w"
            )
            label.place(x=x_pos, y=10)
            x_pos += width
        
        # Get employees
        employees = get_all_employees()
        
        if employees:
            for i, emp in enumerate(employees[:5]):
                self.create_employee_row(table_frame, emp, i)
    
    def create_employee_row(self, parent, emp, index):
        """Create a single employee row"""
        row = ctk.CTkFrame(
            parent,
            fg_color="white" if index % 2 == 0 else "#FAFAFA",
            height=50
        )
        row.pack(fill="x")
        row.pack_propagate(False)
        
        # Divider
        if index > 0:
            div = ctk.CTkFrame(row, height=1, fg_color="#F0F0F0")
            div.pack(fill="x")
        
        name = f"{emp['FirstName']} {emp['LastName']}"
        dept = emp['DepartmentName'] or "N/A"
        position = emp['Position']
        
        # Name
        name_label = ctk.CTkLabel(
            row,
            text=name,
            font=("Arial", 14),
            text_color="#333333",
            width=250,
            anchor="w"
        )
        name_label.place(x=12, y=15)
        
        # Department
        dept_label = ctk.CTkLabel(
            row,
            text=dept,
            font=("Arial", 14),
            text_color="#333333",
            width=200,
            anchor="w"
        )
        dept_label.place(x=262, y=15)
        
        # Position
        pos_label = ctk.CTkLabel(
            row,
            text=position,
            font=("Arial", 14),
            text_color="#333333",
            width=200,
            anchor="w"
        )
        pos_label.place(x=462, y=15)
        
        # Status badge
        status_badge = ctk.CTkFrame(
            row,
            fg_color="#D4EDDA",
            corner_radius=12,
            height=24
        )
        status_badge.place(x=662, y=13)
        
        status_label = ctk.CTkLabel(
            status_badge,
            text="Active",
            font=("Arial", 11, "bold"),
            text_color="#155724",
            padx=12
        )
        status_label.pack()
    
    def create_approval_items(self, parent):
        """Create pending approval items"""
        approvals = get_all_pending_approvals()
        
        if approvals:
            for approval in approvals[:3]:
                self.create_approval_card(parent, approval)
        else:
            no_data = ctk.CTkLabel(
                parent,
                text="No pending approvals",
                font=("Arial", 14),
                text_color="#999999"
            )
            no_data.pack(pady=40)
    
    def create_approval_card(self, parent, approval):
        """Create a single approval card"""
        card = ctk.CTkFrame(
            parent,
            fg_color="#FAFAFA",
            corner_radius=5,
            height=120
        )
        card.pack(fill="x", padx=25, pady=(0, 12))
        card.pack_propagate(False)
        
        # Color bar
        bar = ctk.CTkFrame(card, width=3, height=120, fg_color="#C3110C", corner_radius=0)
        bar.place(x=0, y=0)
        
        # Name and time
        name_label = ctk.CTkLabel(
            card,
            text=approval['EmployeeName'],
            font=("Arial", 14, "bold"),
            text_color="#280905"
        )
        name_label.place(x=15, y=15)
        
        time_label = ctk.CTkLabel(
            card,
            text="2 hours ago",
            font=("Arial", 12),
            text_color="#666666"
        )
        time_label.place(x=280, y=17)
        
        # Leave details
        leave_text = f"{approval['LeaveType']} Leave: {approval['Start_date'].strftime('%b %d')}-{approval['End_date'].strftime('%d, %Y')}"
        details_label = ctk.CTkLabel(
            card,
            text=leave_text,
            font=("Arial", 13),
            text_color="#666666"
        )
        details_label.place(x=15, y=45)
        
        # Action buttons
        button_frame = ctk.CTkFrame(card, fg_color="transparent")
        button_frame.place(x=15, y=75)
        
        approve_btn = ctk.CTkButton(
            button_frame,
            text="✓ Approve",
            width=165,
            height=32,
            fg_color="#28A745",
            hover_color="#218838",
            font=("Arial", 12, "bold"),
            text_color="white",
            corner_radius=4,
            command=lambda: self.approve_leave(approval['LeaveID'])
        )
        approve_btn.pack(side="left", padx=(0, 8))
        
        reject_btn = ctk.CTkButton(
            button_frame,
            text="✗ Reject",
            width=165,
            height=32,
            fg_color="#DC3545",
            hover_color="#C82333",
            font=("Arial", 12, "bold"),
            text_color="white",
            corner_radius=4,
            command=lambda: self.reject_leave(approval['LeaveID'])
        )
        reject_btn.pack(side="left")
    
    def create_bottom_section(self, parent):
        """Create bottom section with department and payroll info"""
        bottom_frame = ctk.CTkFrame(parent, fg_color="transparent")
        bottom_frame.pack(fill="x")
        
        # Department Overview (left)
        dept_frame = ctk.CTkFrame(
            bottom_frame,
            fg_color="white",
            corner_radius=10
        )
        dept_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        dept_title = ctk.CTkLabel(
            dept_frame,
            text="Department Overview",
            font=("Arial", 18, "bold"),
            text_color="#280905"
        )
        dept_title.pack(anchor="w", padx=25, pady=(20, 15))
        
        divider = ctk.CTkFrame(dept_frame, height=2, fg_color="#F0F0F0")
        divider.pack(fill="x", padx=25, pady=(0, 15))
        
        self.create_department_table(dept_frame)
        
        # Recent Payroll Activity (right)
        payroll_frame = ctk.CTkFrame(
            bottom_frame,
            fg_color="white",
            corner_radius=10
        )
        payroll_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        payroll_title = ctk.CTkLabel(
            payroll_frame,
            text="Recent Payroll Activity",
            font=("Arial", 18, "bold"),
            text_color="#280905"
        )
        payroll_title.pack(anchor="w", padx=25, pady=(20, 15))
        
        divider2 = ctk.CTkFrame(payroll_frame, height=2, fg_color="#F0F0F0")
        divider2.pack(fill="x", padx=25, pady=(0, 15))
        
        self.create_payroll_activity(payroll_frame)
    
    def create_department_table(self, parent):
        """Create department overview table"""
        depts = get_department_overview()
        
        if depts:
            for i, dept in enumerate(depts[:4]):
                row = ctk.CTkFrame(
                    parent,
                    fg_color="#FAFAFA" if i % 2 == 0 else "white",
                    height=50
                )
                row.pack(fill="x", padx=25)
                row.pack_propagate(False)
                
                name_label = ctk.CTkLabel(
                    row,
                    text=dept['DepartmentName'],
                    font=("Arial", 14),
                    text_color="#333333",
                    width=300,
                    anchor="w"
                )
                name_label.place(x=12, y=15)
                
                emp_label = ctk.CTkLabel(
                    row,
                    text=str(dept['Employees']),
                    font=("Arial", 14),
                    text_color="#333333",
                    width=100,
                    anchor="center"
                )
                emp_label.place(x=312, y=15)
                
                budget_label = ctk.CTkLabel(
                    row,
                    text=dept['Budget'],
                    font=("Arial", 14),
                    text_color="#333333",
                    width=100,
                    anchor="center"
                )
                budget_label.place(x=412, y=15)
        
        parent.pack(pady=(0, 20))
    
    def create_payroll_activity(self, parent):
        """Create payroll activity feed"""
        payrolls = get_recent_payroll_activity()
        
        if payrolls:
            for payroll in payrolls[:3]:
                card = ctk.CTkFrame(
                    parent,
                    fg_color="#FAFAFA",
                    corner_radius=5,
                    height=70
                )
                card.pack(fill="x", padx=25, pady=(0, 12))
                card.pack_propagate(False)
                
                bar = ctk.CTkFrame(card, width=3, height=70, fg_color="#C3110C", corner_radius=0)
                bar.place(x=0, y=0)
                
                title = ctk.CTkLabel(
                    card,
                    text=f"{payroll['PayPeriod']} Payroll",
                    font=("Arial", 14, "bold"),
                    text_color="#280905"
                )
                title.place(x=15, y=12)
                
                details = ctk.CTkLabel(
                    card,
                    text=f"Total: ${payroll['TotalAmount']:,.2f} | {payroll['EmployeeCount']} Employees",
                    font=("Arial", 13),
                    text_color="#666666"
                )
                details.place(x=15, y=38)
                
                badge = ctk.CTkFrame(
                    card,
                    fg_color="#D4EDDA",
                    corner_radius=12,
                    height=24
                )
                badge.place(x=430, y=23)
                
                badge_label = ctk.CTkLabel(
                    badge,
                    text="Processed",
                    font=("Arial", 11, "bold"),
                    text_color="#155724",
                    padx=12
                )
                badge_label.pack()
        
        parent.pack(pady=(0, 20))
    
    # Action methods
    def approve_leave(self, leave_id):
        """Approve a leave request"""
        success, message = approve_leave_request(leave_id, self.user_id)
        if success:
            messagebox.showinfo("Success", message)
            self.controller.show_admin_dashboard()  # Refresh
        else:
            messagebox.showerror("Error", message)
    
    def reject_leave(self, leave_id):
        """Reject a leave request"""
        result = messagebox.askyesno(
            "Confirm Rejection",
            "Are you sure you want to reject this leave request?"
        )
        if result:
            success, message = reject_leave_request(leave_id, self.user_id)
            if success:
                messagebox.showinfo("Success", message)
                self.controller.show_admin_dashboard()  # Refresh
            else:
                messagebox.showerror("Error", message)
    
    def add_employee(self):
        """Navigate to employees screen where a new employee can be added."""
        self.controller.show_employees_screen()
    
    # Navigation methods
    def show_dashboard(self):
        """Refresh dashboard"""
        self.controller.show_admin_dashboard()
    
    def show_employees(self):
        """Navigate to employee management screen"""
        self.controller.show_employees_screen()
    
    def show_payroll(self):
        """Navigate to admin payroll management screen"""
        self.controller.show_admin_payroll_screen()
    
    def show_leave_management(self):
        """Navigate to leave management screen"""
        self.controller.show_leave_management_screen()
    
    def show_reports(self):
        """Navigate to admin reports screen"""
        self.controller.show_admin_reports_screen()
    
    def show_settings(self):
        """Navigate to settings screen"""
        self.controller.show_settings_screen()
    
    def logout(self):
        """Logout user"""
        result = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?"
        )
        if result:
            self.controller.logout()