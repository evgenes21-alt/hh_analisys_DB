from src.api_module import HHAPI

# Создаем экземпляр API
api = HHAPI()

# Получаем информацию о компании
company_id = 15478  # Например, Сбербанк
company_info = api.get_company_info(company_id)

# Получаем вакансии определенной компании
vacancies = api.get_vacancies_by_employer(company_id)

# Поиск компаний по названию
searched_companies = api.search_companies("Сбербанк")

# Пример вывода полученного результата
print(company_info)
print(vacancies)
print(searched_companies)