"""
Payroll Screen (EMPLOYEE ONLY)
Matches Figma design with filters, history table, and payslip details
"""

import os
import subprocess
import customtkinter as ctk
from tkinter import messagebox
from functions import (
    get_user_payroll_history, get_user_ytd_summary, get_payroll_details
)

# ─── PDF generation helper ────────────────────────────────────────────────────

def generate_payslip_pdf(record, user, output_path):
    """
    Generate a single payslip PDF for *record* and save it to *output_path*.
    Uses only reportlab – no extra deps.
    """
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
    )
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT

    # ── colours ──────────────────────────────────────────────────────────────
    DARK_RED   = colors.HexColor("#280905")
    MED_RED    = colors.HexColor("#C3110C")
    LIGHT_RED  = colors.HexColor("#E6501B")
    GREEN      = colors.HexColor("#28A745")
    RED_BADGE  = colors.HexColor("#DC3545")
    LIGHT_GRAY = colors.HexColor("#F5F5F5")
    MID_GRAY   = colors.HexColor("#666666")
    WHITE      = colors.white

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=20*mm, leftMargin=20*mm,
        topMargin=15*mm,   bottomMargin=15*mm
    )
    W = A4[0] - 40*mm          # usable width
    story = []
    styles = getSampleStyleSheet()

    # ── helper styles ─────────────────────────────────────────────────────────
    def S(name, **kw):
        return ParagraphStyle(name, parent=styles["Normal"], **kw)

    hdr_title   = S("ht",  fontSize=22, textColor=WHITE,   alignment=TA_LEFT,  leading=28, fontName="Helvetica-Bold")
    hdr_sub     = S("hs",  fontSize=11, textColor=WHITE,   alignment=TA_LEFT,  leading=16)
    hdr_right   = S("hr",  fontSize=11, textColor=WHITE,   alignment=TA_RIGHT, leading=16)
    sec_head    = S("sh",  fontSize=13, textColor=DARK_RED, fontName="Helvetica-Bold", spaceAfter=4)
    tbl_label   = S("tl",  fontSize=10, textColor=MID_GRAY)
    tbl_value   = S("tv",  fontSize=10, textColor=colors.black, fontName="Helvetica-Bold")
    footer_note = S("fn",  fontSize=8,  textColor=MID_GRAY,  alignment=TA_CENTER)

    # ── derive values ─────────────────────────────────────────────────────────
    first  = user.get("FirstName", "")
    last   = user.get("LastName",  "")
    full   = f"{first} {last}"

    gross   = float(record.get("GrossPay",   0) or 0)
    deduct  = float(record.get("Deductions", 0) or 0)
    net     = float(record.get("NetPay",     0) or 0)
    period  = record.get("PayPeriod", "N/A")

    pay_date = record.get("PayDate", "")
    if hasattr(pay_date, "strftime"):
        pay_date_str = pay_date.strftime("%B %d, %Y")
    else:
        pay_date_str = str(pay_date)

    payroll_id = record.get("PayrollID", "N/A")
    hours      = record.get("HoursWorked", 160) or 160

    # ── HEADER BANNER ─────────────────────────────────────────────────────────
    header_data = [[
        Paragraph(f"<b>PAYSLIP</b>", hdr_title),
        Paragraph(f"Pay Period: <b>{period}</b><br/>Pay Date: <b>{pay_date_str}</b>", hdr_right)
    ]]
    header_tbl = Table(header_data, colWidths=[W*0.55, W*0.45])
    header_tbl.setStyle(TableStyle([
        ("BACKGROUND",  (0, 0), (-1, -1), DARK_RED),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",  (0, 0), (-1, -1), 14),
        ("BOTTOMPADDING",(0,0), (-1, -1), 14),
        ("LEFTPADDING", (0, 0), (0, -1), 16),
        ("RIGHTPADDING",(-1,0), (-1,-1), 16),
        ("ROUNDEDCORNERS", [6]),
    ]))
    story.append(header_tbl)
    story.append(Spacer(1, 10))

    # ── EMPLOYEE INFO ROW ─────────────────────────────────────────────────────
    emp_style = ParagraphStyle("emp", fontSize=10, leading=15)
    emp_data = [[
        Paragraph(f"<b>Employee Name:</b> {full}", emp_style),
        Paragraph(f"<b>Employee ID:</b> {user.get('UserID', 'N/A')}", emp_style),
        Paragraph(f"<b>Position:</b> {user.get('Position', 'N/A')}", emp_style),
    ],[
        Paragraph(f"<b>Department:</b> {user.get('DepartmentName', 'N/A')}", emp_style),
        Paragraph(f"<b>Hours Worked:</b> {hours}", emp_style),
        Paragraph(f"<b>Payroll ID:</b> #{payroll_id}", emp_style),
    ]]
    emp_tbl = Table(emp_data, colWidths=[W/3]*3)
    emp_tbl.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, -1), LIGHT_GRAY),
        ("TOPPADDING",   (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 8),
        ("LEFTPADDING",  (0, 0), (-1, -1), 10),
        ("ROUNDEDCORNERS", [4]),
        ("GRID",         (0, 0), (-1, -1), 0.3, colors.HexColor("#DDDDDD")),
    ]))
    story.append(emp_tbl)
    story.append(Spacer(1, 14))

    # ── EARNINGS  &  DEDUCTIONS side by side ──────────────────────────────────
    # Earnings breakdown (proportional estimates from gross)
    # Using realistic ratios consistent with the DB sample data comments
    overtime   = round(gross * 0.086, 2)     # ~8.6%
    bonus      = round(gross * 0.048, 2)     # ~4.8%
    basic      = round(gross - overtime - bonus, 2)

    earn_rows = [
        [Paragraph("<b>Earnings</b>", ParagraphStyle("eh", fontSize=11, textColor=WHITE, fontName="Helvetica-Bold")),
         Paragraph("<b>Amount</b>",   ParagraphStyle("ea", fontSize=11, textColor=WHITE, fontName="Helvetica-Bold", alignment=TA_RIGHT))],
        [Paragraph("Basic Salary",  tbl_label), Paragraph(f"${basic:,.2f}",   tbl_value)],
        [Paragraph("Overtime Pay",  tbl_label), Paragraph(f"${overtime:,.2f}", tbl_value)],
        [Paragraph("Bonus/Incentives", tbl_label), Paragraph(f"${bonus:,.2f}", tbl_value)],
        [Paragraph("<b>Total Earnings</b>", ParagraphStyle("te", fontSize=10, fontName="Helvetica-Bold", textColor=WHITE)),
         Paragraph(f"<b>${gross:,.2f}</b>", ParagraphStyle("tea", fontSize=10, fontName="Helvetica-Bold", textColor=WHITE, alignment=TA_RIGHT))],
    ]
    earn_tbl = Table(earn_rows, colWidths=[W*0.48*0.65, W*0.48*0.35])
    earn_tbl.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0),  MED_RED),
        ("BACKGROUND",   (0, 1), (-1, -2), colors.white),
        ("BACKGROUND",   (0, -1),(-1, -1), GREEN),
        ("TOPPADDING",   (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 7),
        ("LEFTPADDING",  (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (-1,0), (-1, -1), 10),
        ("LINEBELOW",    (0, 0), (-1, -2), 0.3, colors.HexColor("#EEEEEE")),
        ("ALIGN",        (-1, 0),(-1, -1), "RIGHT"),
        ("ROUNDEDCORNERS", [4]),
        ("BOX",          (0, 0), (-1, -1), 0.5, colors.HexColor("#DDDDDD")),
    ]))

    # Deductions breakdown
    fed_tax   = round(deduct * 0.60, 2)
    state_tax = round(deduct * 0.20, 2)
    soc_sec   = round(deduct * 0.124, 2)
    medicare  = round(deduct * 0.058, 2)
    health    = round(deduct - fed_tax - state_tax - soc_sec - medicare, 2)

    ded_rows = [
        [Paragraph("<b>Deductions</b>", ParagraphStyle("dh", fontSize=11, textColor=WHITE, fontName="Helvetica-Bold")),
         Paragraph("<b>Amount</b>",     ParagraphStyle("da", fontSize=11, textColor=WHITE, fontName="Helvetica-Bold", alignment=TA_RIGHT))],
        [Paragraph("Federal Tax",      tbl_label), Paragraph(f"${fed_tax:,.2f}",   tbl_value)],
        [Paragraph("State Tax",        tbl_label), Paragraph(f"${state_tax:,.2f}", tbl_value)],
        [Paragraph("Social Security",  tbl_label), Paragraph(f"${soc_sec:,.2f}",   tbl_value)],
        [Paragraph("Medicare",         tbl_label), Paragraph(f"${medicare:,.2f}",  tbl_value)],
        [Paragraph("Health Insurance", tbl_label), Paragraph(f"${health:,.2f}",    tbl_value)],
        [Paragraph("<b>Total Deductions</b>", ParagraphStyle("td", fontSize=10, fontName="Helvetica-Bold", textColor=WHITE)),
         Paragraph(f"<b>${deduct:,.2f}</b>", ParagraphStyle("tda", fontSize=10, fontName="Helvetica-Bold", textColor=WHITE, alignment=TA_RIGHT))],
    ]
    ded_tbl = Table(ded_rows, colWidths=[W*0.48*0.65, W*0.48*0.35])
    ded_tbl.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, 0),  MED_RED),
        ("BACKGROUND",   (0, 1), (-1, -2), colors.white),
        ("BACKGROUND",   (0, -1),(-1, -1), RED_BADGE),
        ("TOPPADDING",   (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 7),
        ("LEFTPADDING",  (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (-1,0), (-1, -1), 10),
        ("LINEBELOW",    (0, 0), (-1, -2), 0.3, colors.HexColor("#EEEEEE")),
        ("ALIGN",        (-1, 0),(-1, -1), "RIGHT"),
        ("ROUNDEDCORNERS", [4]),
        ("BOX",          (0, 0), (-1, -1), 0.5, colors.HexColor("#DDDDDD")),
    ]))

    # Place side by side
    side_data = [[earn_tbl, Spacer(W*0.04, 1), ded_tbl]]
    side_tbl  = Table(side_data, colWidths=[W*0.48, W*0.04, W*0.48])
    side_tbl.setStyle(TableStyle([("VALIGN", (0,0), (-1,-1), "TOP")]))
    story.append(side_tbl)
    story.append(Spacer(1, 14))

    # ── NET PAY BANNER ────────────────────────────────────────────────────────
    net_style_l = ParagraphStyle("nl", fontSize=14, textColor=WHITE, fontName="Helvetica-Bold")
    net_style_r = ParagraphStyle("nr", fontSize=20, textColor=WHITE, fontName="Helvetica-Bold", alignment=TA_RIGHT)
    net_data = [[
        Paragraph("NET PAY (Take Home)", net_style_l),
        Paragraph(f"${net:,.2f}", net_style_r)
    ]]
    net_tbl = Table(net_data, colWidths=[W*0.5, W*0.5])
    net_tbl.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, -1), MED_RED),
        ("TOPPADDING",   (0, 0), (-1, -1), 16),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 16),
        ("LEFTPADDING",  (0, 0), (0, -1),  16),
        ("RIGHTPADDING", (-1,0), (-1,-1),  16),
        ("VALIGN",       (0, 0), (-1, -1), "MIDDLE"),
        ("ROUNDEDCORNERS", [6]),
    ]))
    story.append(net_tbl)
    story.append(Spacer(1, 16))

    # ── FOOTER ────────────────────────────────────────────────────────────────
    story.append(HRFlowable(width=W, thickness=0.5, color=colors.HexColor("#DDDDDD")))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "This payslip is computer-generated and does not require a signature. "
        "For queries, contact HR at hr@company.com",
        footer_note
    ))

    doc.build(story)


def open_pdf(path):
    """Open a PDF with the system default viewer."""
    try:
        if os.name == "nt":
            os.startfile(path)
        elif os.uname().sysname == "Darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])
    except Exception:
        pass


# ─── Main screen ─────────────────────────────────────────────────────────────

class PayrollScreen(ctk.CTkFrame):
    """Payroll screen for employees to view their pay history and details"""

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
        self.create_payroll_content()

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
            ("Dashboard", lambda: self.controller.show_employee_dashboard()),
            ("Payroll", lambda: self.controller.show_payroll_screen()),
            ("Leave Requests", lambda: self.controller.show_leave_request_screen()),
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
                fg_color="transparent" if text != "Payroll" else "#FFFFFF",
                hover_color="#FFFFFF",
                font=("Arial", 15),
                text_color="white" if text != "Payroll" else "black",
                corner_radius=5,
                command=command
            )
            btn.place(x=x_pos, y=17)
            x_pos += 140

        # User info (right side)
        user_frame = ctk.CTkFrame(navbar, fg_color="transparent")
        user_frame.place(x=1640, y=15)

        # User avatar
        avatar = ctk.CTkFrame(user_frame, width=40, height=40, fg_color="#C3110C", corner_radius=20)
        avatar.pack(side="left", padx=(0, 12))

        initials = f"{self.user['FirstName'][0]}{self.user['LastName'][0]}"
        avatar_label = ctk.CTkLabel(avatar, text=initials, font=("Arial", 14, "bold"), text_color="white")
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

    def create_payroll_content(self):
        """Create payroll content"""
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

        # Header (no filters)
        self.create_header(container)

        # YTD Summary cards
        self.create_ytd_summary(container)

        # Payroll history table
        self.create_payroll_history(container)

        # Payslip details
        self.create_payslip_details(container)

    def create_header(self, parent):
        """Create header with title only (filters removed)"""
        header = ctk.CTkFrame(parent, fg_color="white", corner_radius=10, height=90)
        header.pack(fill="x", pady=(0, 20))
        header.pack_propagate(False)

        title = ctk.CTkLabel(
            header,
            text="My Payroll",
            font=("Arial", 26, "bold"),
            text_color="#280905"
        )
        title.place(x=30, y=30)

    def create_ytd_summary(self, parent):
        """Create YTD summary cards"""
        summary_frame = ctk.CTkFrame(parent, fg_color="transparent")
        summary_frame.pack(fill="x", pady=(0, 20))

        # Get YTD data
        ytd = get_user_ytd_summary(self.user_id)

        if ytd:
            gross = f"${ytd['YTDGross']:,.0f}" if ytd['YTDGross'] else "$0"
            deductions = f"${ytd['YTDDeductions']:,.0f}" if ytd['YTDDeductions'] else "$0"
            net = f"${ytd['YTDNet']:,.0f}" if ytd['YTDNet'] else "$0"
        else:
            gross = deductions = net = "$0"

        # Get current month
        payroll_history = get_user_payroll_history(self.user_id, limit=1)
        current_month = f"${payroll_history[0]['NetPay']:,.2f}" if payroll_history else "$0"
        current_month_date = payroll_history[0]['PayPeriod'] if payroll_history else "N/A"

        cards = [
            ("YTD Gross Pay", gross, "January - March 2026", "#28A745"),
            ("YTD Deductions", deductions, "Total withheld", "#DC3545"),
            ("YTD Net Pay", net, "Take home amount", "#C3110C"),
            ("Current Month", current_month, current_month_date, "#280905")
        ]

        for i, (label, value, subtext, color) in enumerate(cards):
            card = ctk.CTkFrame(
                summary_frame,
                fg_color="white",
                corner_radius=10,
                width=345,
                height=110
            )
            card.grid(row=0, column=i, padx=8, sticky="ew")
            card.pack_propagate(False)

            # Color bar
            bar = ctk.CTkFrame(card, width=4, height=110, fg_color=color, corner_radius=0)
            bar.place(x=0, y=0)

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
                font=("Arial", 28, "bold"),
                text_color=color
            )
            value_widget.place(x=20, y=45)

            sub_widget = ctk.CTkLabel(
                card,
                text=subtext,
                font=("Arial", 12),
                text_color="#666666"
            )
            sub_widget.place(x=20, y=82)

        summary_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

    def create_payroll_history(self, parent):
        """Create payroll history table"""
        history_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        history_frame.pack(fill="x", pady=(0, 20))

        # Header
        header = ctk.CTkFrame(history_frame, fg_color="transparent", height=60)
        header.pack(fill="x", padx=25, pady=(20, 0))
        header.pack_propagate(False)

        title = ctk.CTkLabel(
            header,
            text="Payroll History",
            font=("Arial", 20, "bold"),
            text_color="#280905"
        )
        title.pack(side="left")

        download_btn = ctk.CTkButton(
            header,
            text="📥 Download All",
            width=140,
            height=35,
            fg_color="#C3110C",
            hover_color="#E6501B",
            font=("Arial", 14, "bold"),
            text_color="white",
            corner_radius=6,
            command=self.download_all
        )
        download_btn.pack(side="right")

        divider = ctk.CTkFrame(history_frame, height=2, fg_color="#F0F0F0")
        divider.pack(fill="x", padx=25, pady=(10, 15))

        # Table header
        table_header = ctk.CTkFrame(history_frame, fg_color="#FAFAFA", height=50)
        table_header.pack(fill="x", padx=25)
        table_header.pack_propagate(False)

        headers = [
            ("Pay Period", 180),
            ("Pay Date", 150),
            ("Gross Pay", 140),
            ("Deductions", 140),
            ("Net Pay", 140),
            ("Status", 100),
            ("Action", 150)
        ]

        x_pos = 15
        for text, width in headers:
            label = ctk.CTkLabel(
                table_header,
                text=text,
                font=("Arial", 13, "bold"),
                text_color="#666666",
                width=width,
                anchor="w"
            )
            label.place(x=x_pos, y=15)
            x_pos += width

        # Get payroll history
        payroll_records = get_user_payroll_history(self.user_id, limit=5)

        if payroll_records:
            for i, record in enumerate(payroll_records):
                self.create_payroll_row(history_frame, record, i)
        else:
            no_data = ctk.CTkLabel(
                history_frame,
                text="No payroll records found",
                font=("Arial", 14),
                text_color="#999999"
            )
            no_data.pack(pady=30)

        history_frame.pack(pady=(0, 20), padx=0)

    def create_payroll_row(self, parent, record, index):
        """Create a single payroll row"""
        row = ctk.CTkFrame(
            parent,
            fg_color="white" if index % 2 == 0 else "#FAFAFA",
            height=60
        )
        row.pack(fill="x", padx=25)
        row.pack_propagate(False)

        # Divider
        if index > 0:
            div = ctk.CTkFrame(row, height=1, fg_color="#F0F0F0")
            div.pack(fill="x")

        # Pay Period
        period_label = ctk.CTkLabel(
            row,
            text=record['PayPeriod'],
            font=("Arial", 14),
            text_color="#333333",
            width=180,
            anchor="w"
        )
        period_label.place(x=15, y=20)

        # Pay Date
        date_label = ctk.CTkLabel(
            row,
            text=record['PayDate'].strftime('%B %d, %Y'),
            font=("Arial", 14),
            text_color="#333333",
            width=150,
            anchor="w"
        )
        date_label.place(x=195, y=20)

        # Gross Pay (green)
        gross_label = ctk.CTkLabel(
            row,
            text=f"${record['GrossPay']:,.2f}",
            font=("Arial", 14, "bold"),
            text_color="#28A745",
            width=140,
            anchor="w"
        )
        gross_label.place(x=345, y=20)

        # Deductions (red)
        deduct_label = ctk.CTkLabel(
            row,
            text=f"-${record['Deductions']:,.2f}",
            font=("Arial", 14, "bold"),
            text_color="#DC3545",
            width=140,
            anchor="w"
        )
        deduct_label.place(x=485, y=20)

        # Net Pay (bold red)
        net_label = ctk.CTkLabel(
            row,
            text=f"${record['NetPay']:,.2f}",
            font=("Arial", 14, "bold"),
            text_color="#C3110C",
            width=140,
            anchor="w"
        )
        net_label.place(x=625, y=20)

        # Status badge
        badge = ctk.CTkFrame(
            row,
            fg_color="#D4EDDA",
            corner_radius=12,
            height=26
        )
        badge.place(x=765, y=17)

        badge_label = ctk.CTkLabel(
            badge,
            text="Paid",
            font=("Arial", 11, "bold"),
            text_color="#155724",
            padx=15
        )
        badge_label.pack()

        # View Details button
        details_btn = ctk.CTkButton(
            row,
            text="View Details",
            width=130,
            height=30,
            fg_color="transparent",
            hover_color="#F0F0F0",
            border_width=2,
            border_color="#C3110C",
            font=("Arial", 12, "bold"),
            text_color="#C3110C",
            corner_radius=5,
            command=lambda r=record: self.view_payslip_details(r)
        )
        details_btn.place(x=880, y=15)

    def create_payslip_details(self, parent):
        """Create detailed payslip breakdown"""
        details_frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=10)
        details_frame.pack(fill="both", expand=True)

        # Header
        header_frame = ctk.CTkFrame(details_frame, fg_color="transparent", height=60)
        header_frame.pack(fill="x", padx=25, pady=(20, 0))
        header_frame.pack_propagate(False)

        title = ctk.CTkLabel(
            header_frame,
            text="Payslip Details",
            font=("Arial", 20, "bold"),
            text_color="#280905"
        )
        title.pack(side="left")

        subtitle = ctk.CTkLabel(
            header_frame,
            text="Pay Period: March 1-31, 2026 | Pay Date: March 15, 2026",
            font=("Arial", 14),
            text_color="#666666"
        )
        subtitle.pack(side="right")

        divider = ctk.CTkFrame(details_frame, height=2, fg_color="#F0F0F0")
        divider.pack(fill="x", padx=25, pady=(10, 20))

        # Two-column layout
        columns_frame = ctk.CTkFrame(details_frame, fg_color="transparent")
        columns_frame.pack(fill="both", expand=True, padx=25, pady=(0, 25))

        # Earnings (left)
        earnings_frame = ctk.CTkFrame(columns_frame, fg_color="transparent")
        earnings_frame.pack(side="left", fill="both", expand=True, padx=(0, 15))

        earn_title = ctk.CTkLabel(
            earnings_frame,
            text="Earnings",
            font=("Arial", 18, "bold"),
            text_color="#280905"
        )
        earn_title.pack(anchor="w", pady=(0, 15))

        earnings = [
            ("Basic Salary", 4500.00),
            ("Overtime Pay", 450.00),
            ("Bonus/Incentives", 250.00)
        ]

        for item, amount in earnings:
            item_frame = ctk.CTkFrame(earnings_frame, fg_color="#FAFAFA", corner_radius=5, height=50)
            item_frame.pack(fill="x", pady=(0, 8))
            item_frame.pack_propagate(False)

            item_label = ctk.CTkLabel(
                item_frame,
                text=item,
                font=("Arial", 14),
                text_color="#333333"
            )
            item_label.place(x=15, y=15)

            amount_label = ctk.CTkLabel(
                item_frame,
                text=f"${amount:,.2f}",
                font=("Arial", 14, "bold"),
                text_color="#333333"
            )
            amount_label.place(x=550, y=15)

        # Total earnings
        total_earn = ctk.CTkFrame(earnings_frame, fg_color="#28A745", corner_radius=5, height=60)
        total_earn.pack(fill="x", pady=(10, 0))
        total_earn.pack_propagate(False)

        total_label = ctk.CTkLabel(
            total_earn,
            text="Total Earnings",
            font=("Arial", 16, "bold"),
            text_color="white"
        )
        total_label.place(x=15, y=18)

        total_amount = ctk.CTkLabel(
            total_earn,
            text="$5,200.00",
            font=("Arial", 20, "bold"),
            text_color="white"
        )
        total_amount.place(x=520, y=15)

        # Deductions (right)
        deductions_frame = ctk.CTkFrame(columns_frame, fg_color="transparent")
        deductions_frame.pack(side="right", fill="both", expand=True, padx=(15, 0))

        deduct_title = ctk.CTkLabel(
            deductions_frame,
            text="Deductions",
            font=("Arial", 18, "bold"),
            text_color="#280905"
        )
        deduct_title.pack(anchor="w", pady=(0, 15))

        deductions = [
            ("Federal Tax", 780.00),
            ("State Tax", 260.00),
            ("Social Security", 161.20),
            ("Medicare", 75.40),
            ("Health Insurance", 23.40)
        ]

        for item, amount in deductions:
            item_frame = ctk.CTkFrame(deductions_frame, fg_color="#FAFAFA", corner_radius=5, height=50)
            item_frame.pack(fill="x", pady=(0, 8))
            item_frame.pack_propagate(False)

            item_label = ctk.CTkLabel(
                item_frame,
                text=item,
                font=("Arial", 14),
                text_color="#333333"
            )
            item_label.place(x=15, y=15)

            amount_label = ctk.CTkLabel(
                item_frame,
                text=f"${amount:,.2f}",
                font=("Arial", 14, "bold"),
                text_color="#333333"
            )
            amount_label.place(x=550, y=15)

        # Total deductions
        total_deduct = ctk.CTkFrame(deductions_frame, fg_color="#DC3545", corner_radius=5, height=60)
        total_deduct.pack(fill="x", pady=(10, 0))
        total_deduct.pack_propagate(False)

        total_label2 = ctk.CTkLabel(
            total_deduct,
            text="Total Deductions",
            font=("Arial", 16, "bold"),
            text_color="white"
        )
        total_label2.place(x=15, y=18)

        total_amount2 = ctk.CTkLabel(
            total_deduct,
            text="$1,300.00",
            font=("Arial", 20, "bold"),
            text_color="white"
        )
        total_amount2.place(x=520, y=15)

        # NET PAY footer
        net_frame = ctk.CTkFrame(details_frame, fg_color="#C3110C", corner_radius=8, height=80)
        net_frame.pack(fill="x", padx=25, pady=(20, 25))
        net_frame.pack_propagate(False)

        net_label = ctk.CTkLabel(
            net_frame,
            text="NET PAY (Take Home)",
            font=("Arial", 18, "bold"),
            text_color="white"
        )
        net_label.place(x=30, y=28)

        net_amount = ctk.CTkLabel(
            net_frame,
            text="$3,900.00",
            font=("Arial", 32, "bold"),
            text_color="white"
        )
        net_amount.place(x=1250, y=20)

    # ── PDF actions ───────────────────────────────────────────────────────────

    def view_payslip_details(self, record):
        """
        Generate a PDF for the selected record and open it immediately
        in the system's default PDF viewer.
        """
        save_dir = os.path.join(os.path.expanduser("~"), "Payslips")
        os.makedirs(save_dir, exist_ok=True)

        period_safe = str(record.get("PayPeriod", "payslip")).replace(" ", "_")
        filename    = f"Payslip_{period_safe}.pdf"
        output_path = os.path.join(save_dir, filename)

        try:
            generate_payslip_pdf(record, self.user, output_path)
            open_pdf(output_path)
        except Exception as e:
            messagebox.showerror(
                "PDF Error",
                f"Could not generate payslip PDF:\n{e}"
            )

    def download_all(self):
        """
        Generate individual PDF payslips for ALL payroll records of this
        employee and save them to ~/Payslips/.  Opens the folder when done.
        """
        records = get_user_payroll_history(self.user_id, limit=100)   # fetch all

        if not records:
            messagebox.showinfo("Download", "No payroll records found to download.")
            return

        save_dir = os.path.join(os.path.expanduser("~"), "Payslips")
        os.makedirs(save_dir, exist_ok=True)

        errors   = []
        saved    = []

        for record in records:
            period_safe = str(record.get("PayPeriod", "payslip")).replace(" ", "_")
            filename    = f"Payslip_{period_safe}.pdf"
            output_path = os.path.join(save_dir, filename)
            try:
                generate_payslip_pdf(record, self.user, output_path)
                saved.append(filename)
            except Exception as e:
                errors.append(f"{period_safe}: {e}")

        # Open the folder
        try:
            if os.name == "nt":
                os.startfile(save_dir)
            elif os.uname().sysname == "Darwin":
                subprocess.Popen(["open", save_dir])
            else:
                subprocess.Popen(["xdg-open", save_dir])
        except Exception:
            pass

        summary = (
            f"{len(saved)} payslip(s) saved to:\n{save_dir}"
            + (f"\n\nErrors ({len(errors)}):\n" + "\n".join(errors) if errors else "")
        )
        messagebox.showinfo("Download Complete", summary)

    # ── Navigation helpers ────────────────────────────────────────────────────

    def show_reports(self):
        self.controller.show_employee_reports_screen()

    def show_profile(self):
        self.controller.show_profile_screen()

    def logout(self):
        """Logout user"""
        result = messagebox.askyesno("Logout", "Are you sure you want to logout?")
        if result:
            self.controller.logout()