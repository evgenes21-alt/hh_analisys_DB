# import logging
#
# from api_module import HHAPI
# from config import DB_CONFIG
# from db_module import create_database, create_tables
# from db_manager import DBManager, logger
# import psycopg2
#
#
#
# def load_data_to_db():
#     """Загружает данные в БД."""
#     api = HHAPI()
#
# #    db_manager = DBManager(connection=db_connection, api_client=api_client)
#
# #    db_manager = DBManager()
#
#     # Список ID компаний для сбора данных (замените на реальные ID работодателей с hh.ru)
#     employer_ids = [1740, 3529, 592442, 4181, 11223, 33445, 55667, 77889, 99001, 10112]
#
#     conn = psycopg2.connect(**DB_CONFIG)
#     cursor = conn.cursor()
#
#     try:
#         for employer_id in employer_ids:
#             # Получаем информацию о компании
#             employer_info = api.get_company_info(employer_id)
#             logging.info(f"Информация о компании {employer_id}: {employer_info}")
#
#             # Сохраняем компанию в БД
#             cursor.execute(
#                 "INSERT INTO employers (employer_id, name, url, vacancies_count) "
#                 "VALUES (%s, %s, %s, %s) "
#                 "ON CONFLICT (employer_id) DO NOTHING",
#                 (
#                     employer_id,
#                     employer_info.get('name'),
#                     employer_info.get('alternate_url'),
#                     employer_info.get('open_vacancies', 0)
#                 )
#             )
#
#             # Получаем вакансии компании
#             vacancies_data = api.get_vacancies_by_employer(employer_id)
#             logging.info(f"Вакансии компании {employer_id}: {vacancies_data}")
#             for vacancy in vacancies_data.get('items', []):
#                 salary = vacancy.get('salary', {})
#                 cursor.execute(
#                     "INSERT INTO vacancies (vacancy_id, employer_id, title, salary_from, salary_to, currency, url, published_at) "
#                     "VALUES (%s, %s, %s, %s, %s, %s, %s, %s) "
#                     "ON CONFLICT (vacancy_id) DO NOTHING",
#                     (
#                         vacancy['id'],
#                         employer_id,
#                         vacancy['name'],
#                         salary.get('from'),
#                         salary.get('to'),
#                         salary.get('currency'),
#                         vacancy['alternate_url'],
#                         vacancy['published_at']
#                     )
#                 )
#
#         conn.commit()
#         print("Данные успешно загружены в БД")
#
#     except Exception as e:
#         print(f"Ошибка при загрузке данных: {e}")
#         conn.rollback()
#     finally:
#         cursor.close()
#
#
# def user_interface():
#     logger.info("Начинаем загрузку данных из API hh.ru...")
#     hh_api = HHAPI()
#     vacancies_data = hh_api.parse_hh_vacancies("python")  # или другое ключевое слово
#
#     if not vacancies_data:
#         print("Предупреждение: не удалось загрузить данные из API. Проверьте подключение и настройки.")
#     else:
#         print(f"Загружено вакансий: {len(vacancies_data)}")
#
#     # Создаём БД и сохраняем данные
#     create_tables()
#     db_manager = DBManager()
#     db_manager.save_employers(vacancies_data)
#     db_manager.save_vacancies(vacancies_data)
#
#
#
#
#     while True:
#         print("\n=== Система анализа вакансий hh.ru ===")
#         print("1. Список компаний и количество вакансий")
#         print("2. Все вакансии")
#         print("3. Средняя зарплата по вакансиям")
#         print("4. Вакансии с зарплатой выше средней")
#         print("5. Поиск вакансий по ключевому слову")
#         print("6. Выйти")
#
#         choice = input("Выберите действие (1-6): ")
#
#         if choice == '1':
#             companies = db_manager.get_companies_and_vacancies_count()
#             print("\nКомпании и количество вакансий:")
#             for company in companies:
#                 print(f"{company['company']}: {company['vacancies']} вакансий")
#
#         elif choice == '2':
#             vacancies = db_manager.get_all_vacancies()
#             print("\nВсе вакансии:")
#             for vacancy in vacancies:
#                 salary_info = f"{vacancy['salary_from']}-{vacancy['salary_to']} {vacancy['currency']}" if vacancy['salary_from'] else "Не указана"
#                 print(f"{vacancy['company']} - {vacancy['vacancy']} - Зарплата: {salary_info} - {vacancy['url']}")
#
#         elif choice == '3':
#             avg_salary = db_manager.get_avg_salary()
#             print(f"\nСредняя зарплата по вакансиям: {avg_salary:.2f}")
#
#         elif choice == '4':
#             high_salary_vacancies = db_manager.get_vacancies_with_higher_salary()
#             print("\nВакансии с зарплатой выше средней:")
#             for vacancy in high_salary_vacancies:
#                 salary_info = f"{vacancy['salary_from']}-{vacancy['salary_to']} {vacancy['currency']}"
#                 print(f"{vacancy['company']} - {vacancy['vacancy']} - Зарплата: {salary_info} - {vacancy['url']}")
#
#         elif choice == '5':
#             keyword = input("Введите ключевое слово для поиска: ")
#             keyword_vacancies = db_manager.get_vacancies_with_keyword(keyword)
#             print(f"\nВакансии по запросу '{keyword}':")
#             for vacancy in keyword_vacancies:
#                 salary_info = f"{vacancy['salary_from']}-{vacancy['salary_to']} {vacancy['currency']}" if vacancy['salary_from'] else "Не указана"
#                 print(f"{vacancy['company']} - {vacancy['vacancy']} - Зарплата: {salary_info} - {vacancy['url']}")
#
#         elif choice == '6':
#             print("Выход из программы")
#             break
#
#         else:
#             print("Неверный выбор. Попробуйте снова.")
#
#


import psycopg2
from db_manager import DBManager
from api_module import HHAPI  # замените на ваш модуль с API‑клиентом
import logging

from db_module import create_database, create_tables

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_data_to_db():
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
            host="localhost",
            database="your_db_name",
            user="your_username",
            password="your_password",
            port="5432"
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


def user_interface():
    """Интерактивный интерфейс пользователя"""
    # Создаём API‑клиент и соединение с БД для интерфейса
    try:
        api_client = HHAPI()
        connection = psycopg2.connect(
            host="localhost",
            database="your_db_name",
            user="your_username",
            password="your_password",
            port="5432"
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
    load_data_to_db()  # Сначала загружаем данные
    user_interface()  # Затем запускаем интерфейс


if __name__ == "__main__":
    # Создаём БД и таблицы
    create_database()
    create_tables()

    # Загружаем данные
    load_data_to_db()

    # Запускаем интерфейс пользователя
    user_interface()
