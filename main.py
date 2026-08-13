"""
Payroll Management System - Main Application Entry Point
Author: Group 5
Date: March 2026
"""

import customtkinter as ctk
from screens.login_screen import LoginScreen
import os
import sys

# Set the appearance mode and color theme
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class PayrollManagementApp(ctk.CTk):
    """Main application class that manages all screens"""
    
    def __init__(self):
        super().__init__()
        
        # Window configuration
        self.title("Payroll Management System")
        self.geometry("1440x900")
        
        # Center the window on screen
        self.center_window(1440, 900)
        
        # Minimum size to keep UI usable; user can resize larger
        self.minsize(1100, 700)
        self.resizable(True, True)
        
        # Store current user information
        self.current_user = None
        self.current_user_id = None
        self.current_user_role = None
        
        # Create main container
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True)
        
        # Initialize with login screen
        self.show_login_screen()
    
    def center_window(self, width, height):
        """Center the window on the screen"""
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        self.geometry(f"{width}x{height}+{x}+{y}")
    
    def clear_screen(self):
        """Clear all widgets from the main container"""
        for widget in self.main_container.winfo_children():
            widget.destroy()
    
    def show_login_screen(self):
        """Display the login screen"""
        self.clear_screen()
        LoginScreen(self.main_container, self)
    
    def show_signup_screen(self):
        """Display the signup screen"""
        from screens.signup_screen import SignupScreen
        self.clear_screen()
        SignupScreen(self.main_container, self)
    
    def show_forgot_password_screen(self):
        """Display the forgot password screen"""
        from screens.forgot_password_screen import ForgotPasswordScreen
        self.clear_screen()
        ForgotPasswordScreen(self.main_container, self)
    
    def show_employee_dashboard(self):
        """Display the employee dashboard"""
        from screens.employee_dashboard_screen import EmployeeDashboardScreen
        self.clear_screen()
        EmployeeDashboardScreen(self.main_container, self)
    
    def show_admin_dashboard(self):
        """Display the admin dashboard"""
        from screens.admin_dashboard_screen import AdminDashboardScreen
        self.clear_screen()
        AdminDashboardScreen(self.main_container, self)
    
    def show_leave_request_screen(self):
        """Display the leave request screen"""
        from screens.leave_request_screen import LeaveRequestScreen
        self.clear_screen()
        LeaveRequestScreen(self.main_container, self)
    
    def show_payroll_screen(self):
        """Display the payroll screen"""
        from screens.payroll_screen import PayrollScreen
        self.clear_screen()
        PayrollScreen(self.main_container, self)
    
    def show_employees_screen(self):
        """Display the employees management screen (Admin only)"""
        from screens.employees_screen import EmployeesScreen
        self.clear_screen()
        EmployeesScreen(self.main_container, self)
    
    def show_admin_payroll_screen(self):
        """Display the admin payroll management screen"""
        from screens.admin_payroll_screen import AdminPayrollScreen
        self.clear_screen()
        AdminPayrollScreen(self.main_container, self)
    
    def show_leave_management_screen(self):
        """Display the leave management screen (Admin only)"""
        from screens.leave_management_screen import LeaveManagementScreen
        self.clear_screen()
        LeaveManagementScreen(self.main_container, self)
    
    def show_admin_reports_screen(self):
        """Display the admin reports screen"""
        from screens.admin_reports_screen import AdminReportsScreen
        self.clear_screen()
        AdminReportsScreen(self.main_container, self)
    
    def show_employee_reports_screen(self):
        """Display the employee reports screen"""
        from screens.employee_reports_screen import EmployeeReportsScreen
        self.clear_screen()
        EmployeeReportsScreen(self.main_container, self)
    
    def show_profile_screen(self):
        """Display the profile screen (Employee only)"""
        from screens.profile_screen import ProfileScreen
        self.clear_screen()
        ProfileScreen(self.main_container, self)
    
    def show_settings_screen(self):
        """Display the settings screen (Admin only)"""
        from screens.settings_screen import SettingsScreen
        self.clear_screen()
        SettingsScreen(self.main_container, self)
    
    def set_current_user(self, user_id, user_data, role):
        """Store current logged-in user information"""
        self.current_user_id = user_id
        self.current_user = user_data
        self.current_user_role = role
    
    def logout(self):
        """Logout current user and return to login screen"""
        self.current_user = None
        self.current_user_id = None
        self.current_user_role = None
        self.show_login_screen()
    
    def on_closing(self):
        """Handle window close event"""
        self.destroy()


def check_dependencies():
    """Check if all required dependencies are installed"""
    required_modules = ['customtkinter', 'mysql.connector', 'PIL']
    missing_modules = []
    
    for module in required_modules:
        try:
            if module == 'mysql.connector':
                import mysql.connector
            elif module == 'PIL':
                from PIL import Image
            else:
                __import__(module)
        except ImportError:
            missing_modules.append(module)
    
    if missing_modules:
        print("ERROR: Missing required modules:")
        for module in missing_modules:
            print(f"  - {module}")
        print("\nPlease install missing modules using:")
        print("pip install customtkinter mysql-connector-python pillow")
        sys.exit(1)


def check_directories():
    """Create required directories if they don't exist"""
    directories = ['screens', 'static', 'static/images', 'static/icons', 'reports']
    
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"Created directory: {directory}")


def main():
    """Main entry point of the application"""
    print("=" * 60)
    print("Payroll Management System - Starting Application")
    print("=" * 60)
    
    # Check dependencies
    print("Checking dependencies...")
    check_dependencies()
    print("✓ All dependencies installed")
    
    # Check directories
    print("Checking directory structure...")
    check_directories()
    print("✓ Directory structure ready")
    
    # Start the application
    print("Launching application...")
    print("=" * 60)
    
    app = PayrollManagementApp()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()


if __name__ == "__main__":
    main()