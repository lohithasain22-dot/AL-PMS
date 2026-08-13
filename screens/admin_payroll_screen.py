"""
Admin Payroll Management Screen (ADMIN ONLY)
Process and manage payroll for all employees
"""

import csv
import os
import datetime
import customtkinter as ctk
from tkinter import messagebox, filedialog
from functions import (
    get_recent_payroll_activity, get_monthly_payroll_total, get_total_employees,
    get_payroll_by_period, process_payroll_period,
    get_all_payroll_report,
)
from report_generator import generate_pdf_report, generate_excel_report

import platform, subprocess

def _open_file(path):
    try:
        if platform.system() == "Windows":
            os.startfile(path)
        elif platform.system() == "Darwin":
            subprocess.call(["open", path])
        else:
            subprocess.call(["xdg-open", path])
    except Exception:
        pass


class AdminPayrollScreen(ctk.CTkFrame):
    """Admin payroll management screen"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="#F5F5F5")
        self.controller = controller
        self.pack(fill="both", expand=True)
        
        self.user = self.controller.current_user
        self.user_id = self.controller.current_user_id
        
        self.create_navbar()
        self.create_payroll_content()
    
    def create_navbar(self):
        """Create top navigation bar"""
        navbar = ctk.CTkFrame(self, height=70, fg_color="#280905", corner_radius=0)
        navbar.pack(fill="x", side="top")
        navbar.pack_propagate(False)
        
        # Logo
        logo_frame = ctk.CTkFrame(navbar, width=50, height=50, fg_color="#C3110C", corner_radius=25)
        logo_frame.place(x=20, y=10)
        
        logo_label = ctk.CTkLabel(logo_frame, text="P", font=("Arial", 24, "bold"), text_color="white")
        logo_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Navigation
        nav_buttons = [
            ("Dashboard", lambda: self.controller.show_admin_dashboard()),
            ("Employees", lambda: self.controller.show_employees_screen()),
            ("Payroll", self.show_payroll),
            ("Leave Management", lambda: self.controller.show_leave_management_screen()),
            ("Reports", lambda: self.controller.show_admin_reports_screen())
           # ("Settings", lambda: self.controller.show_settings_screen())
        ]
        
        x_pos = 100
        for text, command in nav_buttons:
            btn = ctk.CTkButton(
                navbar, text=text, width=140, height=35,
                fg_color="transparent" if text != "Payroll" else "#FFFFFF",
                hover_color="#FFFFFF", font=("Arial", 15),
                text_color="white" if text != "Payroll" else "black", corner_radius=5, command=command
            )
            btn.place(x=x_pos, y=17)
            x_pos += 160
        
        # User info
        user_frame = ctk.CTkFrame(navbar, fg_color="transparent")
        user_frame.place(x=1640, y=15)
        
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
        
        logout_btn = ctk.CTkButton(
            navbar, text="Logout", width=80, height=35,
            fg_color="#E6501B", hover_color="#C3110C",
            font=("Arial", 14, "bold"), text_color="white",
            corner_radius=5, command=self.logout
        )
        logout_btn.place(x=1800, y=17)
    
    def create_payroll_content(self):
        """Create payroll management content"""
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
        
        title = ctk.CTkLabel(header, text="Payroll Management", font=("Arial", 26, "bold"), text_color="#280905")
        title.place(x=30, y=20)
        
        subtitle = ctk.CTkLabel(header, text="Process and manage organizational payroll", font=("Arial", 15), text_color="#666666")
        subtitle.place(x=30, y=55)
        
        # Action buttons
        process_btn = ctk.CTkButton(
            header, text="⚡ Process Payroll", width=180, height=40,
            fg_color="#28A745", hover_color="#218838",
            font=("Arial", 15, "bold"), text_color="white",
            corner_radius=6, command=self.process_payroll
        )
        process_btn.place(x=920, y=30)
        
        generate_btn = ctk.CTkButton(
            header, text="📊 Generate Report", width=180, height=40,
            fg_color="#C3110C", hover_color="#E6501B",
            font=("Arial", 15, "bold"), text_color="white",
            corner_radius=6, command=self.generate_report
        )
        generate_btn.place(x=1120, y=30)
        
        # Stats cards
        self.create_stats_cards(container)
        
        # Payroll period selector
        self.create_period_selector(container)
        
        # Recent payroll activity
        self.create_payroll_table(container)
        
        # Batch actions
        #self.create_batch_actions(container)
    
    def create_stats_cards(self, parent):
        """Create payroll statistics cards"""
        stats_frame = ctk.CTkFrame(parent, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 20))
        
        total_payroll = get_monthly_payroll_total()
        total_employees = get_total_employees()
        
        payroll_formatted = f"${total_payroll/1000000:.2f}M" if total_payroll >= 1000000 else f"${total_payroll/1000:.0f}K"
        avg_salary = f"${(total_payroll/total_employees):,.0f}" if total_employees > 0 else "$0"
        
        stats = [
            ("Total Monthly Payroll", payroll_formatted, "April 2026", "#28A745"),
            ("Total Employees", str(total_employees), "Active employees", "#C3110C"),
            ("Average Salary", avg_salary, "Per employee", "#FFC107")
           # ("Pending Processing", "12", "Awaiting approval", "#DC3545")
        ]
        
        for i, (label, value, subtext, color) in enumerate(stats):
            card = ctk.CTkFrame(stats_frame, fg_color="white", corner_radius=10, width=345, height=120)
            card.grid(row=0, column=i, padx=8, sticky="ew")
            card.pack_propagate(False)
            
            bar = ctk.CTkFrame(card, width=4, height=120, fg_color=color, corner_radius=0)
            bar.place(x=0, y=0)
            
            label_widget = ctk.CTkLabel(card, text=label, font=("Arial", 13), text_color="#666666")
            label_widget.place(x=20, y=20)
            
            value_widget = ctk.CTkLabel(card, text=value, font=("Arial", 32, "bold"), text_color=color)
            value_widget.place(x=20, y=45)
            
            sub_widget = ctk.CTkLabel(card, text=subtext, font=("Arial", 12), text_color="#666666")
            sub_widget.place(x=20, y=85)
        
        stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
    
    def create_period_selector(self, parent):
        """Create payroll period selector"""
        selector_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10, height=90)
        selector_frame.pack(fill="x", pady=(0, 20))
        selector_frame.pack_propagate(False)
        
        title = ctk.CTkLabel(selector_frame, text="Select Payroll Period", font=("Arial", 18, "bold"), text_color="#280905")
        title.place(x=30, y=25)
        
        # Month selector
        month_label = ctk.CTkLabel(selector_frame, text="Month:", font=("Arial", 14, "bold"), text_color="#666666")
        month_label.place(x=700, y=25)
        
        self.month_combo = ctk.CTkComboBox(
            selector_frame, width=150, height=40,
            values=["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
            font=("Arial", 14), state="readonly",
            fg_color="white", button_color="#C3110C"
        )
        self.month_combo.set("March")
        self.month_combo.place(x=770, y=20)
        
        # Year selector
        year_label = ctk.CTkLabel(selector_frame, text="Year:", font=("Arial", 14, "bold"), text_color="#666666")
        year_label.place(x=950, y=25)
        
        self.year_combo = ctk.CTkComboBox(
            selector_frame, width=120, height=40,
            values=["2026", "2025", "2024"],
            font=("Arial", 14), state="readonly",
            fg_color="white", button_color="#C3110C"
        )
        self.year_combo.set("2026")
        self.year_combo.place(x=1010, y=20)
        
        # Load button
        load_btn = ctk.CTkButton(
            selector_frame, text="Load Period", width=140, height=40,
            fg_color="#C3110C", hover_color="#E6501B",
            font=("Arial", 14, "bold"), text_color="white",
            corner_radius=6, command=self.load_period
        )
        load_btn.place(x=1160, y=20)
    
    def create_payroll_table(self, parent):
        """Create payroll activity table"""
        table_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        table_frame.pack(fill="both", expand=True, pady=(0, 20))
        
        header = ctk.CTkFrame(table_frame, fg_color="transparent", height=60)
        header.pack(fill="x", padx=25, pady=(20, 0))
        header.pack_propagate(False)
        
        title = ctk.CTkLabel(header, text="Payroll History", font=("Arial", 20, "bold"), text_color="#280905")
        title.pack(side="left")
        
        divider = ctk.CTkFrame(table_frame, height=2, fg_color="#F0F0F0")
        divider.pack(fill="x", padx=25, pady=(10, 15))
        
        # Table header
        header_row = ctk.CTkFrame(table_frame, fg_color="#FAFAFA", height=50)
        header_row.pack(fill="x", padx=25)
        header_row.pack_propagate(False)
        
        headers = [
            ("Period", 180),
            ("Pay Date", 150),
            ("Total Amount", 180),
            ("Employees", 120),
            ("Status", 150),
            ("Actions", 220)
        ]
        
        x_pos = 15
        for text, width in headers:
            label = ctk.CTkLabel(header_row, text=text, font=("Arial", 13, "bold"), text_color="#666666", width=width, anchor="w")
            label.place(x=x_pos, y=15)
            x_pos += width
        
        # Get payroll data
        payrolls = get_recent_payroll_activity()
        
        if payrolls:
            for i, payroll in enumerate(payrolls):
                self.create_payroll_row(table_frame, payroll, i)
        else:
            no_data = ctk.CTkLabel(table_frame, text="No payroll records found", font=("Arial", 14), text_color="#999999")
            no_data.pack(pady=30)
    
    def create_payroll_row(self, parent, payroll, index):
        """Create payroll row"""
        row = ctk.CTkFrame(parent, fg_color="white" if index % 2 == 0 else "#FAFAFA", height=70)
        row.pack(fill="x", padx=25)
        row.pack_propagate(False)
        
        if index > 0:
            div = ctk.CTkFrame(row, height=1, fg_color="#F0F0F0")
            div.pack(fill="x")
        
        # Period
        period_label = ctk.CTkLabel(row, text=payroll['PayPeriod'], font=("Arial", 14, "bold"), text_color="#280905", width=180, anchor="w")
        period_label.place(x=15, y=25)
        
        # Pay Date
        date_label = ctk.CTkLabel(row, text=payroll['PayDate'].strftime('%B %d, %Y'), font=("Arial", 13), text_color="#333333", width=150, anchor="w")
        date_label.place(x=195, y=25)
        
        # Total Amount
        amount_label = ctk.CTkLabel(row, text=f"${payroll['TotalAmount']:,.2f}", font=("Arial", 14, "bold"), text_color="#28A745", width=180, anchor="w")
        amount_label.place(x=345, y=25)
        
        # Employees
        emp_label = ctk.CTkLabel(row, text=str(payroll['EmployeeCount']), font=("Arial", 13), text_color="#333333", width=120, anchor="w")
        emp_label.place(x=525, y=25)
        
        # Status
        badge = ctk.CTkFrame(row, fg_color="#D4EDDA", corner_radius=12, height=26)
        badge.place(x=645, y=22)
        
        badge_label = ctk.CTkLabel(badge, text="Processed", font=("Arial", 11, "bold"), text_color="#155724", padx=15)
        badge_label.pack()
        
        # Actions
        action_frame = ctk.CTkFrame(row, fg_color="transparent")
        action_frame.place(x=795, y=18)
        
        view_btn = ctk.CTkButton(
            action_frame, text="View Details", width=100, height=32,
            fg_color="#C3110C", hover_color="#E6501B",
            font=("Arial", 12, "bold"), text_color="white",
            corner_radius=5, command=lambda: self.view_payroll_details(payroll['PayPeriod'])
        )
        view_btn.pack(side="left", padx=2)
        
        download_btn = ctk.CTkButton(
            action_frame, text="📥 Export", width=100, height=32,
            fg_color="transparent", hover_color="#F0F0F0",
            border_width=2, border_color="#C3110C",
            font=("Arial", 12, "bold"), text_color="#C3110C",
            corner_radius=5, command=lambda: self.export_payroll(payroll['PayPeriod'])
        )
        download_btn.pack(side="left", padx=2)
    
    def create_batch_actions(self, parent):
        """Create batch action section"""
        batch_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10, height=120)
        batch_frame.pack(fill="x")
        batch_frame.pack_propagate(False)
        
        title = ctk.CTkLabel(batch_frame, text="Batch Actions", font=("Arial", 20, "bold"), text_color="#280905")
        title.place(x=30, y=20)
        
        subtitle = ctk.CTkLabel(batch_frame, text="Perform actions on multiple payroll records", font=("Arial", 14), text_color="#666666")
        subtitle.place(x=30, y=52)
        
        # Batch buttons
        approve_btn = ctk.CTkButton(
            batch_frame, text="✓ Approve All", width=180, height=40,
            fg_color="#28A745", hover_color="#218838",
            font=("Arial", 14, "bold"), text_color="white",
            corner_radius=6, command=self.approve_all
        )
        approve_btn.place(x=700, y=40)
        
        recalc_btn = ctk.CTkButton(
            batch_frame, text="🔄 Recalculate", width=180, height=40,
            fg_color="#FFC107", hover_color="#E0A800",
            font=("Arial", 14, "bold"), text_color="white",
            corner_radius=6, command=self.recalculate_all
        )
        recalc_btn.place(x=900, y=40)
        
        export_btn = ctk.CTkButton(
            batch_frame, text="📥 Export All", width=180, height=40,
            fg_color="#C3110C", hover_color="#E6501B",
            font=("Arial", 14, "bold"), text_color="white",
            corner_radius=6, command=self.export_all
        )
        export_btn.place(x=1100, y=40)
    
    # ── Action methods ─────────────────────────────────────────────────── #
    def process_payroll(self):
        dlg = ctk.CTkToplevel(self)
        dlg.title("Process New Payroll")
        dlg.geometry("550x500")
        dlg.resizable(False, False)
        dlg.grab_set()

        ctk.CTkLabel(dlg, text="Process Payroll",
                     font=("Arial", 18, "bold"), text_color="#280905").pack(padx=30, pady=(20, 10), anchor="w")
        ctk.CTkFrame(dlg, height=2, fg_color="#EEEEEE").pack(fill="x", padx=30, pady=(0, 15))

        ctk.CTkLabel(dlg, text="Pay Period Label *", font=("Arial", 13, "bold"),
                     text_color="#280905").pack(anchor="w", padx=30, pady=(0, 4))
        period_entry = ctk.CTkEntry(dlg, height=36, border_width=2, border_color="#DDDDDD",
                                    fg_color="white", text_color="#333333",
                                    placeholder_text="e.g. April 2026", font=("Arial", 13))
        period_entry.pack(fill="x", padx=30, pady=(0, 14))

        ctk.CTkLabel(dlg, text="Pay Date *", font=("Arial", 13, "bold"),
                     text_color="#280905").pack(anchor="w", padx=30, pady=(0, 4))
        from screens.date_picker import DatePickerEntry
        date_picker = DatePickerEntry(dlg, label_text="", entry_width=390)
        date_picker.pack(fill="x", padx=30, pady=(0, 14))

        ctk.CTkLabel(dlg, text="Hours Worked per Employee", font=("Arial", 13, "bold"),
                     text_color="#280905").pack(anchor="w", padx=30, pady=(0, 4))
        hours_entry = ctk.CTkEntry(dlg, height=36, border_width=2, border_color="#DDDDDD",
                                   fg_color="white", text_color="#333333",
                                   placeholder_text="160", font=("Arial", 13))
        hours_entry.insert(0, "160")
        hours_entry.pack(fill="x", padx=30, pady=(0, 16))

        def run():
            period = period_entry.get().strip()
            pay_date = date_picker.get_date()
            try:
                hours = float(hours_entry.get().strip() or "160")
            except ValueError:
                messagebox.showerror("Validation", "Hours must be a number.", parent=dlg)
                return
            if not period:
                messagebox.showerror("Validation", "Please enter a pay period label.", parent=dlg)
                return
            if not pay_date:
                messagebox.showerror("Validation", "Please select a pay date.", parent=dlg)
                return
            if not messagebox.askyesno("Confirm",
                                       f"Process payroll for period '{period}'?\n"
                                       "Records will be created for all active employees.",
                                       parent=dlg):
                return
            ok, msg = process_payroll_period(period, pay_date, hours)
            if ok:
                messagebox.showinfo("Success", msg, parent=dlg)
                dlg.destroy()
                self.controller.show_admin_payroll_screen()
            else:
                messagebox.showerror("Error", msg, parent=dlg)

        ctk.CTkButton(dlg, text="Process Payroll", height=40,
                      fg_color="#28A745", hover_color="#218838",
                      font=("Arial", 15, "bold"), text_color="white",
                      corner_radius=6, command=run).pack(fill="x", padx=30, pady=(0, 16))

    def generate_report(self):
        raw = get_all_payroll_report()
        if not raw:
            messagebox.showinfo("Report", "No payroll data found.")
            return
        generated_by = f"{self.user['FirstName']} {self.user['LastName']}"
        headers = ["Employee", "Department", "Pay Period", "Pay Date",
                   "Hours", "Gross Pay", "Deductions", "Net Pay"]
        rows = [
            [r["Employee"], r["Department"], r["PayPeriod"],
             r["PayDate"].strftime("%m/%d/%Y") if r["PayDate"] else "",
             str(r["HoursWorked"] or 0),
             f"${r['GrossPay']:,.2f}" if r["GrossPay"] else "$0.00",
             f"${r['Deductions']:,.2f}" if r["Deductions"] else "$0.00",
             f"${r['NetPay']:,.2f}" if r["NetPay"] else "$0.00"]
            for r in raw
        ]
        path = generate_pdf_report("Payroll Summary Report", generated_by, headers, rows)
        if messagebox.askyesno("Report Generated",
                               f"PDF saved to:\n{path}\n\nOpen it now?"):
            _open_file(path)

    def load_period(self):
        month = self.month_combo.get()
        year  = self.year_combo.get()
        records = get_payroll_by_period(month, year)
        if not records:
            messagebox.showinfo("No Data", f"No payroll records found for {month} {year}.")
            return
        # Show summary popup
        total = sum(float(r.get('GrossPay') or 0) for r in records)
        messagebox.showinfo("Period Loaded",
                            f"Period: {month} {year}\n"
                            f"Records: {len(records)}\n"
                            f"Total Gross: ${total:,.2f}\n\n"
                            "Use 'Generate Report' to export details.")

    def view_payroll_details(self, period):
        raw = get_all_payroll_report()
        period_rows = [r for r in raw if r.get('PayPeriod') == period]
        if not period_rows:
            messagebox.showinfo("No Data", f"No breakdown found for period: {period}")
            return
        dlg = ctk.CTkToplevel(self)
        dlg.title(f"Payroll Details — {period}")
        dlg.geometry("600x500")
        dlg.grab_set()

        ctk.CTkLabel(dlg, text=f"Period: {period}",
                     font=("Arial", 18, "bold"), text_color="#280905").pack(padx=30, pady=(20, 10), anchor="w")

        body = ctk.CTkScrollableFrame(dlg, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=30)

        for r in period_rows:
            card = ctk.CTkFrame(body, fg_color="#FAFAFA", corner_radius=6, height=62)
            card.pack(fill="x", pady=(0, 6))
            card.pack_propagate(False)
            ctk.CTkLabel(card, text=r["Employee"],
                         font=("Arial", 13, "bold"), text_color="#280905").place(x=12, y=8)
            gross = f"Gross: ${float(r['GrossPay'] or 0):,.2f}"
            ded   = f"  Ded: ${float(r['Deductions'] or 0):,.2f}"
            net   = f"  Net: ${float(r['NetPay'] or 0):,.2f}"
            ctk.CTkLabel(card, text=gross + ded + net,
                         font=("Arial", 12), text_color="#555555").place(x=12, y=35)

        ctk.CTkButton(dlg, text="Close", width=100, height=34,
                      fg_color="#C3110C", hover_color="#E6501B",
                      font=("Arial", 13, "bold"), text_color="white",
                      command=dlg.destroy).pack(pady=12)

    def export_payroll(self, period):
        raw = get_all_payroll_report()
        rows = [r for r in raw if r.get('PayPeriod') == period]
        if not rows:
            messagebox.showinfo("Export", f"No data for period: {period}")
            return
        generated_by = f"{self.user['FirstName']} {self.user['LastName']}"
        headers = ["Employee", "Department", "Pay Period", "Pay Date",
                   "Hours", "Gross Pay", "Deductions", "Net Pay"]
        data = [
            [r["Employee"], r["Department"], r["PayPeriod"],
             r["PayDate"].strftime("%m/%d/%Y") if r["PayDate"] else "",
             str(r["HoursWorked"] or 0),
             f"${float(r['GrossPay'] or 0):,.2f}",
             f"${float(r['Deductions'] or 0):,.2f}",
             f"${float(r['NetPay'] or 0):,.2f}"]
            for r in rows
        ]
        path = generate_excel_report(f"Payroll — {period}", generated_by, headers, data)
        if messagebox.askyesno("Exported", f"Excel saved to:\n{path}\n\nOpen it now?"):
            _open_file(path)

    def approve_all(self):
        messagebox.showinfo("Approve All",
                            "All displayed payroll records are already in 'Processed' status.\n"
                            "Use 'Process Payroll' to run a new pay period.")

    def recalculate_all(self):
        messagebox.showinfo("Recalculate",
                            "To recalculate a pay period, use 'Process Payroll' and enter the same period name.\n"
                            "Existing records will be supplemented with updated values.")

    def export_all(self):
        raw = get_all_payroll_report()
        if not raw:
            messagebox.showinfo("Export", "No payroll records found.")
            return
        os.makedirs("reports", exist_ok=True)
        default = os.path.join("reports",
                               f"payroll_all_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV files", "*.csv")],
            initialfile=default, title="Save CSV"
        )
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Employee", "Department", "Pay Period", "Pay Date",
                             "Hours", "Gross Pay", "Deductions", "Net Pay"])
            for r in raw:
                writer.writerow([
                    r["Employee"], r["Department"], r["PayPeriod"],
                    r["PayDate"].strftime("%Y-%m-%d") if r["PayDate"] else "",
                    r["HoursWorked"] or 0,
                    r["GrossPay"] or 0, r["Deductions"] or 0, r["NetPay"] or 0
                ])
        messagebox.showinfo("Export Complete", f"Exported {len(raw)} records to:\n{path}")
    
    def show_payroll(self):
        """Refresh payroll screen"""
        self.controller.show_admin_payroll_screen()
    
    def logout(self):
        """Logout"""
        result = messagebox.askyesno("Logout", "Are you sure you want to logout?")
        if result:
            self.controller.logout()