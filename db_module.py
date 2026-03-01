import psycopg2
from config import DB_CONFIG

def create_database():
      """Создаёт БД, если не существует."""
      conn = psycopg2.connect(
          host=DB_CONFIG['host'],
          port=DB_CONFIG['port'],
          user=DB_CONFIG['user'],
          password=DB_CONFIG['password']
      )
      conn.autocommit = True
      cursor = conn.cursor()
      # В PostgreSQL необходимо специально проверить наличие базы данных
      cursor.execute(f"SELECT 1 FROM pg_catalog.pg_database WHERE datname = '{DB_CONFIG['database']}'")
      exists = cursor.fetchone()
      if not exists:
          cursor.execute(f"CREATE DATABASE {DB_CONFIG['database']};")
      conn.close()

# def create_tables():
#     """Создаёт таблицы в БД."""
#     conn = psycopg2.connect(**DB_CONFIG)
#     cursor = conn.cursor()
#
#     # Таблица работодателей
#     cursor.execute("""
#     CREATE TABLE IF NOT EXISTS employers (
#         id SERIAL PRIMARY KEY,
#         employer_id INTEGER UNIQUE NOT NULL,
#         name VARCHAR(255) NOT NULL,
#         url VARCHAR(500),
#         vacancies_count INTEGER DEFAULT 0
#     );
#     """)
#
#     # Таблица вакансий
#     cursor.execute("""
#     CREATE TABLE IF NOT EXISTS vacancies (
#         id SERIAL PRIMARY KEY,
#         vacancy_id INTEGER UNIQUE NOT NULL,
#         employer_id INTEGER NOT NULL,
#         title VARCHAR(255) NOT NULL,
#         salary_from INTEGER,
#         salary_to INTEGER,
#         currency VARCHAR(10),
#         url VARCHAR(500),
#         published_at TIMESTAMP,
#         FOREIGN KEY (employer_id) REFERENCES employers(employer_id)
#     );
#     """)
#
#     conn.commit()
#     conn.close()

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