"""
Employee Dashboard Screen
Matches Figma design with navigation bar and dashboard content
"""

import customtkinter as ctk
from tkinter import messagebox
from functions import (
    get_user_details, get_current_month_salary, get_employee_hours_worked,
    get_user_leave_balance, get_pending_leave_count, get_user_payroll_history,
    get_user_leave_requests
)


class EmployeeDashboardScreen(ctk.CTkFrame):
    """Employee dashboard with stats, quick actions, and recent activity"""
    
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
        """Create top navigation bar"""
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
        
        # Navigation buttons
        nav_buttons = [
            ("Dashboard", self.show_dashboard),
            ("Payroll", self.show_payroll),
            ("Leave Requests", self.show_leave_requests),
            ("Reports", self.show_reports),
            ("Profile", self.show_profile)
        ]
        
        x_pos = 100
        for text, command in nav_buttons:
            btn = ctk.CTkButton(
                navbar,
                text=text,
                width=120,
                height=35,
                fg_color="transparent" if text != "Dashboard" else "#FFFFFF" ,
                hover_color="#FFFFFF",
                font=("Arial", 15),
                text_color="white" if text != "Dashboard" else "black",
                corner_radius=5,
                command=command
            )
            btn.place(x=x_pos, y=17)
            x_pos += 140
        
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
        
        initials = f"{self.user['FirstName'][0]}{self.user['LastName'][0]}"
        avatar_label = ctk.CTkLabel(
            avatar,
            text=initials,
            font=("Arial", 14, "bold"),
            text_color="white"
        )
        avatar_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # User name and role
        user_info = ctk.CTkFrame(user_frame, fg_color="transparent")
        user_info.pack(side="left", padx=(0, 20))
        
        name_label = ctk.CTkLabel(
            user_info,
            text=f"{self.user['FirstName']} {self.user['LastName']}",
            font=("Arial", 14, "bold"),
            text_color="white"
        )
        name_label.pack(anchor="w")
        
        role_label = ctk.CTkLabel(
            user_info,
            text="Employee",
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
        """Create main dashboard content"""
        # Scrollable container
        container = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent"
        )
        container.pack(fill="both", expand=True, padx=30, pady=20)
        
        # Welcome section
        welcome_frame = ctk.CTkFrame(
            container,
            fg_color="white",
            corner_radius=10,
            height=100
        )
        welcome_frame.pack(fill="x", pady=(0, 20))
        welcome_frame.pack_propagate(False)
        
        welcome_title = ctk.CTkLabel(
            welcome_frame,
            text=f"Welcome Back, {self.user['FirstName']}! 👋",
            font=("Arial", 28, "bold"),
            text_color="#280905"
        )
        welcome_title.place(x=30, y=25)
        
        welcome_subtitle = ctk.CTkLabel(
            welcome_frame,
            text="Here's what's happening with your account today",
            font=("Arial", 15),
            text_color="#666666"
        )
        welcome_subtitle.place(x=30, y=60)
        
        # Stats cards
        self.create_stats_cards(container)
        
        # Quick actions
        self.create_quick_actions(container)
        
        # Recent activity
        self.create_recent_activity(container)
    
    def create_stats_cards(self, parent):
        """Create statistics cards"""
        stats_frame = ctk.CTkFrame(parent, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 20))
        
        # Get data
        salary_data = get_current_month_salary(self.user_id)
        hours = get_employee_hours_worked(self.user_id)
        leave_balance = get_user_leave_balance(self.user_id)
        pending_count = get_pending_leave_count(self.user_id)
        
        salary = f"${int(salary_data['NetPay']):,}" if salary_data else "$0"
        last_payment = salary_data['PayDate'].strftime('%b %d, %Y') if salary_data else "N/A"
        total_leave = sum(leave_balance.values())
        
        stats = [
            ("Current Month Salary", salary, f"Last payment: {last_payment}", "#C3110C"),
            ("Hours Worked (MTD)", str(int(hours)), f"{160 - int(hours)} hours remaining", "#E6501B"),
            ("Leave Balance", str(total_leave), "Days available", "#740A03"),
            ("Pending Requests", str(pending_count), "Awaiting approval", "#280905")
        ]
        
        for i, (label, value, subtext, color) in enumerate(stats):
            card = ctk.CTkFrame(
                stats_frame,
                fg_color="white",
                corner_radius=10,
                width=330,
                height=120
            )
            card.grid(row=0, column=i, padx=10, sticky="ew")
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
            label_widget.place(x=25, y=20)
            
            value_widget = ctk.CTkLabel(
                card,
                text=value,
                font=("Arial", 32, "bold"),
                text_color="#280905"
            )
            value_widget.place(x=25, y=45)
            
            sub_widget = ctk.CTkLabel(
                card,
                text=subtext,
                font=("Arial", 12),
                text_color="#666666"
            )
            sub_widget.place(x=25, y=90)
        
        stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
    
    def create_quick_actions(self, parent):
        """Create quick action buttons"""
        actions_frame = ctk.CTkFrame(
            parent,
            fg_color="white",
            corner_radius=10,
            height=130
        )
        actions_frame.pack(fill="x", pady=(0, 20))
        actions_frame.pack_propagate(False)
        
        title = ctk.CTkLabel(
            actions_frame,
            text="Quick Actions",
            font=("Arial", 20, "bold"),
            text_color="#280905"
        )
        title.place(x=25, y=20)
        
        # Action buttons
        actions = [
            ("📝 Request Leave", self.show_leave_requests),
            ("💰 View Payslip", self.show_payroll),
            #("⏰ Clock In/Out", self.clock_action),
            ("📊 My Reports", self.show_reports)
        ]
        
        x_pos = 25
        for text, command in actions:
            btn = ctk.CTkButton(
                actions_frame,
                text=text,
                width=330,
                height=50,
                fg_color="#C3110C",
                hover_color="#E6501B",
                font=("Arial", 14, "bold"),
                text_color="white",
                corner_radius=8,
                command=command
            )
            btn.place(x=x_pos, y=65)
            x_pos += 350
    
    def create_recent_activity(self, parent):
        """Create recent activity section"""
        activity_frame = ctk.CTkFrame(parent, fg_color="transparent")
        activity_frame.pack(fill="both", expand=True)
        
        # Recent Payroll (left side)
        payroll_frame = ctk.CTkFrame(
            activity_frame,
            fg_color="white",
            corner_radius=10
        )
        payroll_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        payroll_title = ctk.CTkLabel(
            payroll_frame,
            text="Recent Payroll",
            font=("Arial", 18, "bold"),
            text_color="#280905"
        )
        payroll_title.pack(anchor="w", padx=25, pady=(20, 15))
        
        # Divider
        divider = ctk.CTkFrame(payroll_frame, height=2, fg_color="#F0F0F0")
        divider.pack(fill="x", padx=25, pady=(0, 15))
        
        # Get payroll history
        payroll_history = get_user_payroll_history(self.user_id, limit=3)
        
        if payroll_history:
            for record in payroll_history:
                self.create_payroll_item(payroll_frame, record)
        else:
            no_data = ctk.CTkLabel(
                payroll_frame,
                text="No payroll records found",
                font=("Arial", 14),
                text_color="#999999"
            )
            no_data.pack(pady=20)
        
        # Leave Requests (right side)
        leave_frame = ctk.CTkFrame(
            activity_frame,
            fg_color="white",
            corner_radius=10,
            width=400
        )
        leave_frame.pack(side="right", fill="both", padx=(10, 0))
        leave_frame.pack_propagate(False)
        
        leave_title = ctk.CTkLabel(
            leave_frame,
            text="Leave Requests",
            font=("Arial", 18, "bold"),
            text_color="#280905"
        )
        leave_title.pack(anchor="w", padx=25, pady=(20, 15))
        
        # Divider
        divider2 = ctk.CTkFrame(leave_frame, height=2, fg_color="#F0F0F0")
        divider2.pack(fill="x", padx=25, pady=(0, 15))
        
        # Get leave requests
        leave_requests = get_user_leave_requests(self.user_id, limit=2)
        
        if leave_requests:
            for request in leave_requests:
                self.create_leave_item(leave_frame, request)
        else:
            no_data = ctk.CTkLabel(
                leave_frame,
                text="No leave requests found",
                font=("Arial", 14),
                text_color="#999999"
            )
            no_data.pack(pady=20)
    
    def create_payroll_item(self, parent, record):
        """Create a single payroll item"""
        item_frame = ctk.CTkFrame(
            parent,
            fg_color="#FAFAFA",
            corner_radius=5,
            height=100
        )
        item_frame.pack(fill="x", padx=25, pady=(0, 12))
        item_frame.pack_propagate(False)
        
        # Color bar
        bar = ctk.CTkFrame(item_frame, width=3, height=100, fg_color="#C3110C", corner_radius=0)
        bar.place(x=0, y=0)
        
        # Date
        date_label = ctk.CTkLabel(
            item_frame,
            text=record['PayDate'].strftime('%B %d, %Y'),
            font=("Arial", 12),
            text_color="#666666"
        )
        date_label.place(x=15, y=15)
        
        # Title
        title_label = ctk.CTkLabel(
            item_frame,
            text=f"Monthly Salary - {record['PayPeriod']}",
            font=("Arial", 14, "bold"),
            text_color="#280905"
        )
        title_label.place(x=15, y=35)
        
        # Amount
        amount_label = ctk.CTkLabel(
            item_frame,
            text=f"${record['NetPay']:,.2f}",
            font=("Arial", 18, "bold"),
            text_color="#C3110C"
        )
        amount_label.place(x=15, y=60)
        
        # Status badge
        status_badge = ctk.CTkFrame(
            item_frame,
            fg_color="#D4EDDA",
            corner_radius=12,
            height=24
        )
        status_badge.place(x=250, y=60)
        
        status_label = ctk.CTkLabel(
            status_badge,
            text="Paid",
            font=("Arial", 11, "bold"),
            text_color="#155724",
            padx=12
        )
        status_label.pack()
    
    def create_leave_item(self, parent, request):
        """Create a single leave item"""
        item_frame = ctk.CTkFrame(
            parent,
            fg_color="#FAFAFA",
            corner_radius=5,
            height=90
        )
        item_frame.pack(fill="x", padx=25, pady=(0, 12))
        item_frame.pack_propagate(False)
        
        # Color bar
        bar = ctk.CTkFrame(item_frame, width=3, height=90, fg_color="#C3110C", corner_radius=0)
        bar.place(x=0, y=0)
        
        # Date range
        date_range = f"{request['Start_date'].strftime('%b %d')}-{request['End_date'].strftime('%d, %Y')}"
        date_label = ctk.CTkLabel(
            item_frame,
            text=date_range,
            font=("Arial", 12),
            text_color="#666666"
        )
        date_label.place(x=15, y=15)
        
        # Leave type
        type_label = ctk.CTkLabel(
            item_frame,
            text=request['LeaveType'] + " Leave",
            font=("Arial", 14, "bold"),
            text_color="#280905"
        )
        type_label.place(x=15, y=40)
        
        # Status badge
        status_colors = {
            'Pending': ('#FFF3CD', '#856404'),
            'Approved': ('#D4EDDA', '#155724'),
            'Denied': ('#F8D7DA', '#721C24')
        }
        
        bg_color, text_color = status_colors.get(request['Status'], ('#F0F0F0', '#666666'))
        
        status_badge = ctk.CTkFrame(
            item_frame,
            fg_color=bg_color,
            corner_radius=12,
            height=24
        )
        status_badge.place(x=15, y=60)
        
        status_label = ctk.CTkLabel(
            status_badge,
            text=request['Status'],
            font=("Arial", 11, "bold"),
            text_color=text_color,
            padx=12
        )
        status_label.pack()
    
    # Navigation methods
    def show_dashboard(self):
        """Refresh dashboard"""
        self.controller.show_employee_dashboard()
    
    def show_payroll(self):
        """Navigate to payroll screen"""
        self.controller.show_payroll_screen()
    
    def show_leave_requests(self):
        """Navigate to leave requests screen"""
        self.controller.show_leave_request_screen()
    
    def show_reports(self):
        """Navigate to employee reports screen"""
        self.controller.show_employee_reports_screen()
    
    def show_profile(self):
        """Navigate to profile screen"""
        self.controller.show_profile_screen()
    
    def clock_action(self):
        """Clock in/out action (placeholder)"""
        messagebox.showinfo("Clock In/Out", "Clock In/Out feature coming soon!\n\nThis would allow you to:\n- Clock in at start of shift\n- Clock out at end of shift\n- Track break times\n- View attendance history")
    
    def logout(self):
        """Logout user"""
        result = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?"
        )
        if result:
            self.controller.logout()