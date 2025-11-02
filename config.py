import os
from dotenv import load_dotenv

load_dotenv()

# LinkedIn credentials
EMAIL = os.getenv("LINKEDIN_EMAIL")
PASSWORD = os.getenv("LINKEDIN_PASSWORD")

# Message template
MESSAGE_TEMPLATE = "Hi {name}, hope you're doing well! 👋"

# Limits
MAX_MESSAGES = 10

# Wait time range
MIN_DELAY = 3
MAX_DELAY = 8

# Excel file path
EXCEL_FILE = "linkedin_message_log.xlsx"

# Edge driver path
EDGE_DRIVER_PATH = r"C:\Users\ASUS\Downloads\edgedriver_win64\msedgedriver.exe"
