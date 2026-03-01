import psycopg2
from typing import List, Dict, Any, Optional
from config import DB_CONFIG
import logging

logger = logging.getLogger(__name__)

# class DBManager:
#     def __init__(self):
class DBManager:
    def __init__(self, connection, api_client=None):
        self.conn = connection
        self.api_client = api_client  # Теперь DBManager знает про API‑клиент

        """Инициализирует подключение к БД PostgreSQL."""
        try:
            self.conn = psycopg2.connect(**DB_CONFIG)
            logger.info("Успешное подключение к базе данных")
        except psycopg2.Error as e:
            logger.error(f"Ошибка подключения к БД: {e}")
            raise

    def get_companies_and_vacancies_count(self) -> List[Dict[str, Any]]:
        """Список компаний и количество их вакансий."""
        with self.conn.cursor() as cursor:
            cursor.execute("""
                   SELECT e.name, COUNT(v.id) as vacancy_count
                   FROM employers e
                   LEFT JOIN vacancies v ON e.employer_id = v.employer_id
                   GROUP BY e.name
                   ORDER BY vacancy_count DESC;
               """)
            return [{'company': row[0], 'vacancies': row[1]} for row in cursor.fetchall()]

    def close_connection(self) -> None:
        """Закрывает соединение с БД."""
        if self.conn:
            self.conn.close()
            logger.info("Соединение с БД закрыто")


    def get_all_vacancies(self) -> List[Dict[str, Any]]:
        """
        Получает список всех вакансий с указанием названия компании, названия вакансии, зарплаты и ссылки на вакансию.

        Returns:
            Список словарей с информацией о вакансиях
        """
        try:
            with self.conn.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        e.name,
                        v.title,
                        v.salary_from,
                        v.salary_to,
                        v.currency,
                        v.url -- заменил v.url на v.link
                    FROM vacancies v
                    JOIN employers e ON v.employer_id = e.id;
                """)
                return [
                    {
                        'company': row[0],
                        'vacancy': row[1],
                        'salary_from': row[2],
                        'salary_to': row[3],
                        'currency': row[4],
                        'url': row[5]  # здесь оставляю прежнее название 'url', чтобы сохранить логику словаря
                    } for row in cursor.fetchall()
                ]
        except psycopg2.Error as e:
            logger.error(f"Ошибка при получении вакансий: {e}")
            return []

    def get_avg_salary(self) -> float:
        """
        Получает среднюю зарплату по вакансиям.

        Returns:
            Среднее значение зарплаты (float), 0.0 если данных нет
        """
        try:
            with self.conn.cursor() as cursor:
                cursor.execute(
                    "SELECT AVG(salary_from) FROM vacancies WHERE salary_from IS NOT NULL;"
                )
                result = cursor.fetchone()[0]
                return float(result) if result is not None else 0.0
        except psycopg2.Error as e:
            logger.error(f"Ошибка при вычислении средней зарплаты: {e}")
            return 0.0

    def get_vacancies_with_higher_salary(self) -> List[Dict[str, Any]]:
        """
        Получает список вакансий, у которых зарплата выше средней по всем вакансиям.

        Returns:
            Список словарей с вакансиями с зарплатой выше средней
        """
        avg_salary = self.get_avg_salary()
        if avg_salary == 0.0:
            return []  # Нет данных для анализа

        try:
            with self.conn.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        e.name,
                        v.title,
                        v.salary_from,
                        v.salary_to,
                        v.currency,
                        v.url
                    FROM vacancies v
                    JOIN employers e ON v.employer_id = e.employer_id
                    WHERE v.salary_from > %s;
                """, (avg_salary,))
                return [
                    {
                        'company': row[0],
                        'vacancy': row[1],
                        'salary_from': row[2],
                        'salary_to': row[3],
                        'currency': row[4],
                        'url': row[5]
                    } for row in cursor.fetchall()
                ]
        except psycopg2.Error as e:
            logger.error(f"Ошибка при поиске вакансий с высокой зарплатой: {e}")
            return []

    def get_vacancies_with_keyword(self, keyword: str) -> List[Dict[str, Any]]:
        """
        Получает список вакансий, в названии которых содержатся переданные в метод слова.

        Args:
            keyword (str): Ключевое слово для поиска

        Returns:
            Список словарей с вакансиями, содержащими ключевое слово
        """
        if not keyword or not keyword.strip():
            logger.warning("Пустое ключевое слово для поиска")
            return []

        search_term = f'%{keyword.strip()}%'

        try:
            with self.conn.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        e.name,
                        v.title,
                        v.salary_from,
                        v.salary_to,
                        v.currency,
                        v.url
                    FROM vacancies v
                    JOIN employers e ON v.employer_id = e.employer_id
                    WHERE LOWER(v.title) LIKE LOWER(%s);
                """, (search_term,))
                return [
                    {
                        'company': row[0],
                        'vacancy': row[1],
                        'salary_from': row[2],
                        'salary_to': row[3],
                        'currency': row[4],
                        'url': row[5]
                    } for row in cursor.fetchall()
                ]
        except psycopg2.Error as e:
            logger.error(f"Ошибка при поиске по ключевому слову '{keyword}': {e}")
            return []


    def save_employers(self, vacancies_data: List[Dict]) -> None:
        saved_count = 0
        for vacancy in vacancies_data:
            if vacancy is None:
                logger.warning("Пропущена вакансия: None-объект в save_employers")
                continue

            employer = vacancy.get("employer")
            if employer is None:
                logger.warning(f"Вакансия без работодателя: {vacancy.get('id', 'unknown')}")
                continue

            employer_id = employer.get("id")
            employer_name = employer.get("name")

            if employer_id and employer_name:
                try:
                    with self.conn.cursor() as cursor:
                        cursor.execute(
                            "INSERT INTO employers (id, name) VALUES (%s, %s) ON CONFLICT (id) DO NOTHING;",
                            (employer_id, employer_name)
                        )
                    self.conn.commit()
                    saved_count += 1
                    logger.debug(f"Сохранён работодатель: {employer_name} (ID: {employer_id})")
                except psycopg2.Error as e:
                    self.conn.rollback()
                    logger.error(f"Ошибка сохранения работодателя {employer_id}: {e}")
            else:
                logger.warning(f"Пропущена вакансия без обязательных данных: {vacancy.get('id', 'unknown')}")

        logger.info(f"Всего сохранено работодателей: {saved_count}")

    def save_vacancies(self, vacancies_data: List[Dict]) -> None:
        saved_count = 0
        processed_employers = set()

        for vacancy in vacancies_data:
            if vacancy is None:
                logger.warning("Пропущена вакансия: None-объект в save_vacancies")
                continue

            logger.debug(f"Обрабатывается вакансия: {vacancy.get('id', 'unknown')}")

            vacancy_id = vacancy.get("id")
            title = vacancy.get("name", "")
            employer = vacancy.get("employer", {})
            employer_id = employer.get("id") if employer else None

            # Пропускаем вакансии без работодателя
            if employer_id is None:
                logger.warning(f"Пропущена вакансия без работодателя (ID: {vacancy_id})")
                continue

            # Сохраняем работодателя, если его ещё нет в БД
            if employer_id not in processed_employers:
                try:
                    if self.api_client is None:  # Проверка доступности API-клиента
                        logger.error("API-клиент не инициализирован, невозможно загрузить работодателя")
                        continue

                    employer_details = self.api_client.get_employer_details(employer_id)
                    if employer_details:
                        self.save_employer(employer_details)
                        processed_employers.add(employer_id)
                        logger.debug(f"Сохранён работодатель: {employer_details.get('name')} (ID: {employer_id})")
                    else:
                        logger.warning(f"Не удалось получить данные работодателя {employer_id}")
                        continue
                except Exception as e:
                    logger.error(f"Ошибка загрузки работодателя {employer_id}: {e}")
                    continue

            # ... остальной код обработки вакансии (зарплата, адрес и т. д.)

            try:
                with self.conn.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO vacancies (
                            id, title, employer_id, salary_from,
                            salary_to, currency, url, city, area_name
                        ) VALUES (
                            %(id)s, %(title)s, %(employer_id)s,
                            %(salary_from)s, %(salary_to)s, %(currency)s,
                            %(url)s, %(city)s, %(area_name)s
                        ) ON CONFLICT (id) DO UPDATE SET
                            title = EXCLUDED.title,
                            salary_from = EXCLUDED.salary_from,
                            salary_to = EXCLUDED.salary_to,
                            currency = EXCLUDED.currency,
                            url = EXCLUDED.url,
                            city = EXCLUDED.city,
                            area_name = EXCLUDED.area_name;
                        """,
                        {
                            'id': vacancy_id,
                            'title': title,
                            'employer_id': employer_id,
                            'salary_from': salary_from,
                            'salary_to': salary_to,
                            'currency': currency,
                            'url': url,
                            'city': city,
                            'area_name': area_name
                        }
                    )
                self.conn.commit()
                saved_count += 1
                logger.debug(f"Сохранена вакансия: {title} (ID: {vacancy_id})")
            except psycopg2.IntegrityError as e:
                self.conn.rollback()
                logger.error(f"Ошибка целостности данных для вакансии {vacancy_id}: {e}")
            except psycopg2.DataError as e:
                self.conn.rollback()
                logger.error(f"Ошибка типа данных для вакансии {vacancy_id}: {e}")
            except psycopg2.Error as e:
                self.conn.rollback()
                logger.error(f"Общая ошибка БД для вакансии {vacancy_id}: {e}")

        logger.info(f"Всего сохранено вакансий: {saved_count}")