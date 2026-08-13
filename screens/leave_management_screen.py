"""
Leave Management Screen (ADMIN ONLY)
Comprehensive leave approval and management system
"""

import os
import platform, subprocess
import customtkinter as ctk
from tkinter import messagebox
from functions import (
    get_all_pending_approvals, approve_leave_request, reject_leave_request,
    get_pending_approvals_count, bulk_approve_leaves, bulk_reject_leaves,
    get_leaves_filtered, get_leave_details, get_all_leave_report,
)
from report_generator import generate_excel_report, generate_pdf_report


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


class LeaveManagementScreen(ctk.CTkFrame):
    """Leave management screen for administrators"""
    
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="#F5F5F5")
        self.controller = controller
        self.pack(fill="both", expand=True)
        
        self.user = self.controller.current_user
        self.user_id = self.controller.current_user_id
        
        self.create_navbar()
        self.create_leave_content()
    
    def create_navbar(self):
        """Create top navigation bar"""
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
            ("Leave Management", self.show_leave_management),
            ("Reports", lambda: self.controller.show_admin_reports_screen())
           # ("Settings", lambda: self.controller.show_settings_screen())
        ]
        
        x_pos = 100
        for text, command in nav_buttons:
            btn = ctk.CTkButton(
                navbar, text=text, width=140, height=35,
                fg_color="transparent" if text != "Leave Management" else "#FFFFFF",
                hover_color="#FFFFFF", font=("Arial", 15),
                text_color="white" if text != "Leave Management" else "black", corner_radius=5, command=command
            )
            btn.place(x=x_pos, y=17)
            x_pos += 160
        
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
    
    def create_leave_content(self):
        """Create leave management content"""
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
        
        title = ctk.CTkLabel(header, text="Leave Management", font=("Arial", 26, "bold"), text_color="#280905")
        title.place(x=30, y=20)
        
        subtitle = ctk.CTkLabel(header, text="Approve and manage employee leave requests", font=("Arial", 15), text_color="#666666")
        subtitle.place(x=30, y=55)
        
        # Quick stats
        pending = get_pending_approvals_count()
        stats_label = ctk.CTkLabel(
            header, text=f"📋 {pending} Pending Approvals",
            font=("Arial", 16, "bold"), text_color="#C3110C"
        )
        stats_label.place(x=1180, y=35)
        
        # Stats cards
        self.create_stats_cards(container)
        
        # Filters
        self.create_filters(container)
        
        # Pending approvals
        self.create_pending_approvals(container)
        
        # All leave requests
        self.create_all_requests(container)
    
    def create_stats_cards(self, parent):
        """Create leave statistics cards"""
        stats_frame = ctk.CTkFrame(parent, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 20))
        
        stats = [
            ("Pending Approvals", "15", "Requires action", "#FFC107"),
            ("Approved This Month", "42", "March 2026", "#28A745"),
            ("Rejected", "8", "This month", "#DC3545"),
            ("Total Requests", "65", "March 2026", "#C3110C")
        ]
        
        for i, (label, value, subtext, color) in enumerate(stats):
            card = ctk.CTkFrame(stats_frame, fg_color="white", corner_radius=10, width=345, height=110)
            card.grid(row=0, column=i, padx=8, sticky="ew")
            card.pack_propagate(False)
            
            bar = ctk.CTkFrame(card, width=4, height=110, fg_color=color, corner_radius=0)
            bar.place(x=0, y=0)
            
            label_widget = ctk.CTkLabel(card, text=label, font=("Arial", 13), text_color="#666666")
            label_widget.place(x=20, y=18)
            
            value_widget = ctk.CTkLabel(card, text=value, font=("Arial", 32, "bold"), text_color=color)
            value_widget.place(x=20, y=40)
            
            sub_widget = ctk.CTkLabel(card, text=subtext, font=("Arial", 12), text_color="#666666")
            sub_widget.place(x=20, y=80)
        
        stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
    
    def create_filters(self, parent):
        """Create filter section"""
        filter_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10, height=80)
        filter_frame.pack(fill="x", pady=(0, 20))
        filter_frame.pack_propagate(False)
        
        # Status filter
        status_label = ctk.CTkLabel(filter_frame, text="Status:", font=("Arial", 14, "bold"), text_color="#280905")
        status_label.place(x=30, y=25)
        
        self.status_filter = ctk.CTkComboBox(
            filter_frame, width=180, height=40,
            values=["All Requests", "Pending", "Approved", "Denied"],
            font=("Arial", 14), state="readonly",
            fg_color="white", button_color="#C3110C"
        )
        self.status_filter.set("Pending")
        self.status_filter.place(x=100, y=20)
        
        # Leave type filter
        type_label = ctk.CTkLabel(filter_frame, text="Type:", font=("Arial", 14, "bold"), text_color="#280905")
        type_label.place(x=310, y=25)
        
        self.type_filter = ctk.CTkComboBox(
            filter_frame, width=180, height=40,
            values=["All Types", "Vacation", "Sick", "Personal", "FMLA", "Bereavement"],
            font=("Arial", 14), state="readonly",
            fg_color="white", button_color="#C3110C"
        )
        self.type_filter.set("All Types")
        self.type_filter.place(x=370, y=20)
        
        # Date range
        date_label = ctk.CTkLabel(filter_frame, text="Date Range:", font=("Arial", 14, "bold"), text_color="#280905")
        date_label.place(x=580, y=25)
        
        self.date_filter = ctk.CTkComboBox(
            filter_frame, width=180, height=40,
            values=["All Time", "This Week", "This Month", "This Quarter", "This Year"],
            font=("Arial", 14), state="readonly",
            fg_color="white", button_color="#C3110C"
        )
        self.date_filter.set("This Month")
        self.date_filter.place(x=690, y=20)
        
        # Apply filters button
        apply_btn = ctk.CTkButton(
            filter_frame, text="🔍 Apply Filters", width=140, height=40,
            fg_color="#C3110C", hover_color="#E6501B",
            font=("Arial", 14, "bold"), text_color="white",
            corner_radius=6, command=self.apply_filters
        )
        apply_btn.place(x=900, y=20)
        
        # Bulk approve/reject
        bulk_approve_btn = ctk.CTkButton(
            filter_frame, text="✓ Approve All", width=140, height=40,
            fg_color="#28A745", hover_color="#218838",
            font=("Arial", 14, "bold"), text_color="white",
            corner_radius=6, command=self.bulk_approve
        )
        bulk_approve_btn.place(x=1060, y=20)
        
        bulk_reject_btn = ctk.CTkButton(
            filter_frame, text="✗ Reject All", width=140, height=40,
            fg_color="#DC3545", hover_color="#C82333",
            font=("Arial", 14, "bold"), text_color="white",
            corner_radius=6, command=self.bulk_reject
        )
        bulk_reject_btn.place(x=1220, y=20)
    
    def create_pending_approvals(self, parent):
        """Create pending approvals section"""
        pending_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        pending_frame.pack(fill="x", pady=(0, 20))
        
        header = ctk.CTkFrame(pending_frame, fg_color="transparent", height=60)
        header.pack(fill="x", padx=25, pady=(20, 0))
        header.pack_propagate(False)
        
        title = ctk.CTkLabel(header, text="Pending Approvals", font=("Arial", 20, "bold"), text_color="#280905")
        title.pack(side="left")
        
        count_label = ctk.CTkLabel(header, text="Showing high priority requests", font=("Arial", 14), text_color="#666666")
        count_label.pack(side="right")
        
        divider = ctk.CTkFrame(pending_frame, height=2, fg_color="#F0F0F0")
        divider.pack(fill="x", padx=25, pady=(10, 15))
        
        # Get pending approvals
        approvals = get_all_pending_approvals()
        
        if approvals:
            for approval in approvals[:10]:
                self.create_approval_card(pending_frame, approval)
        else:
            no_data = ctk.CTkLabel(pending_frame, text="No pending approvals", font=("Arial", 16), text_color="#999999")
            no_data.pack(pady=40)
    
    def create_approval_card(self, parent, approval):
        """Create approval card"""
        card = ctk.CTkFrame(parent, fg_color="#FAFAFA", corner_radius=8, height=140)
        card.pack(fill="x", padx=25, pady=(0, 15))
        card.pack_propagate(False)
        
        bar = ctk.CTkFrame(card, width=4, height=140, fg_color="#C3110C", corner_radius=0)
        bar.place(x=0, y=0)
        
        # Employee name
        name_label = ctk.CTkLabel(card, text=approval['EmployeeName'], font=("Arial", 16, "bold"), text_color="#280905")
        name_label.place(x=20, y=15)
        
        # Request date
        date_label = ctk.CTkLabel(
            card, 
            text=f"Requested on {approval['CreatedAt'].strftime('%B %d, %Y at %I:%M %p')}",
            font=("Arial", 12), text_color="#666666"
        )
        date_label.place(x=20, y=43)
        
        # Leave details
        leave_info = f"{approval['LeaveType']} Leave • {approval['Start_date'].strftime('%b %d')} - {approval['End_date'].strftime('%b %d, %Y')} • {approval['TotalDays']} days"
        leave_label = ctk.CTkLabel(card, text=leave_info, font=("Arial", 14), text_color="#333333")
        leave_label.place(x=20, y=70)
        
        # Priority badge (if urgent)
        if approval['TotalDays'] > 5:
            priority_badge = ctk.CTkFrame(card, fg_color="#FFC107", corner_radius=12, height=24)
            priority_badge.place(x=1100, y=18)
            
            priority_label = ctk.CTkLabel(priority_badge, text="⚠ High Priority", font=("Arial", 11, "bold"), text_color="#856404", padx=12)
            priority_label.pack()
        
        # Action buttons
        action_frame = ctk.CTkFrame(card, fg_color="transparent")
        action_frame.place(x=20, y=95)
        
        approve_btn = ctk.CTkButton(
            action_frame, text="✓ Approve", width=180, height=35,
            fg_color="#28A745", hover_color="#218838",
            font=("Arial", 13, "bold"), text_color="white",
            corner_radius=5, command=lambda: self.approve_leave(approval['LeaveID'])
        )
        approve_btn.pack(side="left", padx=(0, 10))
        
        reject_btn = ctk.CTkButton(
            action_frame, text="✗ Reject", width=180, height=35,
            fg_color="#DC3545", hover_color="#C82333",
            font=("Arial", 13, "bold"), text_color="white",
            corner_radius=5, command=lambda: self.reject_leave(approval['LeaveID'])
        )
        reject_btn.pack(side="left", padx=(0, 10))
        
        details_btn = ctk.CTkButton(
            action_frame, text="👁 View Details", width=180, height=35,
            fg_color="transparent", hover_color="#F0F0F0",
            border_width=2, border_color="#C3110C",
            font=("Arial", 13, "bold"), text_color="#C3110C",
            corner_radius=5, command=lambda: self.view_details(approval['LeaveID'])
        )
        details_btn.pack(side="left")
    
    def create_all_requests(self, parent):
        """Create all requests table"""
        table_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        table_frame.pack(fill="both", expand=True)
        
        header = ctk.CTkFrame(table_frame, fg_color="transparent", height=60)
        header.pack(fill="x", padx=25, pady=(20, 0))
        header.pack_propagate(False)
        
        title = ctk.CTkLabel(header, text="All Leave Requests", font=("Arial", 20, "bold"), text_color="#280905")
        title.pack(side="left")
        
        export_btn = ctk.CTkButton(
            header, text="📥 Export Report", width=150, height=35,
            fg_color="#C3110C", hover_color="#E6501B",
            font=("Arial", 14, "bold"), text_color="white",
            corner_radius=6, command=self.export_report
        )
        export_btn.pack(side="right")
        
        divider = ctk.CTkFrame(table_frame, height=2, fg_color="#F0F0F0")
        divider.pack(fill="x", padx=25, pady=(10, 15))
        
        # Table header
        header_row = ctk.CTkFrame(table_frame, fg_color="#FAFAFA", height=50)
        header_row.pack(fill="x", padx=25)
        header_row.pack_propagate(False)
        
        headers = [
            ("Employee", 200),
            ("Leave Type", 130),
            ("Start Date", 130),
            ("End Date", 130),
            ("Days", 80),
            ("Status", 120),
            ("Actions", 180)
        ]
        
        x_pos = 15
        for text, width in headers:
            label = ctk.CTkLabel(header_row, text=text, font=("Arial", 13, "bold"), text_color="#666666", width=width, anchor="w")
            label.place(x=x_pos, y=15)
            x_pos += width
        
        # Populate with all leave data
        self._all_requests_frame = table_frame
        self._populate_all_requests(table_frame, get_leaves_filtered())
    
    # ── Populate all-requests table ────────────────────────────────────── #
    def _populate_all_requests(self, parent, records):
        for w in parent.winfo_children():
            if getattr(w, '_is_data_row', False):
                w.destroy()

        if not records:
            lbl = ctk.CTkLabel(parent, text="No records match the selected filters.",
                               font=("Arial", 14), text_color="#999999")
            lbl._is_data_row = True
            lbl.pack(pady=30)
            return

        colors_map = {
            'Pending':  ('#FFF3CD', '#856404'),
            'Approved': ('#D4EDDA', '#155724'),
            'Denied':   ('#F8D7DA', '#721C24'),
        }
        for i, r in enumerate(records):
            row = ctk.CTkFrame(parent, fg_color="white" if i % 2 == 0 else "#FAFAFA", height=52)
            row._is_data_row = True
            row.pack(fill="x", padx=25)
            row.pack_propagate(False)

            vals = [
                (r['EmployeeName'],                                        200),
                (r['LeaveType'],                                           130),
                (r['Start_date'].strftime('%b %d, %Y') if r.get('Start_date') else '', 130),
                (r['End_date'].strftime('%b %d, %Y')   if r.get('End_date')   else '', 130),
                (str(r.get('TotalDays', 1)),                               80),
            ]
            x = 15
            for val, w in vals:
                ctk.CTkLabel(row, text=val, font=("Arial", 13),
                             text_color="#333333", width=w, anchor="w").place(x=x, y=16)
                x += w

            bg, fg = colors_map.get(r['Status'], ('#F0F0F0', '#666666'))
            badge = ctk.CTkFrame(row, fg_color=bg, corner_radius=12, height=24)
            badge.place(x=x, y=14)
            ctk.CTkLabel(badge, text=r['Status'], font=("Arial", 11, "bold"),
                         text_color=fg, padx=12).pack()

            af = ctk.CTkFrame(row, fg_color="transparent")
            af.place(x=x + 122, y=10)
            ctk.CTkButton(af, text="👁 Details", width=110, height=30,
                          fg_color="transparent", hover_color="#F0F0F0",
                          border_width=2, border_color="#C3110C",
                          font=("Arial", 11, "bold"), text_color="#C3110C",
                          corner_radius=5,
                          command=lambda lid=r['LeaveID']: self.view_details(lid)).pack()

    # ── Action methods ─────────────────────────────────────────────────── #
    def approve_leave(self, leave_id):
        success, message = approve_leave_request(leave_id, self.user_id)
        if success:
            messagebox.showinfo("Success", message)
            self.controller.show_leave_management_screen()
        else:
            messagebox.showerror("Error", message)

    def reject_leave(self, leave_id):
        if messagebox.askyesno("Confirm Rejection", "Reject this leave request?"):
            success, message = reject_leave_request(leave_id, self.user_id)
            if success:
                messagebox.showinfo("Success", message)
                self.controller.show_leave_management_screen()
            else:
                messagebox.showerror("Error", message)

    def view_details(self, leave_id):
        d = get_leave_details(leave_id)
        if not d:
            messagebox.showerror("Error", "Could not load leave details.")
            return

        dlg = ctk.CTkToplevel(self)
        dlg.title(f"Leave Request #{leave_id}")
        dlg.geometry("480x500")
        dlg.resizable(False, False)
        dlg.grab_set()

        ctk.CTkLabel(dlg, text="Leave Request Details",
                     font=("Arial", 18, "bold"), text_color="#280905").pack(padx=30, pady=(20, 8), anchor="w")
        ctk.CTkFrame(dlg, height=2, fg_color="#EEEEEE").pack(fill="x", padx=30, pady=(0, 14))

        body = ctk.CTkScrollableFrame(dlg, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=30)

        fields = [
            ("Employee",    d.get('EmployeeName', 'N/A')),
            ("Department",  d.get('Department', 'N/A')),
            ("Position",    d.get('Position', 'N/A')),
            ("Email",       d.get('Email', 'N/A')),
            ("Phone",       d.get('Phone') or 'N/A'),
            ("Leave Type",  d.get('LeaveType', 'N/A')),
            ("Start Date",  d['Start_date'].strftime('%B %d, %Y') if d.get('Start_date') else 'N/A'),
            ("End Date",    d['End_date'].strftime('%B %d, %Y')   if d.get('End_date')   else 'N/A'),
            ("Total Days",  str(d.get('TotalDays', 1))),
            ("Status",      d.get('Status', 'N/A')),
            ("Requested On",d['CreatedAt'].strftime('%B %d, %Y %I:%M %p') if d.get('CreatedAt') else 'N/A'),
        ]
        for label, val in fields:
            row = ctk.CTkFrame(body, fg_color="#FAFAFA", corner_radius=6, height=56)
            row.pack(fill="x", pady=(0, 6))
            row.pack_propagate(False)
            ctk.CTkLabel(row, text=label, font=("Arial", 12, "bold"),
                         text_color="#666666").place(x=14, y=8)
            ctk.CTkLabel(row, text=val, font=("Arial", 13),
                         text_color="#280905").place(x=14, y=30)

        ctk.CTkButton(dlg, text="Close", width=100, height=34,
                      fg_color="#C3110C", hover_color="#E6501B",
                      font=("Arial", 13, "bold"), text_color="white",
                      command=dlg.destroy).pack(pady=12)

    def apply_filters(self):
        records = get_leaves_filtered(
            status=self.status_filter.get(),
            leave_type=self.type_filter.get(),
            date_range=self.date_filter.get()
        )
        if hasattr(self, '_all_requests_frame'):
            self._populate_all_requests(self._all_requests_frame, records)

    def bulk_approve(self):
        if messagebox.askyesno("Bulk Approve",
                               "Approve ALL pending leave requests?\nThis cannot be undone."):
            ok, msg = bulk_approve_leaves(self.user_id)
            if ok:
                messagebox.showinfo("Success", msg)
                self.controller.show_leave_management_screen()
            else:
                messagebox.showerror("Error", msg)

    def bulk_reject(self):
        if messagebox.askyesno("Bulk Reject",
                               "Reject ALL pending leave requests?\nThis cannot be undone."):
            ok, msg = bulk_reject_leaves(self.user_id)
            if ok:
                messagebox.showinfo("Rejected", msg)
                self.controller.show_leave_management_screen()
            else:
                messagebox.showerror("Error", msg)

    def export_report(self):
        raw = get_all_leave_report()
        if not raw:
            messagebox.showinfo("Export", "No leave records found.")
            return
        generated_by = f"{self.user['FirstName']} {self.user['LastName']}"
        headers = ["Employee", "Department", "Leave Type",
                   "Start Date", "End Date", "Days", "Status", "Requested On"]
        rows = [
            [r["Employee"], r["Department"], r["LeaveType"],
             r["Start_date"].strftime("%m/%d/%Y") if r.get("Start_date") else "",
             r["End_date"].strftime("%m/%d/%Y")   if r.get("End_date")   else "",
             str(r.get("Days", 1)), r["Status"],
             r["CreatedAt"].strftime("%m/%d/%Y")  if r.get("CreatedAt")  else ""]
            for r in raw
        ]
        path = generate_excel_report("Leave Analytics Report", generated_by, headers, rows)
        if messagebox.askyesno("Exported", f"Excel saved to:\n{path}\n\nOpen it now?"):
            _open_file(path)
    
    def show_leave_management(self):
        """Refresh leave management screen"""
        self.controller.show_leave_management_screen()
    
    def logout(self):
        """Logout"""
        result = messagebox.askyesno("Logout", "Are you sure you want to logout?")
        if result:
            self.controller.logout()