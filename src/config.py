import os

from dotenv import load_dotenv

load_dotenv()


DB_CONFIG = {
    'database': os.getenv('DB_NAME'),
    'user': os.getenv('DB_USER'),
    'password': os.getenv('DB_PASSWORD'),
    'host': os.getenv('DB_HOST'),
    'port': os.getenv('DB_PORT')
}

# config.py
EMPLOYERS = [
    {'id': '1740', 'name': 'Яндекс'},
    {'id': '3529', 'name': 'Сбер'},
    {'id': '592442', 'name': 'Mail.Ru Group'},
    {'id': '4181', 'name': 'ВТБ'}
]