import sqlite3
import pandas as pd
from collections import Counter
import matplotlib.pyplot as plt
from wordcloud import WordCloud

# подключаем результаты из заданий 1 - 3

conn = sqlite3.connect('hh_vacancies.db')
cursor = conn.cursor()

# 4 - 5

# средняя зп

sql_query = """
    SELECT AVG(salary_avg) 
    FROM hh_vacancies
    WHERE 
        salary_avg IS NOT NULL
        AND salary_avg BETWEEN 30000 AND 1000000
 """
cursor.execute(sql_query)
average_salary = cursor.fetchall()
print(round(*average_salary[0]))

# гистограмма распределения средней зп

sql_query = """
    SELECT salary_avg 
    FROM hh_vacancies
    WHERE 
        salary_avg IS NOT NULL
        AND salary_avg BETWEEN 30000 AND 1000000
 """
cursor.execute(sql_query)
avg_salary_rows = cursor.fetchall()
data = [float(row[0]) for row in avg_salary_rows]

plt.hist(data, bins=10, edgecolor='black')
plt.title('Распределение средней заработной платы')
plt.xlabel('Заработная плата, рубли')
plt.ylabel('Количество предложений')
plt.savefig('results/avg_salary_dist')
plt.close()

# медиана зп

df = pd.read_sql("""
    SELECT salary_avg 
    FROM hh_vacancies
    WHERE 
        salary_avg IS NOT NULL 
        AND salary_avg BETWEEN 30000 AND 1000000
""", conn)
median_salary = df["salary_avg"].median()
print(median_salary)

# топ-10 городов по количеству вакансий

sql_query = """
    SELECT city, COUNT(city) as cnt
    FROM hh_vacancies
    GROUP BY city
    ORDER BY cnt DESC
    LIMIT 10
 """
cursor.execute(sql_query)
top_10_cities = cursor.fetchall()
print(top_10_cities)

# круговая диаграмма доли вакансий по городам

vals = []
labels = []
for i in top_10_cities[:5]:
    vals.append(i[1])
    labels.append(i[0])

plt.pie(vals, labels=labels)
plt.title("Распределение количества вакансий по городам")
plt.xlabel("")
plt.ylabel("")
plt.savefig('results/pie_chart_vacancy_city')
plt.close()

# топ-15 самых востребованных навыков

sql_query = """
    SELECT skills
    FROM hh_vacancies
    WHERE skills IS NOT NULL
 """
cursor.execute(sql_query)
skills_rows = cursor.fetchall()

skill_counter = Counter()
for row in skills_rows:
    skills = [skill.strip() for skill in row[0].split(',')]
    skill_counter.update(skills)

top_skills = skill_counter.most_common(15)
print(top_skills)

# вордклауд 15 самых востребованных скиллов

wc = WordCloud(
    width=800,
    height=400,
    background_color='white',
    max_words=15,
    colormap='viridis',
    prefer_horizontal=0.9
).generate_from_frequencies(dict(top_skills))

plt.figure(figsize=(12, 6))
plt.imshow(wc, interpolation='bilinear')
plt.axis('off')
plt.title('Топ-15 навыков для Python-разработчиков', fontsize=18, pad=20)
plt.savefig('results/skills_wordcloud.png')
plt.close()

# столбчатая диаграмма востребованности навыков

vals = []
labels = []
for i in top_skills:
    vals.append(i[1])
    labels.append('\n'.join(i[0].split(' ')))

plt.bar(labels, vals, edgecolor='black')
plt.title('Столбчатая диаграмма востребованных навыков')
plt.xlabel('Навык')
plt.xticks(
    rotation=45,
    ha='right',
    fontsize=6
)
plt.ylabel('Сколько раз встречался')
plt.savefig('results/skills_diagram.png')
plt.close()

# распределение вакансий по опыту работы

sql_query = """
    SELECT experience, COUNT(experience)
    FROM hh_vacancies
    GROUP BY experience
 """
cursor.execute(sql_query)
exp_distribution = cursor.fetchall()
print(exp_distribution) # похоже на экспоненциальное