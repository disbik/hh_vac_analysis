import requests
import pandas as pd
from sqlalchemy import create_engine
from time import sleep
from datetime import datetime, timedelta, timezone

# получаем необработанную информацию

united_pages = []
for page in range(20):
    response = requests.get('https://api.hh.ru/vacancies',
                            params={"text": "Python developer",
                                    "area": 113,
                                    "per_page": 100,
                                    "page": page})
    united_pages.extend(response.json()['items'])
    sleep(0.1)
df_base = pd.DataFrame(united_pages)

# получение средней зп в рублях

cbr_response = requests.get('https://www.cbr-xml-daily.ru/daily_json.js').json()
currency_rates = {v['CharCode']: v['Value'] for v in cbr_response['Valute'].values()}
currency_rates['RUR'] = 1.0

salary_min_list = []
salary_max_list = []
salary_avg_list = []

for salary_data in df_base['salary']:
    if salary_data is None:
        salary_min_list.append(None)
        salary_max_list.append(None)
        salary_avg_list.append(None)
        continue

    rate = currency_rates.get(salary_data.get('currency', 'RUR').upper())
    rate = rate if rate else 1

    salary_from = salary_data.get('from') * rate if salary_data.get('from') else None
    salary_to = salary_data.get('to') * rate if salary_data.get('to') else None

    salary_min_list.append(salary_from)
    salary_max_list.append(salary_to)

    if salary_from is not None and salary_to is not None:
        salary_avg_list.append((salary_from + salary_to) / 2)
    elif salary_from is not None:
        salary_avg_list.append(salary_from)
    elif salary_to is not None:
        salary_avg_list.append(salary_to)
    else:
        salary_avg_list.append(None)

# получение опыта работы в удобном формате:

exp_list = []

for exp_data in df_base['experience']:
    if exp_data is None:
        exp_list.append(None)
        continue

    exp_list.append(exp_data.get('id'))

# получение названия города работы

city_list = []

for area_data in df_base['area']:
    if area_data is None:
        city_list.append(None)
        continue

    city_list.append(area_data.get('name'))

# получение скиллов

skills_list = []

for vacancy_id in df_base['id']:
    sleep(0.1)
    response = requests.get(f"https://api.hh.ru/vacancies/{vacancy_id}")
    vacancy_data = response.json()

    skills = [skill['name'] for skill in vacancy_data.get('key_skills', [])]
    skills_list.append(', '.join(skills).lower() if skills else None)

# помещаем все в отдельный датафрейм для сохранения в sql

df = pd.DataFrame({'id' : df_base['id'],
                   'title' : df_base['name'],
                   'salary_min' : salary_min_list,
                   'salary_max' : salary_max_list,
                   'salary_avg' : salary_avg_list,
                   'city' : city_list,
                   'experience' : exp_list,
                   'skills' : skills_list,
                   'published_at' : pd.to_datetime(df_base['published_at'], utc=True)})

df = df.drop_duplicates(subset=['id'])

# фильтруем дату так, чтобы сохранить вакансии за последние 30 дней

min_date = datetime.now(timezone.utc) - timedelta(days=30)
df = df[df['published_at'] >= min_date]

# выводим полученный результат

with pd.option_context('display.max_columns', None,
                       'display.width', None):
    print(df.head())

# сохраняем в sql

engine = create_engine('sqlite:///hh_vacancies.db')
df.to_sql('hh_vacancies', con=engine, if_exists='replace', index=False)