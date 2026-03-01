import logging

import psycopg2
from .config import DB_CONFIG
from .api_module import HHAPI
from .db_manager import DBManager


def create_database():
      """Создаёт БД, если не существует."""
      conn = psycopg2.connect(**DB_CONFIG)

      conn.autocommit = True
      cursor = conn.cursor()
      # В PostgreSQL необходимо специально проверить наличие базы данных
      cursor.execute(f"SELECT 1 FROM pg_catalog.pg_database WHERE datname = '{DB_CONFIG['database']}'")
      exists = cursor.fetchone()
      if not exists:
          cursor.execute(f"CREATE DATABASE {DB_CONFIG['database']};")
      conn.close()


def create_tables():
    """Создаёт таблицы в БД."""
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()

    # Таблица работодателей
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS employers (
        id SERIAL PRIMARY KEY,
        employer_id INTEGER UNIQUE NOT NULL,
        name VARCHAR(255) NOT NULL,
        url VARCHAR(500),
        vacancies_count INTEGER DEFAULT 0
    );
    """)

    # Таблица вакансий
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS vacancies (
        id SERIAL PRIMARY KEY,
        vacancy_id INTEGER UNIQUE NOT NULL,
        employer_id INTEGER NOT NULL,
        title VARCHAR(255) NOT NULL,
        salary_from INTEGER,
        salary_to INTEGER,
        currency VARCHAR(10),
        url VARCHAR(500),
        city VARCHAR(255),  -- Добавлен столбец city
        area_name VARCHAR(255),
        FOREIGN KEY (employer_id) REFERENCES employers(employer_id)
    );
    """)

    conn.commit()
    conn.close()


def load_data_to_db():
    logger = logging.getLogger(__name__)
    logger.info("Начинаем загрузку данных из API hh.ru...")

    # 1. Создаём API‑клиент
    api_client = HHAPI()

    # 2. Получаем данные из API
    try:
        vacancies_data = api_client.get_vacancies()
        if vacancies_data is None:
            logger.error("Получены None‑данные из API")
            return
        logger.info(f"Получено вакансий из API: {len(vacancies_data)}")
    except Exception as e:
        logger.error(f"Ошибка при загрузке данных: {e}")
        return

    # 3. Создаём соединение с БД и продолжаем работу...
    try:
        connection = psycopg2.connect(
            **DB_CONFIG
        )
        logger.info("Успешное подключение к БД")
    except Exception as e:
        logger.error(f"Ошибка подключения к БД: {e}")
        return

    # 4. Создаём DBManager и сохраняем данные
    db_manager = DBManager(connection=connection, api_client=api_client)
    try:
        db_manager.save_vacancies(vacancies_data)
    except Exception as e:
        logger.error(f"Ошибка сохранения в БД: {e}")
    finally:
        connection.close()
        logger.info("Соединение с БД закрыто")

