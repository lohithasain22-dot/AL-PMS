# Payroll Management System

A desktop payroll and workforce management application built for a regional manufacturing client (250+ employees) to replace manual paper timesheets and spreadsheet-based payroll processing. Built as part of BIS-698 Information Systems Project (Group 5).

## Features

- **Employee Management** — add, view, and manage employee records by department
- **Time & Attendance** — track hours worked per pay period
- **Payroll Processing** — calculate gross pay, deductions (federal/state tax, Social Security, Medicare, health insurance), and net pay; view payslip history
- **Leave Management** — submit, review, and approve/deny leave requests; track leave balances by type (vacation, sick, personal)
- **Reports & Analytics** — generate payroll summaries, leave analytics, YTD summaries, and tax documents as PDF or Excel
- **Role-Based Access** — separate dashboards and permissions for Employee, HR Manager, and Admin roles
- **Authentication** — login, sign up, and email-based OTP password reset

## Tech Stack

- **Language:** Python 3
- **GUI Framework:** [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) (built on Tkinter)
- **Database:** MySQL
- **Reporting:** ReportLab (PDF generation), openpyxl (Excel generation)
- **Email:** smtplib (SMTP) for OTP delivery

## Project Structure

```
Payroll_management_final/
├── main.py                 # Application entry point
├── config.py                # Database connection & email (SMTP) configuration
├── functions.py              # Shared helper functions
├── report_generator.py       # PDF/Excel report generation
├── tables.sql                # Database schema (DDL)
├── screens/                  # UI screens (one file per screen)
│   ├── login_screen.py
│   ├── signup_screen.py
│   ├── forgot_password_screen.py
│   ├── employee_dashboard_screen.py
│   ├── admin_dashboard_screen.py
│   ├── payroll_screen.py
│   ├── admin_payroll_screen.py
│   ├── leave_request_screen.py
│   ├── leave_management_screen.py
│   ├── employees_screen.py
│   ├── employee_reports_screen.py
│   ├── admin_reports_screen.py
│   ├── profile_screen.py
│   ├── settings_screen.py
│   └── date_picker.py
├── reports/                  # Generated report output (PDF/XLSX)
└── static/                   # Icons and images
```

## Database Schema

The schema (`tables.sql`) defines five tables:

- **Department** — department records
- **User** — employee accounts (linked to Department), including role, position, salary, and credentials
- **Payroll** — pay period records linked to a User (hours worked, gross pay, deductions, net pay)
- **Leaves** — leave requests linked to a User, with type, date range, and approval status
- **Reports** — generated report metadata

See the entity relationship diagram in the project documentation for full details.

## Prerequisites

- Python 3.10+
- A running MySQL server
- pip

## Setup

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd Payroll_management_final
   ```

2. **Install dependencies**
   ```bash
   pip install customtkinter mysql-connector-python openpyxl reportlab pillow
   ```

3. **Create the database**
   ```bash
   mysql -u <your_user> -p -e "CREATE DATABASE payroll_management;"
   mysql -u <your_user> -p payroll_management < tables.sql
   ```

4. **Configure the database and email connection**

   Open `config.py` and update `DB_CONFIG` with your own MySQL host, user, password, database name, and port, and update `EMAIL_CONFIG` with your own SMTP sending address and app password (used for the "Forgot Password" OTP flow).

   > ⚠️ **Do not commit real credentials.** See the [Security](#security) section below before pushing this project to a public or shared repository.

5. **Run the application**
   ```bash
   python main.py
   ```

## Usage

- Launch the app and use **Sign Up** to create an account, or **Login** with an existing account.
- **Employees** land on a personal dashboard to view pay history, request leave, and download their own reports.
- **Admins / HR Managers** get an admin dashboard with organization-wide employee, payroll, leave, and department views, plus the ability to add employees and process payroll.
- Reports can be generated and downloaded as PDF or Excel from the **Reports** screen.

## Security

This repository (and the source zip it was built from) currently contains **hardcoded, real credentials** that should never be committed to git:

- `config.py` contains a live MySQL host, username, and password, and a placeholder Gmail SMTP sender/app-password pair.
- A separate credentials note lists plaintext login emails and passwords for demo Admin, Employee, and HR Manager accounts.

**Before pushing to git:**
- Remove real secrets from `config.py` and load them from environment variables or a local `.env` file instead (e.g. via `python-dotenv`), and add `.env` / `config.py` (or a `config_local.py`) to `.gitignore`.
- Rotate/change the MySQL password that was hardcoded, since it's been exposed in a file.
- Commit a `config.example.py` with placeholder values so other contributors know what to fill in.
- Don't check in real user passwords anywhere, even for demo/seed accounts — use a `seed.sql` with clearly fake data instead.
- Add `screens/__pycache__/`, `*.pyc`, and `reports/*.pdf` / `reports/*.xlsx` (generated output) to `.gitignore`.

A minimal `.gitignore` to start with:
```
__pycache__/
*.pyc
.env
config_local.py
reports/*.pdf
reports/*.xlsx
```

## Known Notes

- If the date picker widget fails to load, install Pillow: `pip install pillow`.
- Report generation depends on `openpyxl` (Excel) and `reportlab` (PDF).

## Authors

Group 5 — Lohitha Sai Nekkanti, Nikitha Aleti, Vineela Battu, Akhilreddy Bokka, , Mukteshwar Goud Peesara
