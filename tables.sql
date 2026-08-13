# ============================================
# PAYROLL MANAGEMENT SYSTEM - DATABASE SCHEMA
# ============================================

DROP TABLE IF EXISTS Reports;
DROP TABLE IF EXISTS Leaves;
DROP TABLE IF EXISTS Payroll;
DROP TABLE IF EXISTS User;
DROP TABLE IF EXISTS Department;


# ============================================
# TABLE 1: Department (parent - no FK dependencies at creation)
# ============================================

CREATE TABLE Department (
    DepartmentID INT AUTO_INCREMENT PRIMARY KEY,
    DepartmentName VARCHAR(100) NOT NULL,
    ManagerID INT NULL,
    Location VARCHAR(100),
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


# ============================================
# TABLE 2: User (Employee) - depends on Department
# ============================================

CREATE TABLE User (
    UserID INT AUTO_INCREMENT PRIMARY KEY,
    FirstName VARCHAR(50) NOT NULL,
    LastName VARCHAR(50) NOT NULL,
    Email VARCHAR(100) UNIQUE NOT NULL,
    Password VARCHAR(255) NOT NULL,
    Phone VARCHAR(20),
    DepartmentID INT,
    Role ENUM('Employee', 'HR Manager', 'Payroll Admin', 'Admin') DEFAULT 'Employee',
    Position VARCHAR(100),
    Salary DECIMAL(10, 2),
    HireDate DATE,
    IsActive BOOLEAN DEFAULT TRUE,
    Created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    Updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (DepartmentID) REFERENCES Department(DepartmentID) ON DELETE SET NULL
);

# Add ManagerID FK after User table exists to resolve circular dependency
ALTER TABLE Department
    ADD FOREIGN KEY (ManagerID) REFERENCES User(UserID) ON DELETE SET NULL;


# ============================================
# TABLE 3: Payroll - depends on User
# ============================================

CREATE TABLE Payroll (
    PayrollID INT AUTO_INCREMENT PRIMARY KEY,
    UserID INT NOT NULL,
    PayPeriod VARCHAR(50) NOT NULL,
    HoursWorked DECIMAL(6, 2),
    GrossPay DECIMAL(10, 2) NOT NULL,
    Deductions DECIMAL(10, 2) DEFAULT 0.00,
    NetPay DECIMAL(10, 2) NOT NULL,
    PayDate DATE NOT NULL,
    FOREIGN KEY (UserID) REFERENCES User(UserID) ON DELETE CASCADE
);


# ============================================
# TABLE 4: Leaves - depends on User
# ============================================

CREATE TABLE Leaves (
    LeaveID INT AUTO_INCREMENT PRIMARY KEY,
    UserID INT NOT NULL,
    LeaveType ENUM('Vacation', 'Sick', 'Personal', 'Unpaid', 'FMLA', 'Bereavement') NOT NULL,
    Start_date DATE NOT NULL,
    End_date DATE NOT NULL,
    Status ENUM('Pending', 'Approved', 'Denied') DEFAULT 'Pending',
    ApprovedBy INT NULL,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UpdatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (UserID) REFERENCES User(UserID) ON DELETE CASCADE,
    FOREIGN KEY (ApprovedBy) REFERENCES User(UserID) ON DELETE SET NULL
);


# ============================================
# TABLE 5: Reports - depends on User
# ============================================

CREATE TABLE Reports (
    ReportID INT AUTO_INCREMENT PRIMARY KEY,
    ReportType VARCHAR(100) NOT NULL,
    GeneratedBy INT NOT NULL,
    ReportDate DATE NOT NULL,
    Description TEXT,
    ReportInaction TEXT,
    FOREIGN KEY (GeneratedBy) REFERENCES User(UserID) ON DELETE CASCADE
);


# ============================================
# INDEXES FOR PERFORMANCE
# ============================================

CREATE INDEX idx_user_email ON User(Email);
CREATE INDEX idx_user_department ON User(DepartmentID);
CREATE INDEX idx_payroll_user ON Payroll(UserID);
CREATE INDEX idx_payroll_date ON Payroll(PayDate);
CREATE INDEX idx_leaves_user ON Leaves(UserID);
CREATE INDEX idx_leaves_status ON Leaves(Status);


# ============================================
# SAMPLE DATA: Department (30 records, without ManagerID - set later)
# ============================================

INSERT INTO Department (DepartmentName, Location) VALUES
('Information Technology', 'Building A - Floor 3'),
('Human Resources', 'Building B - Floor 1'),
('Finance', 'Building A - Floor 2'),
('Operations', 'Building C - Floor 1'),
('Marketing', 'Building B - Floor 2'),
('Sales', 'Building C - Floor 2'),
('Customer Service', 'Building A - Floor 1'),
('Research & Development', 'Building D - Floor 1'),
('Legal', 'Building B - Floor 3'),
('Administration', 'Building A - Floor 4'),
('Quality Assurance', 'Building D - Floor 2'),
('Product Management', 'Building C - Floor 3'),
('Engineering', 'Building D - Floor 3'),
('Security', 'Building A - Ground Floor'),
('Facilities', 'Building C - Ground Floor'),
('Data Analytics', 'Building D - Floor 4'),
('Compliance', 'Building B - Floor 4'),
('Procurement', 'Building C - Floor 4'),
('Training & Development', 'Building A - Floor 5'),
('Business Intelligence', 'Building D - Floor 5'),
('Corporate Communications', 'Building B - Floor 5'),
('Project Management Office', 'Building C - Floor 5'),
('Risk Management', 'Building A - Floor 6'),
('Internal Audit', 'Building B - Floor 6'),
('Supply Chain', 'Building C - Floor 6'),
('Customer Success', 'Building D - Floor 6'),
('Enterprise Architecture', 'Building A - Floor 7'),
('DevOps', 'Building D - Floor 7'),
('Cloud Infrastructure', 'Building A - Floor 8'),
('Cybersecurity', 'Building B - Floor 7');


# ============================================
# SAMPLE DATA: User (30 records)
# 
# ============================================

INSERT INTO User (FirstName, LastName, Email, Password, Phone, DepartmentID, Role, Position, Salary, HireDate, IsActive) VALUES
('Admin', 'User', 'admin@company.com', 'Adm!n@2024', '555-0001', 10, 'Admin', 'System Administrator', 95000.00, '2020-01-15', TRUE),
('John', 'Smith', 'john.smith@company.com', 'J0hn$m!th#1', '555-0002', 1, 'Employee', 'Software Developer', 75000.00, '2021-03-10', TRUE),
('Sarah', 'Johnson', 'sarah.johnson@company.com', 'S@rahJ0hn#2', '555-0003', 2, 'HR Manager', 'HR Manager', 68000.00, '2020-06-01', TRUE),
('Michael', 'Brown', 'michael.brown@company.com', 'M!ch@elBr#3', '555-0004', 3, 'Payroll Admin', 'Senior Accountant', 72000.00, '2021-08-15', TRUE),
('Emily', 'Davis', 'emily.davis@company.com', 'Em!lyD@v#4', '555-0005', 4, 'Employee', 'Operations Manager', 78000.00, '2020-11-20', TRUE),
('David', 'Wilson', 'david.wilson@company.com', 'D@v!dW!l#5', '555-0006', 1, 'Employee', 'Systems Administrator', 70000.00, '2022-01-05', TRUE),
('Jessica', 'Garcia', 'jessica.garcia@company.com', 'J3ss!c@G#6', '555-0007', 5, 'Employee', 'Marketing Specialist', 58000.00, '2022-04-12', TRUE),
('Robert', 'Martinez', 'robert.martinez@company.com', 'R0b3rtM@#7', '555-0008', 6, 'Employee', 'Sales Representative', 55000.00, '2021-09-30', TRUE),
('Lisa', 'Rodriguez', 'lisa.rodriguez@company.com', 'L!s@R0d#8', '555-0009', 7, 'Employee', 'Customer Support Lead', 52000.00, '2022-02-18', TRUE),
('James', 'Anderson', 'james.anderson@company.com', 'J@m3sAnd#9', '555-0010', 8, 'Employee', 'Research Scientist', 82000.00, '2020-07-22', TRUE),
('Maria', 'Thomas', 'maria.thomas@company.com', 'M@r!@Th#10', '555-0011', 9, 'Employee', 'Senior Legal Advisor', 90000.00, '2019-05-10', TRUE),
('William', 'Taylor', 'william.taylor@company.com', 'W!ll!@mT#11', '555-0012', 11, 'Employee', 'QA Engineer', 65000.00, '2021-12-01', TRUE),
('Jennifer', 'Moore', 'jennifer.moore@company.com', 'J3nn!f3r#12', '555-0013', 12, 'Employee', 'Senior Product Manager', 92000.00, '2020-09-15', TRUE),
('Daniel', 'Jackson', 'daniel.jackson@company.com', 'D@n!3lJ@#13', '555-0014', 13, 'Employee', 'Principal Engineer', 98000.00, '2019-03-08', TRUE),
('Ashley', 'White', 'ashley.white@company.com', 'A$hl3yW#14', '555-0015', 14, 'Employee', 'Security Officer', 52000.00, '2022-06-20', TRUE),
('Christopher', 'Harris', 'christopher.harris@company.com', 'Chr!$H@r#16', '555-0016', 16, 'Employee', 'Data Analyst', 71000.00, '2021-05-17', TRUE),
('Amanda', 'Clark', 'amanda.clark@company.com', 'Am@nd@Cl#17', '555-0017', 17, 'Employee', 'Compliance Officer', 67000.00, '2020-08-03', TRUE),
('Matthew', 'Lewis', 'matthew.lewis@company.com', 'M@ttL3w!#18', '555-0018', 18, 'Employee', 'Procurement Specialist', 60000.00, '2022-03-14', TRUE),
('Stephanie', 'Young', 'stephanie.young@company.com', 'St3ph@n!#19', '555-0019', 19, 'Employee', 'Training Coordinator', 57000.00, '2021-10-25', TRUE),
('Kevin', 'Hall', 'kevin.hall@company.com', 'K3v!nH@ll#20', '555-0020', 20, 'Employee', 'BI Developer', 76000.00, '2020-04-13', TRUE),
('Rachel', 'Allen', 'rachel.allen@company.com', 'R@ch3lA#21', '555-0021', 21, 'Employee', 'Communications Manager', 63000.00, '2021-07-19', TRUE),
('Brandon', 'Scott', 'brandon.scott@company.com', 'Br@nd0nS#22', '555-0022', 22, 'Employee', 'Project Manager', 80000.00, '2020-02-28', TRUE),
('Melissa', 'King', 'melissa.king@company.com', 'M3l!ss@K#23', '555-0023', 23, 'Employee', 'Risk Analyst', 69000.00, '2021-11-08', TRUE),
('Justin', 'Wright', 'justin.wright@company.com', 'Just!nW#24', '555-0024', 24, 'Employee', 'Internal Auditor', 73000.00, '2019-09-23', TRUE),
('Lauren', 'Lopez', 'lauren.lopez@company.com', 'L@ur3nL#25', '555-0025', 25, 'Employee', 'Supply Chain Analyst', 61000.00, '2022-07-11', TRUE),
('Nathan', 'Hill', 'nathan.hill@company.com', 'N@th@nH#26', '555-0026', 26, 'Employee', 'Customer Success Manager', 66000.00, '2021-04-06', TRUE),
('Heather', 'Green', 'heather.green@company.com', 'H3@th3rG#27', '555-0027', 27, 'Employee', 'Enterprise Architect', 96000.00, '2018-11-15', TRUE),
('Tyler', 'Adams', 'tyler.adams@company.com', 'Tyl3rAd#28', '555-0028', 28, 'Employee', 'DevOps Engineer', 84000.00, '2020-05-04', TRUE),
('Brittany', 'Nelson', 'brittany.nelson@company.com', 'Br!tt@nyN#29', '555-0029', 29, 'Employee', 'Cloud Infrastructure Engineer', 87000.00, '2021-02-22', TRUE),
('Zachary', 'Carter', 'zachary.carter@company.com', 'Z@ch@ryC#30', '555-0030', 30, 'Payroll Admin', 'Cybersecurity Analyst', 86000.00, '2019-12-09', TRUE);


# ============================================
# Update Department ManagerIDs after User records are inserted
# ============================================

UPDATE Department SET ManagerID = 1  WHERE DepartmentID = 10;
UPDATE Department SET ManagerID = 2  WHERE DepartmentID = 1;
UPDATE Department SET ManagerID = 3  WHERE DepartmentID = 2;
UPDATE Department SET ManagerID = 4  WHERE DepartmentID = 3;
UPDATE Department SET ManagerID = 5  WHERE DepartmentID = 4;
UPDATE Department SET ManagerID = 7  WHERE DepartmentID = 5;
UPDATE Department SET ManagerID = 8  WHERE DepartmentID = 6;
UPDATE Department SET ManagerID = 9  WHERE DepartmentID = 7;
UPDATE Department SET ManagerID = 10 WHERE DepartmentID = 8;
UPDATE Department SET ManagerID = 11 WHERE DepartmentID = 9;
UPDATE Department SET ManagerID = 12 WHERE DepartmentID = 11;
UPDATE Department SET ManagerID = 13 WHERE DepartmentID = 12;
UPDATE Department SET ManagerID = 14 WHERE DepartmentID = 13;
UPDATE Department SET ManagerID = 15 WHERE DepartmentID = 14;
UPDATE Department SET ManagerID = 1  WHERE DepartmentID = 15;
UPDATE Department SET ManagerID = 16 WHERE DepartmentID = 16;
UPDATE Department SET ManagerID = 17 WHERE DepartmentID = 17;
UPDATE Department SET ManagerID = 18 WHERE DepartmentID = 18;
UPDATE Department SET ManagerID = 19 WHERE DepartmentID = 19;
UPDATE Department SET ManagerID = 20 WHERE DepartmentID = 20;
UPDATE Department SET ManagerID = 21 WHERE DepartmentID = 21;
UPDATE Department SET ManagerID = 22 WHERE DepartmentID = 22;
UPDATE Department SET ManagerID = 23 WHERE DepartmentID = 23;
UPDATE Department SET ManagerID = 24 WHERE DepartmentID = 24;
UPDATE Department SET ManagerID = 25 WHERE DepartmentID = 25;
UPDATE Department SET ManagerID = 26 WHERE DepartmentID = 26;
UPDATE Department SET ManagerID = 27 WHERE DepartmentID = 27;
UPDATE Department SET ManagerID = 28 WHERE DepartmentID = 28;
UPDATE Department SET ManagerID = 29 WHERE DepartmentID = 29;
UPDATE Department SET ManagerID = 30 WHERE DepartmentID = 30;


# ============================================
# SAMPLE DATA: Payroll (30 records)
# Deductions calculated at 25% of GrossPay; NetPay = GrossPay - Deductions
# ============================================

INSERT INTO Payroll (UserID, PayPeriod, HoursWorked, GrossPay, Deductions, NetPay, PayDate) VALUES
(2,  'March 2026',    160, 5208.33, 1302.08, 3906.25, '2026-03-31'),
(2,  'February 2026', 160, 5208.33, 1302.08, 3906.25, '2026-02-28'),
(2,  'January 2026',  160, 5208.33, 1302.08, 3906.25, '2026-01-31'),
(3,  'March 2026',    160, 4722.22, 1180.56, 3541.67, '2026-03-31'),
(3,  'February 2026', 160, 4722.22, 1180.56, 3541.67, '2026-02-28'),
(4,  'March 2026',    160, 5000.00, 1250.00, 3750.00, '2026-03-31'),
(4,  'February 2026', 160, 5000.00, 1250.00, 3750.00, '2026-02-28'),
(5,  'March 2026',    160, 5416.67, 1354.17, 4062.50, '2026-03-31'),
(6,  'March 2026',    160, 4861.11, 1215.28, 3645.83, '2026-03-31'),
(7,  'March 2026',    160, 4027.78, 1006.94, 3020.83, '2026-03-31'),
(8,  'March 2026',    160, 3819.44,  954.86, 2864.58, '2026-03-31'),
(9,  'March 2026',    160, 3611.11,  902.78, 2708.33, '2026-03-31'),
(10, 'March 2026',    160, 5694.44, 1423.61, 4270.83, '2026-03-31'),
(11, 'March 2026',    160, 6250.00, 1562.50, 4687.50, '2026-03-31'),
(12, 'March 2026',    160, 4513.89, 1128.47, 3385.42, '2026-03-31'),
(13, 'March 2026',    160, 6388.89, 1597.22, 4791.67, '2026-03-31'),
(14, 'March 2026',    160, 6805.56, 1701.39, 5104.17, '2026-03-31'),
(15, 'March 2026',    160, 3611.11,  902.78, 2708.33, '2026-03-31'),
(16, 'March 2026',    160, 4930.56, 1232.64, 3697.92, '2026-03-31'),
(17, 'March 2026',    160, 4652.78, 1163.19, 3489.58, '2026-03-31'),
(18, 'March 2026',    160, 4166.67, 1041.67, 3125.00, '2026-03-31'),
(19, 'March 2026',    160, 3958.33,  989.58, 2968.75, '2026-03-31'),
(20, 'March 2026',    160, 5277.78, 1319.44, 3958.33, '2026-03-31'),
(21, 'March 2026',    160, 4375.00, 1093.75, 3281.25, '2026-03-31'),
(22, 'March 2026',    160, 5555.56, 1388.89, 4166.67, '2026-03-31'),
(23, 'March 2026',    160, 4791.67, 1197.92, 3593.75, '2026-03-31'),
(24, 'March 2026',    160, 5069.44, 1267.36, 3802.08, '2026-03-31'),
(25, 'March 2026',    160, 4236.11, 1059.03, 3177.08, '2026-03-31'),
(26, 'March 2026',    160, 4583.33, 1145.83, 3437.50, '2026-03-31'),
(27, 'March 2026',    160, 6666.67, 1666.67, 5000.00, '2026-03-31');


# ============================================
# SAMPLE DATA: Leaves (30 records)
# ============================================

INSERT INTO Leaves (UserID, LeaveType, Start_date, End_date, Status, ApprovedBy) VALUES
(2,  'Vacation',    '2026-04-10', '2026-04-15', 'Pending',  NULL),
(2,  'Sick',        '2026-03-05', '2026-03-06', 'Approved', 3),
(2,  'Personal',    '2026-02-14', '2026-02-14', 'Approved', 3),
(3,  'Vacation',    '2026-05-01', '2026-05-05', 'Approved', 1),
(4,  'FMLA',        '2026-06-01', '2026-06-30', 'Approved', 1),
(5,  'Sick',        '2026-03-12', '2026-03-13', 'Approved', 1),
(6,  'Personal',    '2026-04-01', '2026-04-02', 'Pending',  NULL),
(7,  'Vacation',    '2026-04-10', '2026-04-15', 'Pending',  NULL),
(8,  'Sick',        '2026-03-20', '2026-03-21', 'Pending',  NULL),
(9,  'Personal',    '2026-03-25', '2026-03-25', 'Pending',  NULL),
(10, 'Vacation',    '2026-07-15', '2026-07-22', 'Pending',  NULL),
(11, 'Sick',        '2026-02-28', '2026-03-01', 'Approved', 1),
(12, 'Vacation',    '2026-05-20', '2026-05-27', 'Pending',  NULL),
(13, 'Personal',    '2026-04-18', '2026-04-19', 'Approved', 1),
(14, 'Bereavement', '2026-03-10', '2026-03-12', 'Approved', 1),
(15, 'Sick',        '2026-04-07', '2026-04-07', 'Pending',  NULL),
(16, 'Vacation',    '2026-06-15', '2026-06-20', 'Approved', 1),
(17, 'Personal',    '2026-05-10', '2026-05-10', 'Approved', 3),
(18, 'Unpaid',      '2026-07-01', '2026-07-03', 'Denied',   1),
(19, 'Vacation',    '2026-08-01', '2026-08-08', 'Pending',  NULL),
(20, 'Sick',        '2026-03-18', '2026-03-19', 'Approved', 3),
(21, 'Bereavement', '2026-04-22', '2026-04-24', 'Approved', 1),
(22, 'FMLA',        '2026-09-01', '2026-09-30', 'Pending',  NULL),
(23, 'Vacation',    '2026-05-25', '2026-05-30', 'Approved', 1),
(24, 'Sick',        '2026-04-03', '2026-04-04', 'Approved', 3),
(25, 'Personal',    '2026-06-08', '2026-06-08', 'Pending',  NULL),
(26, 'Vacation',    '2026-07-04', '2026-07-11', 'Approved', 1),
(27, 'Sick',        '2026-03-28', '2026-03-29', 'Approved', 3),
(28, 'Personal',    '2026-05-15', '2026-05-16', 'Pending',  NULL),
(29, 'Vacation',    '2026-06-22', '2026-06-26', 'Approved', 1);


# ============================================
# SAMPLE DATA: Reports (30 records)
# ============================================

INSERT INTO Reports (ReportType, GeneratedBy, ReportDate, Description, ReportInaction) VALUES
('Monthly Payroll Summary',       1, '2026-03-01', 'Complete payroll summary for March 2026',              'Processed all payroll for 248 employees'),
('Department Budget Analysis',    1, '2026-03-05', 'Q1 2026 department budget analysis',                  'Reviewed budget allocation across all departments'),
('Employee Attendance Report',    3, '2026-03-10', 'Monthly attendance tracking report',                  'Compiled attendance data for all 30 active employees'),
('Leave Balance Report',          3, '2026-03-12', 'Current leave balance for all employees',             'Generated comprehensive leave balance snapshot'),
('Payroll Tax Report',            4, '2026-03-15', 'Quarterly tax withholding summary',                   'Calculated federal and state tax obligations'),
('New Hire Report',               3, '2026-03-18', 'New employees onboarded in Q1 2026',                 'Documented 8 new hires across departments'),
('Turnover Analysis',             3, '2026-03-20', 'Employee retention and turnover metrics',             'Analyzed retention trends and reviewed exit interview data'),
('Overtime Hours Report',         4, '2026-03-22', 'Overtime tracking for March 2026',                   'Identified departments with high overtime hours'),
('Benefits Enrollment Report',    3, '2026-03-25', 'Annual benefits enrollment summary',                  'Tracked employee benefit selections for all staff'),
('Performance Review Summary',    1, '2026-03-27', 'Q1 performance review completion status',            'Monitored completion rate of performance reviews'),
('Payroll Variance Report',       4, '2026-03-28', 'Month-over-month payroll variance analysis',          'Identified significant payroll changes from February to March'),
('Compliance Audit Report',       1, '2026-03-29', 'HR compliance audit for Q1 2026',                    'Verified compliance with labor regulations and FMLA policies'),
('Salary Adjustment Report',      4, '2026-03-30', 'Annual salary adjustment summary',                   'Documented merit increases and promotions effective April 2026'),
('Department Headcount Report',   3, '2026-03-31', 'Current headcount by department',                    'Provided staffing levels across all 30 departments'),
('Leave Request Status Report',   3, '2026-03-31', 'Pending leave requests summary',                     'Compiled all pending leave approval requests'),
('Data Analytics Team Report',   16, '2026-03-15', 'Monthly analytics metrics report',                   'Reviewed KPI dashboards and data pipeline health'),
('Compliance Training Report',   17, '2026-03-20', 'Mandatory compliance training completion status',    'Tracked completion of annual compliance training for all staff'),
('Procurement Activity Report',  18, '2026-03-22', 'Q1 procurement and vendor activity report',          'Summarized purchase orders and vendor evaluations for Q1'),
('Training Effectiveness Report',19, '2026-03-25', 'Q1 employee training program effectiveness',         'Evaluated outcomes of all Q1 training initiatives'),
('BI Dashboard Usage Report',    20, '2026-03-28', 'Business intelligence dashboard adoption report',    'Tracked usage metrics for executive and operational dashboards'),
('Internal Communications Audit',21, '2026-03-29', 'Q1 internal communications audit',                  'Reviewed distribution and engagement of internal newsletters'),
('Project Portfolio Report',     22, '2026-03-30', 'Active project status and milestone report',         'Documented status of 14 active projects across the portfolio'),
('Risk Register Update',         23, '2026-03-31', 'Q1 risk register review and update',                 'Updated risk scores and mitigation plans for all identified risks'),
('Internal Audit Findings Report',24,'2026-03-31', 'Q1 internal audit findings summary',                 'Reported 3 minor findings with remediation plans assigned'),
('Supply Chain Disruption Report',25,'2026-03-31', 'Supply chain risk and disruption tracking report',   'Highlighted two vendor delays impacting procurement timelines'),
('Customer Satisfaction Report', 26, '2026-03-31', 'Q1 customer success and satisfaction metrics',       'Summarized NPS scores and escalation resolution data'),
('Enterprise Architecture Review',27,'2026-03-31', 'Q1 architecture review and technology roadmap',     'Assessed alignment of current systems with 3-year tech strategy'),
('CI/CD Pipeline Health Report', 28, '2026-03-31', 'DevOps CI/CD pipeline performance and health',       'Reviewed deployment frequency, failure rates, and lead times'),
('Cloud Cost Optimization Report',29,'2026-03-31', 'Cloud infrastructure cost analysis and optimization','Identified 18% cost reduction opportunity through right-sizing'),
('Cybersecurity Incident Report', 30,'2026-03-31', 'Q1 cybersecurity incident and threat summary',       'Logged 2 phishing attempts; no data breach incidents recorded');


# ============================================
# VIEWS FOR EASY DATA ACCESS
# ============================================

# View: Employee details joined with their department
CREATE VIEW vw_EmployeeDetails AS
SELECT
    u.UserID,
    u.FirstName,
    u.LastName,
    u.Email,
    u.Phone,
    u.Role,
    u.Position,
    u.Salary,
    u.HireDate,
    u.IsActive,
    d.DepartmentName,
    d.Location
FROM User u
LEFT JOIN Department d ON u.DepartmentID = d.DepartmentID;

# View: Payroll records joined with employee names
CREATE VIEW vw_PayrollSummary AS
SELECT
    p.PayrollID,
    u.FirstName,
    u.LastName,
    u.Email,
    p.PayPeriod,
    p.HoursWorked,
    p.GrossPay,
    p.Deductions,
    p.NetPay,
    p.PayDate
FROM Payroll p
INNER JOIN User u ON p.UserID = u.UserID;

# View: Leave requests with employee and approver names, including total days
CREATE VIEW vw_LeaveRequests AS
SELECT
    l.LeaveID,
    CONCAT(u.FirstName, ' ', u.LastName) AS EmployeeName,
    u.Email,
    l.LeaveType,
    l.Start_date,
    l.End_date,
    DATEDIFF(l.End_date, l.Start_date) + 1 AS TotalDays,
    l.Status,
    CONCAT(approver.FirstName, ' ', approver.LastName) AS ApprovedByName,
    l.CreatedAt
FROM Leaves l
INNER JOIN User u ON l.UserID = u.UserID
LEFT JOIN User approver ON l.ApprovedBy = approver.UserID;


# ============================================
# VERIFICATION COUNTS
# ============================================

SELECT 'Database setup completed successfully!' AS Message;
SELECT COUNT(*) AS TotalDepartments    FROM Department;
SELECT COUNT(*) AS TotalUsers          FROM User;
SELECT COUNT(*) AS TotalPayrollRecords FROM Payroll;
SELECT COUNT(*) AS TotalLeaveRecords   FROM Leaves;
SELECT COUNT(*) AS TotalReports        FROM Reports;