import json
from openai import OpenAI
from core.config import settings
from openai.types.chat import ChatCompletionUserMessageParam

def get_plan_from_openai(document: dict):
    client = OpenAI(
        api_key=settings.OPENAI_API_KEY,
    )
    schedule_json = json.dumps(document["schedule"], indent=2, ensure_ascii=False)
    prompt = f""" 
                Ти допомагаєш користувачу досягти цілі шляхом створення конкретних кроків.
                На основі даних користувача сформуй список кроків (task list) і розподіли їх по доступних днях тижня та по різних тижнях у часі.
                
                Дані користувача:
                - Ціль: {document['goal']}
                - Початкова дата: {document['day']}.
                - Доступні дні тижня для роботи над ціллю: {document['days']}
                - Розклад для кожного дня тижня:{schedule_json}
                
                Правила:
                1. Створи логічну послідовність до 10 кроків для досягнення цілі.
                2. Рівномірно розподіли кроки по доступних днях, чергуючи їх через тиждень (наприклад: понеділок → середа → наступний понеділок → наступна середа і т.д.)
                3. Якщо кроків більше, ніж доступних днів тижня — продовж розподіл у наступні тижні.
                4. Для кожного кроку створи об'єкт у форматі JSON з такими полями:
                   - "title" — коротка назва кроку (наприклад, "Step 1: Назва кроку").
                   - "goal" — текст цілі: "{document['goal']}".
                   - "description" — короткий опис кроку (до 400 символів).
                   - "start_date" — точна дата старту (з урахуванням правильного дня тижня і тижня).
                   - "schedule" — об'єкт, який містить день тижня і час, наприклад:
                     {{
                       "Monday": {{
                         "from_time": "05:00",
                         "to_time": "19:00"
                       }}
                     }}
                5. Відповідність часу для кожного дня бери тільки з переданого розкладу {schedule_json}. Не вигадуй інший час.
                6. Перший крок має починатись у найближчий доступний день після дати старту {document['day']}.
                7. Кроки потрібно рівномірно розклаcти по вибраних днях тижня для експорту у google calendar.
                Якшо вибрано до прикладу Monday та Wednesday, то кроки мають кроки рівномірно розкладалися по вибраних днях тижня,
                і  щоб кожен наступний крок йшов на наступний тиждень поки усі кроки не будуть розставлені у google calendar.
                8. Важливо Поверни лише чистий масив JSON-об’єктів. Без пояснень, без ```json.
                """

    response = client.chat.completions.create(
        messages= [
            {
                "role": "user",
                "content": prompt,
            }
        ],
        model="gpt-4o",
    )
    steps = response.choices[0].message.content
    with open("openai_steps.json", "w", encoding="utf-8") as f:
        f.write(steps)
    return steps

