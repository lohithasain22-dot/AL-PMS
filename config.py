"""
Database Configuration File
Contains database connection settings and helper functions
"""

import mysql.connector
from mysql.connector import Error

# Database connection parameters
DB_CONFIG = {
    'host': '141.209.241.57',
    'user': 'bokka1a',
    'password': 'mypass',
    'database': 'BIS698MSpring26Group_5',
    'port': 3306
}


def get_db_connection():
    """
    Create and return a database connection
    
    Returns:
        connection: MySQL connection object or None if connection fails
    """
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"Error connecting to MySQL database: {e}")
        return None


def test_connection():
    """
    Test database connection
    
    Returns:
        bool: True if connection successful, False otherwise
    """
    connection = get_db_connection()
    if connection:
        if connection.is_connected():
            db_info = connection.get_server_info()
            print(f"Successfully connected to MySQL Server version {db_info}")
            cursor = connection.cursor()
            cursor.execute("SELECT DATABASE();")
            record = cursor.fetchone()
            print(f"Connected to database: {record[0]}")
            cursor.close()
            connection.close()
            return True
    return False


def execute_query(query, params=None, fetch=False, fetch_one=False):
    """
    Execute a SQL query with optional parameters
    
    Args:
        query (str): SQL query to execute
        params (tuple): Query parameters
        fetch (bool): Whether to fetch results (for SELECT queries)
        fetch_one (bool): Whether to fetch only one result
    
    Returns:
        Results if fetch=True, None otherwise
    """
    connection = get_db_connection()
    if not connection:
        return None
    
    try:
        cursor = connection.cursor(dictionary=True)
        
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        
        if fetch:
            if fetch_one:
                result = cursor.fetchone()
            else:
                result = cursor.fetchall()
            cursor.close()
            connection.close()
            return result
        else:
            connection.commit()
            cursor.close()
            connection.close()
            return True
            
    except Error as e:
        print(f"Error executing query: {e}")
        print(f"Query: {query}")
        if connection:
            connection.close()
        return None


# -----------------------------------------------------------------------
# Email / SMTP configuration
# For Gmail: enable 2-Step Verification and create an App Password at
#   https://myaccount.google.com/apppasswords  (use that 16-char password here).
# For Outlook/Office 365 use smtp.office365.com port 587.
# -----------------------------------------------------------------------
EMAIL_CONFIG = {
    'smtp_server':    'smtp.gmail.com',   # change for other providers
    'smtp_port':      587,
    'sender_email':   'your_email@gmail.com',   # <-- your sending address
    'sender_password': 'your_app_password',     # <-- Gmail App Password
    'sender_name':    'Payroll Management System',
}


if __name__ == "__main__":
    # Test the database connection
    print("Testing database connection...")
    if test_connection():
        print("✓ Database connection successful!")
    else:
        print("✗ Database connection failed!")
        print("Please check your database configuration in config.py")