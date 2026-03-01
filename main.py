import psycopg2

from src.config import DB_CONFIG
from src.db_manager import DBManager
from src.api_module import HHAPI  # замените на ваш модуль с API‑клиентом
import logging

from src.db_module import create_database, create_tables, load_data_to_db

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def user_interface():
    """Интерактивный интерфейс пользователя"""
    # Создаём API‑клиент и соединение с БД для интерфейса
    try:
        api_client = HHAPI()
        connection = psycopg2.connect(
            **DB_CONFIG
        )
        db_manager = DBManager(connection=connection, api_client=api_client)
        # Ваш существующий код интерфейса...
        while True:
            print("\n=== Система анализа вакансий hh.ru ===")
            print("1. Список компаний и количество вакансий")
            print("2. Все вакансии")
            print("3. Средняя зарплата по вакансиям")
            print("4. Вакансии с зарплатой выше средней")
            print("5. Поиск вакансий по ключевому слову")
            print("6. Выйти")
            choice = input("Выберите действие (1-6): ")
            if choice == "6":
                break
            # Здесь добавьте обработку других пунктов меню через db_manager
    except Exception as e:
        logger.error(f"Ошибка в интерфейсе: {e}")
    finally:
        if 'connection' in locals():
            connection.close()
            logger.info("Соединение с БД закрыто в интерфейсе")


if __name__ == "__main__":
    # Создаём БД и таблицы
    create_database()
    create_tables()

    # Загружаем данные
    load_data_to_db()

    # Запускаем интерфейс пользователя
    user_interface()
