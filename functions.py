"""
Backend Functions for Payroll Management System
Contains all database operations and business logic
"""

from config import execute_query, EMAIL_CONFIG
from datetime import datetime, timedelta
import hashlib
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


# ============================================
# AUTHENTICATION FUNCTIONS
# ============================================

def authenticate_user(email, password):
    """
    Authenticate user with email and password
    
    Args:
        email (str): User email
        password (str): User password (plain text)
    
    Returns:
        dict: User data if authentication successful, None otherwise
    """
    query = """
        SELECT UserID, FirstName, LastName, Email, Role, Position, 
               DepartmentID, Salary, IsActive
        FROM User 
        WHERE Email = %s AND Password = %s AND IsActive = TRUE
    """
    
    result = execute_query(query, (email, password), fetch=True, fetch_one=True)
    return result


def register_user(first_name, last_name, email, password, phone, department_id,
                  position='New Employee', role='Employee', hire_date=None):
    """Register a new user with full schema fields."""
    check_query = "SELECT UserID FROM User WHERE Email = %s"
    existing = execute_query(check_query, (email,), fetch=True, fetch_one=True)
    if existing:
        return False, "An account with this email already exists."

    import datetime as _dt
    hire_date_val = hire_date if hire_date else _dt.date.today()

    query = """
        INSERT INTO User (FirstName, LastName, Email, Password, Phone,
                         DepartmentID, Role, Position, Salary, HireDate, IsActive)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 50000.00, %s, TRUE)
    """
    result = execute_query(query, (first_name, last_name, email, password, phone,
                                   department_id, role, position, hire_date_val))
    if result:
        return True, "Registration successful"
    return False, "Registration failed. Please try again."


def reset_password(email):
    """Legacy stub — kept for backward compatibility."""
    query = "SELECT UserID FROM User WHERE Email = %s"
    result = execute_query(query, (email,), fetch=True, fetch_one=True)
    if result:
        return True, "Password reset link sent to your email"
    return False, "Email not found"


def generate_otp() -> str:
    """Generate a random 6-digit OTP string."""
    return f"{random.randint(100000, 999999)}"


def send_otp_email(recipient_email: str, otp: str) -> tuple:
    """
    Send a password-reset OTP to *recipient_email* via SMTP.

    Returns:
        (True, "OTP sent") on success
        (False, error_message) on failure
    """
    cfg = EMAIL_CONFIG
    subject = "Your Payroll System Password Reset OTP"
    body = f"""
    <html><body>
    <div style="font-family:Arial,sans-serif;max-width:480px;margin:auto;padding:30px;
                border:1px solid #ddd;border-radius:10px;">
      <div style="text-align:center;background:#C3110C;padding:20px;border-radius:8px 8px 0 0;">
        <h2 style="color:white;margin:0;">Payroll Management System</h2>
      </div>
      <div style="padding:30px;">
        <h3 style="color:#280905;">Password Reset Request</h3>
        <p style="color:#555;">Use the OTP below to reset your password.
           It expires in <b>10 minutes</b>.</p>
        <div style="text-align:center;background:#f5f5f5;padding:20px;border-radius:8px;
                    font-size:36px;font-weight:bold;letter-spacing:12px;color:#C3110C;">
          {otp}
        </div>
        <p style="color:#999;font-size:12px;margin-top:20px;">
          If you did not request this, please ignore this email.
        </p>
      </div>
    </div>
    </body></html>
    """
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"]    = f"{cfg['sender_name']} <{cfg['sender_email']}>"
        msg["To"]      = recipient_email
        msg.attach(MIMEText(body, "html"))

        with smtplib.SMTP(cfg['smtp_server'], cfg['smtp_port'], timeout=10) as server:
            server.ehlo()
            server.starttls()
            server.login(cfg['sender_email'], cfg['sender_password'])
            server.sendmail(cfg['sender_email'], recipient_email, msg.as_string())

        return True, "OTP sent successfully"
    except smtplib.SMTPAuthenticationError:
        return False, "Email authentication failed. Please check the SMTP credentials in config.py."
    except smtplib.SMTPException as e:
        return False, f"SMTP error: {e}"
    except Exception as e:
        return False, f"Could not send email: {e}"


def email_exists(email: str) -> bool:
    """Return True if the email exists in the User table."""
    query = "SELECT UserID FROM User WHERE Email = %s"
    result = execute_query(query, (email,), fetch=True, fetch_one=True)
    return bool(result)


def update_user_password(email: str, new_password: str) -> tuple:
    """
    Update the password for *email*.

    Returns:
        (True, "success") or (False, error_message)
    """
    query = "UPDATE User SET Password = %s WHERE Email = %s"
    result = execute_query(query, (new_password, email))
    if result:
        return True, "Password updated successfully"
    return False, "Failed to update password"


# ============================================
# USER/EMPLOYEE FUNCTIONS
# ============================================

def get_user_details(user_id):
    """Get detailed information about a user"""
    query = """
        SELECT u.*, d.DepartmentName, d.Location
        FROM User u
        LEFT JOIN Department d ON u.DepartmentID = d.DepartmentID
        WHERE u.UserID = %s
    """
    return execute_query(query, (user_id,), fetch=True, fetch_one=True)


def get_all_employees():
    """Get all employees with their department information"""
    query = """
        SELECT u.UserID, u.FirstName, u.LastName, u.Email, u.Phone,
               u.Position, u.Role, u.IsActive, d.DepartmentName
        FROM User u
        LEFT JOIN Department d ON u.DepartmentID = d.DepartmentID
        ORDER BY u.Created_at DESC
        LIMIT 15
    """
    return execute_query(query, fetch=True)


def get_total_employees():
    """Get total count of active employees"""
    query = "SELECT COUNT(*) as total FROM User WHERE IsActive = TRUE"
    result = execute_query(query, fetch=True, fetch_one=True)
    return result['total'] if result else 0


# ============================================
# DEPARTMENT FUNCTIONS
# ============================================

def get_all_departments():
    """Get all departments"""
    query = "SELECT DepartmentID, DepartmentName, Location FROM Department ORDER BY DepartmentName"
    return execute_query(query, fetch=True)


def get_department_overview():
    """Get department statistics"""
    query = """
        SELECT d.DepartmentName, 
               COUNT(u.UserID) as Employees,
               CONCAT('$', FORMAT(SUM(u.Salary)/1000, 0), 'K') as Budget
        FROM Department d
        LEFT JOIN User u ON d.DepartmentID = u.DepartmentID AND u.IsActive = TRUE
        GROUP BY d.DepartmentID, d.DepartmentName
        ORDER BY Employees DESC
        LIMIT 10
    """
    return execute_query(query, fetch=True)


def get_active_departments_count():
    """Get count of departments with active employees"""
    query = """
        SELECT COUNT(DISTINCT d.DepartmentID) as total
        FROM Department d
        INNER JOIN User u ON d.DepartmentID = u.DepartmentID
        WHERE u.IsActive = TRUE
    """
    result = execute_query(query, fetch=True, fetch_one=True)
    return result['total'] if result else 0


# ============================================
# PAYROLL FUNCTIONS
# ============================================

def get_user_payroll_history(user_id, limit=10):
    """Get payroll history for a specific user"""
    query = """
        SELECT PayrollID, PayPeriod, PayDate, HoursWorked,
               GrossPay, Deductions, NetPay
        FROM Payroll
        WHERE UserID = %s
        ORDER BY PayDate DESC
        LIMIT %s
    """
    return execute_query(query, (user_id, limit), fetch=True)


def get_user_ytd_summary(user_id):
    """Get year-to-date payroll summary for a user"""
    query = """
        SELECT 
            SUM(GrossPay) as YTDGross,
            SUM(Deductions) as YTDDeductions,
            SUM(NetPay) as YTDNet
        FROM Payroll
        WHERE UserID = %s AND YEAR(PayDate) = YEAR(CURDATE())
    """
    return execute_query(query, (user_id,), fetch=True, fetch_one=True)


def get_current_month_salary(user_id):
    """Get current month salary for a user"""
    query = """
        SELECT NetPay, PayDate
        FROM Payroll
        WHERE UserID = %s 
        AND MONTH(PayDate) = MONTH(CURDATE())
        AND YEAR(PayDate) = YEAR(CURDATE())
        ORDER BY PayDate DESC
        LIMIT 1
    """
    return execute_query(query, (user_id,), fetch=True, fetch_one=True)


def get_monthly_payroll_total():
    """Get total monthly payroll"""
    query = """
        SELECT SUM(GrossPay) as total
        FROM Payroll
        WHERE MONTH(PayDate) = MONTH(CURDATE())
        AND YEAR(PayDate) = YEAR(CURDATE())
    """
    result = execute_query(query, fetch=True, fetch_one=True)
    return result['total'] if result and result['total'] else 0


def get_recent_payroll_activity():
    """Get recent payroll activity for admin dashboard"""
    query = """
        SELECT DISTINCT PayPeriod, PayDate,
               COUNT(DISTINCT UserID) as EmployeeCount,
               SUM(GrossPay) as TotalAmount
        FROM Payroll
        GROUP BY PayPeriod, PayDate
        ORDER BY PayDate DESC
        LIMIT 5
    """
    return execute_query(query, fetch=True)


def get_payroll_details(payroll_id):
    """Get detailed payroll breakdown"""
    query = """
        SELECT p.*, u.FirstName, u.LastName, u.Salary
        FROM Payroll p
        JOIN User u ON p.UserID = u.UserID
        WHERE p.PayrollID = %s
    """
    return execute_query(query, (payroll_id,), fetch=True, fetch_one=True)


# ============================================
# LEAVE FUNCTIONS
# ============================================

def get_user_leave_balance(user_id):
    """Get leave balance for a user"""
    # Calculate based on leaves taken this year
    query = """
        SELECT 
            SUM(CASE WHEN LeaveType = 'Vacation' THEN DATEDIFF(End_date, Start_date) + 1 ELSE 0 END) as VacationUsed,
            SUM(CASE WHEN LeaveType = 'Sick' THEN DATEDIFF(End_date, Start_date) + 1 ELSE 0 END) as SickUsed,
            SUM(CASE WHEN LeaveType = 'Personal' THEN DATEDIFF(End_date, Start_date) + 1 ELSE 0 END) as PersonalUsed
        FROM Leaves
        WHERE UserID = %s 
        AND YEAR(Start_date) = YEAR(CURDATE())
        AND Status = 'Approved'
    """
    result = execute_query(query, (user_id,), fetch=True, fetch_one=True)
    
    if result:
        # Assuming 15 days vacation, 10 sick, 5 personal per year
        return {
            'Vacation': 15 - (result['VacationUsed'] or 0),
            'Sick': 10 - (result['SickUsed'] or 0),
            'Personal': 5 - (result['PersonalUsed'] or 0)
        }
    else:
        return {'Vacation': 15, 'Sick': 10, 'Personal': 5}


def get_user_leave_requests(user_id, limit=10):
    """Get leave requests for a user"""
    query = """
        SELECT LeaveID, LeaveType, Start_date, End_date, Status, CreatedAt,
               DATEDIFF(End_date, Start_date) + 1 as TotalDays
        FROM Leaves
        WHERE UserID = %s
        ORDER BY CreatedAt DESC
        LIMIT %s
    """
    return execute_query(query, (user_id, limit), fetch=True)


def get_pending_leave_count(user_id):
    """Get count of pending leave requests for a user"""
    query = """
        SELECT COUNT(*) as total
        FROM Leaves
        WHERE UserID = %s AND Status = 'Pending'
    """
    result = execute_query(query, (user_id,), fetch=True, fetch_one=True)
    return result['total'] if result else 0


def submit_leave_request(user_id, leave_type, start_date, end_date, reason=''):
    """Submit a new leave request"""
    query = """
        INSERT INTO Leaves (UserID, LeaveType, Start_date, End_date, Status)
        VALUES (%s, %s, %s, %s, 'Pending')
    """
    result = execute_query(query, (user_id, leave_type, start_date, end_date))
    
    if result:
        return True, "Leave request submitted successfully"
    else:
        return False, "Failed to submit leave request"


def get_all_pending_approvals():
    """Get all pending leave approvals for admin"""
    query = """
        SELECT l.LeaveID, 
               CONCAT(u.FirstName, ' ', u.LastName) as EmployeeName,
               l.LeaveType, l.Start_date, l.End_date,
               DATEDIFF(l.End_date, l.Start_date) + 1 as TotalDays,
               l.CreatedAt
        FROM Leaves l
        JOIN User u ON l.UserID = u.UserID
        WHERE l.Status = 'Pending'
        ORDER BY l.CreatedAt ASC
        LIMIT 10
    """
    return execute_query(query, fetch=True)


def get_pending_approvals_count():
    """Get count of all pending leave approvals"""
    query = "SELECT COUNT(*) as total FROM Leaves WHERE Status = 'Pending'"
    result = execute_query(query, fetch=True, fetch_one=True)
    return result['total'] if result else 0


def approve_leave_request(leave_id, approver_id):
    """Approve a leave request"""
    query = """
        UPDATE Leaves
        SET Status = 'Approved', ApprovedBy = %s, UpdatedAt = NOW()
        WHERE LeaveID = %s
    """
    result = execute_query(query, (approver_id, leave_id))
    
    if result:
        return True, "Leave request approved"
    else:
        return False, "Failed to approve leave request"


def reject_leave_request(leave_id, approver_id):
    """Reject a leave request"""
    query = """
        UPDATE Leaves
        SET Status = 'Denied', ApprovedBy = %s, UpdatedAt = NOW()
        WHERE LeaveID = %s
    """
    result = execute_query(query, (approver_id, leave_id))
    
    if result:
        return True, "Leave request rejected"
    else:
        return False, "Failed to reject leave request"


# ============================================
# DASHBOARD STATISTICS
# ============================================

def get_total_hours_mtd():
    """Get total hours worked month-to-date"""
    query = """
        SELECT SUM(HoursWorked) as total
        FROM Payroll
        WHERE MONTH(PayDate) = MONTH(CURDATE())
        AND YEAR(PayDate) = YEAR(CURDATE())
    """
    result = execute_query(query, fetch=True, fetch_one=True)
    
    if result and result['total']:
        total = result['total']
        if total >= 1000:
            return f"{total/1000:.1f}K"
        else:
            return str(int(total))
    return "0"


def get_employee_hours_worked(user_id):
    """Get hours worked by employee in current month"""
    query = """
        SELECT HoursWorked
        FROM Payroll
        WHERE UserID = %s
        AND MONTH(PayDate) = MONTH(CURDATE())
        AND YEAR(PayDate) = YEAR(CURDATE())
    """
    result = execute_query(query, (user_id,), fetch=True, fetch_one=True)
    return result['HoursWorked'] if result else 0


# ============================================
# REPORT FUNCTIONS
# ============================================

def create_report(report_type, generated_by, description):
    """Create a new report record"""
    query = """
        INSERT INTO Reports (ReportType, GeneratedBy, ReportDate, Description)
        VALUES (%s, %s, CURDATE(), %s)
    """
    result = execute_query(query, (report_type, generated_by, description))
    
    if result:
        return True, "Report generated successfully"
    else:
        return False, "Failed to generate report"


def get_recent_reports(limit=10):
    """Get recent reports"""
    query = """
        SELECT r.ReportID, r.ReportType, r.ReportDate, r.Description,
               CONCAT(u.FirstName, ' ', u.LastName) as GeneratedBy
        FROM Reports r
        JOIN User u ON r.GeneratedBy = u.UserID
        ORDER BY r.ReportDate DESC
        LIMIT %s
    """
    return execute_query(query, (limit,), fetch=True)


# ============================================
# REPORT DATA FUNCTIONS
# ============================================

def get_all_employees_report():
    """Get all employees with department info for report generation."""
    query = """
        SELECT u.UserID, u.FirstName, u.LastName, u.Email, u.Phone,
               u.Position, u.Role, u.Salary, u.HireDate,
               IF(u.IsActive, 'Active', 'Inactive') as Status,
               IFNULL(d.DepartmentName, 'N/A') as Department
        FROM User u
        LEFT JOIN Department d ON u.DepartmentID = d.DepartmentID
        ORDER BY u.FirstName, u.LastName
    """
    return execute_query(query, fetch=True) or []


def get_all_payroll_report():
    """Get payroll records with employee names for report generation."""
    query = """
        SELECT CONCAT(u.FirstName, ' ', u.LastName) as Employee,
               IFNULL(d.DepartmentName, 'N/A') as Department,
               p.PayPeriod, p.PayDate, p.HoursWorked,
               p.GrossPay, p.Deductions, p.NetPay
        FROM Payroll p
        JOIN User u ON p.UserID = u.UserID
        LEFT JOIN Department d ON u.DepartmentID = d.DepartmentID
        ORDER BY p.PayDate DESC
        LIMIT 200
    """
    return execute_query(query, fetch=True) or []


def get_all_leave_report():
    """Get all leave requests with employee info for report generation."""
    query = """
        SELECT CONCAT(u.FirstName, ' ', u.LastName) as Employee,
               IFNULL(d.DepartmentName, 'N/A') as Department,
               l.LeaveType, l.Start_date, l.End_date,
               DATEDIFF(l.End_date, l.Start_date) + 1 as Days,
               l.Status, l.CreatedAt
        FROM Leaves l
        JOIN User u ON l.UserID = u.UserID
        LEFT JOIN Department d ON u.DepartmentID = d.DepartmentID
        ORDER BY l.CreatedAt DESC
        LIMIT 200
    """
    return execute_query(query, fetch=True) or []


def get_employee_payroll_report(user_id):
    """Get all payroll records for a specific employee."""
    query = """
        SELECT p.PayPeriod, p.PayDate, p.HoursWorked,
               p.GrossPay, p.Deductions, p.NetPay
        FROM Payroll p
        WHERE p.UserID = %s
        ORDER BY p.PayDate DESC
    """
    return execute_query(query, (user_id,), fetch=True) or []


def get_employee_leave_report(user_id):
    """Get all leave records for a specific employee."""
    query = """
        SELECT l.LeaveType, l.Start_date, l.End_date,
               DATEDIFF(l.End_date, l.Start_date) + 1 as Days,
               l.Status, l.CreatedAt
        FROM Leaves l
        WHERE l.UserID = %s
        ORDER BY l.CreatedAt DESC
    """
    return execute_query(query, (user_id,), fetch=True) or []


# ============================================
# EMPLOYEE CRUD (ADMIN)
# ============================================

def add_employee(first_name, last_name, email, password, phone, department_id,
                 position, role, salary, hire_date):
    check = execute_query("SELECT UserID FROM User WHERE Email = %s", (email,), fetch=True, fetch_one=True)
    if check:
        return False, "An account with this email already exists."
    query = """
        INSERT INTO User (FirstName, LastName, Email, Password, Phone,
                         DepartmentID, Role, Position, Salary, HireDate, IsActive)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, TRUE)
    """
    result = execute_query(query, (first_name, last_name, email, password, phone,
                                   department_id, role, position, salary, hire_date))
    if result:
        return True, "Employee added successfully"
    return False, "Failed to add employee"


def update_employee(user_id, first_name, last_name, email, phone, department_id,
                    position, role, salary):
    query = """
        UPDATE User SET FirstName=%s, LastName=%s, Email=%s, Phone=%s,
                        DepartmentID=%s, Position=%s, Role=%s, Salary=%s
        WHERE UserID=%s
    """
    result = execute_query(query, (first_name, last_name, email, phone,
                                   department_id, position, role, salary, user_id))
    if result:
        return True, "Employee updated successfully"
    return False, "Failed to update employee"


def deactivate_employee(user_id):
    result = execute_query("UPDATE User SET IsActive = FALSE WHERE UserID = %s", (user_id,))
    if result:
        return True, "Employee deactivated"
    return False, "Failed to deactivate employee"


def activate_employee(user_id):
    result = execute_query("UPDATE User SET IsActive = TRUE WHERE UserID = %s", (user_id,))
    if result:
        return True, "Employee activated"
    return False, "Failed to activate employee"


def get_employees_filtered(search='', department='', status=''):
    conditions, params = [], []
    if search:
        conditions.append("(u.FirstName LIKE %s OR u.LastName LIKE %s OR u.Email LIKE %s OR u.Position LIKE %s)")
        like = f"%{search}%"
        params += [like, like, like, like]
    if department and department not in ('All Departments', ''):
        conditions.append("d.DepartmentName = %s")
        params.append(department)
    if status and status not in ('All Status', ''):
        conditions.append("u.IsActive = %s")
        params.append(1 if status == 'Active' else 0)
    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
    query = f"""
        SELECT u.UserID, u.FirstName, u.LastName, u.Email, u.Phone,
               u.Position, u.Role, u.Salary, u.HireDate, u.IsActive,
               IFNULL(d.DepartmentName, 'N/A') as DepartmentName
        FROM User u
        LEFT JOIN Department d ON u.DepartmentID = d.DepartmentID
        {where}
        ORDER BY u.FirstName, u.LastName
        LIMIT 100
    """
    return execute_query(query, tuple(params) if params else None, fetch=True) or []


# ============================================
# LEAVE MANAGEMENT (ADMIN)
# ============================================

def bulk_approve_leaves(approver_id):
    result = execute_query(
        "UPDATE Leaves SET Status='Approved', ApprovedBy=%s, UpdatedAt=NOW() WHERE Status='Pending'",
        (approver_id,)
    )
    if result:
        return True, "All pending leaves approved"
    return False, "Failed to approve leaves"


def bulk_reject_leaves(approver_id):
    result = execute_query(
        "UPDATE Leaves SET Status='Denied', ApprovedBy=%s, UpdatedAt=NOW() WHERE Status='Pending'",
        (approver_id,)
    )
    if result:
        return True, "All pending leaves rejected"
    return False, "Failed to reject leaves"


def get_leaves_filtered(status='All Requests', leave_type='All Types', date_range='All Time'):
    conditions, params = [], []
    if status != 'All Requests':
        conditions.append("l.Status = %s")
        params.append(status)
    if leave_type != 'All Types':
        conditions.append("l.LeaveType = %s")
        params.append(leave_type)
    if date_range == 'This Week':
        conditions.append("l.CreatedAt >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)")
    elif date_range == 'This Month':
        conditions.append("MONTH(l.CreatedAt)=MONTH(CURDATE()) AND YEAR(l.CreatedAt)=YEAR(CURDATE())")
    elif date_range == 'This Quarter':
        conditions.append("l.CreatedAt >= DATE_SUB(CURDATE(), INTERVAL 3 MONTH)")
    elif date_range == 'This Year':
        conditions.append("YEAR(l.CreatedAt) = YEAR(CURDATE())")
    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
    query = f"""
        SELECT l.LeaveID, CONCAT(u.FirstName, ' ', u.LastName) as EmployeeName,
               l.LeaveType, l.Start_date, l.End_date,
               DATEDIFF(l.End_date, l.Start_date) + 1 as TotalDays,
               l.Status, l.CreatedAt
        FROM Leaves l
        JOIN User u ON l.UserID = u.UserID
        {where}
        ORDER BY l.CreatedAt DESC
        LIMIT 100
    """
    return execute_query(query, tuple(params) if params else None, fetch=True) or []


def get_leave_details(leave_id):
    query = """
        SELECT l.*, CONCAT(u.FirstName, ' ', u.LastName) as EmployeeName,
               u.Email, u.Phone, u.Position,
               IFNULL(d.DepartmentName, 'N/A') as Department,
               DATEDIFF(l.End_date, l.Start_date) + 1 as TotalDays
        FROM Leaves l
        JOIN User u ON l.UserID = u.UserID
        LEFT JOIN Department d ON u.DepartmentID = d.DepartmentID
        WHERE l.LeaveID = %s
    """
    return execute_query(query, (leave_id,), fetch=True, fetch_one=True)


# ============================================
# PROFILE / PASSWORD
# ============================================

def update_user_contact(user_id, phone):
    result = execute_query("UPDATE User SET Phone = %s WHERE UserID = %s", (phone, user_id))
    if result:
        return True, "Contact updated successfully"
    return False, "Update failed"


def change_user_password(user_id, current_password, new_password):
    check = execute_query(
        "SELECT UserID FROM User WHERE UserID=%s AND Password=%s",
        (user_id, current_password), fetch=True, fetch_one=True
    )
    if not check:
        return False, "Current password is incorrect"
    result = execute_query("UPDATE User SET Password=%s WHERE UserID=%s", (new_password, user_id))
    if result:
        return True, "Password changed successfully"
    return False, "Failed to change password"


# ============================================
# PAYROLL PERIOD FUNCTIONS
# ============================================

_MONTH_MAP = {
    'January': 1, 'February': 2, 'March': 3, 'April': 4,
    'May': 5, 'June': 6, 'July': 7, 'August': 8,
    'September': 9, 'October': 10, 'November': 11, 'December': 12
}


def get_payroll_by_period(month_name, year):
    month_num = _MONTH_MAP.get(month_name, 1)
    query = """
        SELECT CONCAT(u.FirstName, ' ', u.LastName) as Employee,
               IFNULL(d.DepartmentName, 'N/A') as Department,
               p.PayPeriod, p.PayDate, p.HoursWorked,
               p.GrossPay, p.Deductions, p.NetPay
        FROM Payroll p
        JOIN User u ON p.UserID = u.UserID
        LEFT JOIN Department d ON u.DepartmentID = d.DepartmentID
        WHERE MONTH(p.PayDate) = %s AND YEAR(p.PayDate) = %s
        ORDER BY p.PayDate DESC
    """
    return execute_query(query, (month_num, int(year)), fetch=True) or []


def process_payroll_period(pay_period, pay_date, hours_worked=160.0):
    """Insert payroll records for all active employees. GrossPay=Salary/12, Deductions=25%, Net=Gross-Ded."""
    employees = execute_query(
        "SELECT UserID, Salary FROM User WHERE IsActive = TRUE", fetch=True
    )
    if not employees:
        return False, "No active employees found"
    inserted = 0
    for emp in employees:
        gross = float(emp['Salary'] or 0) / 12
        deductions = round(gross * 0.25, 2)
        net = round(gross - deductions, 2)
        r = execute_query(
            """INSERT INTO Payroll (UserID, PayPeriod, PayDate, HoursWorked, GrossPay, Deductions, NetPay)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (emp['UserID'], pay_period, pay_date, hours_worked, round(gross, 2), deductions, net)
        )
        if r:
            inserted += 1
    if inserted > 0:
        return True, f"Payroll processed for {inserted} employees"
    return False, "Payroll processing failed"


if __name__ == "__main__":
    # Test functions
    print("Testing backend functions...")

    # Test authentication
    user = authenticate_user('john.smith@company.com', 'password123')
    if user:
        print(f"✓ Authentication successful for {user['FirstName']} {user['LastName']}")
    else:
        print("✗ Authentication failed")