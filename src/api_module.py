

from typing import List, Dict

import psycopg2
import requests
import logging
import time


logger = logging.getLogger(__name__)

# Настройки журнала
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

class HHAPI:
        # def __init__(self):
        #     self.base_url = "https://api.hh.ru"  # Исправлено: было https://
    def __init__(self):
        self.base_url = "https://api.hh.ru"
        self.params = {}  # Параметры запроса


    def get_company_info(self, company_id: int) -> dict:
            """Получает информацию о компании по ID."""
            response = requests.get(f"{self.base_url}/employers/{company_id}")
            response.raise_for_status()
            company_data = response.json()
            logging.info(f"Получены данные о компании {company_id}: {company_data}")
            return company_data

    # def get_vacancies_by_employer(self, employer_id: int, page: int = 0) -> dict:
    #     """Получает вакансии компании по ID работодателя."""
    #     params = {
    #         'employer_id': employer_id,
    #         'page': page,
    #         'per_page': 100
    #     }
    #     response = requests.get(f"{self.base_url}/vacancies", params=params)
    #     response.raise_for_status()
    #     vacancies_data = response.json()
    #     logging.info(f"Получены вакансии компании {employer_id} (страница {page}): {vacancies_data}")
    #     return vacancies_data

    def search_companies(self, query: str, area: int = 1) -> list:
        """Ищет компании по названию."""
        params = {'text': query, 'area': area}
        response = requests.get(f"{self.base_url}/employers", params=params)
        response.raise_for_status()
        companies_data = response.json().get('items', [])
        logging.info(f"Найденные компании по запросу '{query}': {companies_data}")
        return companies_data



    def parse_hh_vacancies(self, keyword: str) -> List[Dict]:
        url = "https://api.hh.ru/vacancies"
        params = {"text": keyword, "per_page": 100}

        try:
            response = requests.get(url, params=params, timeout=10)
            logger.info(f"Статус ответа API: {response.status_code}")

            if response.status_code != 200:
                logger.error(f"Ошибка API: {response.status_code} — {response.text}")
                return []

            data = response.json()

            if not isinstance(data, dict):
                logger.error("Ответ API не является JSON-объектом")
                return []

            items = data.get("items", [])
            found = data.get("found", 0)

            logger.info(f"Получено вакансий из API: {found}")
            if found == 0:
                logger.warning(f"API вернул 0 вакансий для ключевого слова: {keyword}")

            # Фильтруем валидные вакансии
            valid_items = []
            for item in items:
                if item is None:
                    logger.warning("Пропущена вакансия: None-объект")
                    continue
                if not isinstance(item, dict):
                    logger.warning(f"Пропущена вакансия: не словарь — {type(item)}")
                    continue
                valid_items.append(item)

            return valid_items

        except requests.exceptions.RequestException as e:
            logger.error(f"Ошибка сети или API: {e}")
            return []
        except ValueError as e:  # JSON decode error
            logger.error(f"Ошибка парсинга JSON: {e}")
            return []


    def get_vacancies(self):
        """Получение всех вакансий из API"""
        try:
            response = requests.get(f"{self.base_url}/vacancies", params=self.params)
            response.encoding = 'utf-8'
            if response.status_code == 200:
                data = response.json()
                return data.get('items', [])
            else:
                logger.error(f"API вернул код: {response.status_code}")
                return None
        except Exception as e:
            logger.error(f"Ошибка запроса к API: {e}")
            return None


    def get_vacancies_by_employer(self, employer_id):
        """Получение вакансий конкретного работодателя"""
        params = {'employer_id': employer_id}
        try:
            response = requests.get(f"{self.base_url}/vacancies", params=params)
            response.encoding = 'utf-8'
            if response.status_code == 200:
                data = response.json()
                return data.get('items', [])
            else:
                logger.error(f"API вернул код: {response.status_code} для работодателя {employer_id}")
                return None
        except Exception as e:
            logger.error(f"Ошибка запроса для работодателя {employer_id}: {e}")
            return None