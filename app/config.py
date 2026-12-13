import os

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SECRET_KEY = os.environ.get('SECRET_KEY')

DATABASE = os.path.join(BASE_DIR, 'attendance.db')

ADMIN_LOGIN = os.environ.get('ADMIN_LOGIN', 'admin')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin')
ADMIN_NAME = os.environ.get('ADMIN_NAME', 'Администратор')

DEFAULT_DAY_HOURS = 6
MAX_ATTENDANCE_HOURS = 12
MIN_PASSWORD_LENGTH = 8
