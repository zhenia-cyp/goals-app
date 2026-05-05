from aiosmtplib import send
from email.message import EmailMessage
from sqlalchemy.orm import sessionmaker
from core.config import settings
from celery import Celery
import asyncio
from celery.schedules import crontab
from sqlalchemy import select, func
from db.database import engine
from models import User, Goal, Step
from schemas.goal import StepStatus
from collections import defaultdict

app = Celery(
        "celery_tasks",
        backend='redis://redis:6379/0',
        broker='redis://redis:6379/0'
    )

Session = sessionmaker(bind=engine)




@app.task
def email_send(to_email: str, subject: str, body: str):
    """this function sends an email"""
    msg = EmailMessage()
    msg["From"] = settings.SMTP_USER
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.add_alternative(body, subtype="html")
    # msg.set_content(body)
    try:
        asyncio.run( send(
            msg,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USER,
            password=settings.SMTP_PASSWORD,
            start_tls=True
        ))
        return {"status": "true"}
    except Exception as e:
        return {"status": "Failed to send email", "error": str(e)}


@app.task
def send_step_status_reminders():
    session = Session()
    try:
        users = session.execute(
            select(User).join(Goal, User.id == Goal.user_id).distinct()
        ).scalars().all()

        for user in users:
            all_steps_status = session.execute(
                select(Goal.text, Step.status, func.count())
                .join(Step, Goal.id == Step.goal_id)
                .where(Goal.user_id == user.id)
                .group_by(Goal.text, Step.status)
            ).all()

            if not all_steps_status:
                continue

            goals_data = defaultdict(lambda: defaultdict(int))
            for goal_text, status, count in all_steps_status:
                goals_data[goal_text][status] = count

            if goals_data:
                email_body = f"""
                <!DOCTYPE html>
                <html>
                <head>
                    <meta charset="UTF-8">
                    <title>Статус ваших цілей</title>
                </head>
                <body>
                    <h2>Привіт, {user.firstname}!</h2>
                    <p>Ось оновлена інформація про ваші цілі:</p>
                    <ul>
                """

                for goal_text, status_counts in goals_data.items():
                    if sum(status_counts.values()) > 0:
                        email_body += f"""
                        <li><b>{goal_text}</b>:
                        <ul>
                            {''.join(f'<li><b>{status}:</b> {count}</li>' for status, count in status_counts.items())}
                        </ul>
                        </li>
                        """

                email_body += """
                    </ul>
                    <p>Не забувайте про свої цілі!</p>
                    <p>Goal web app</p>
                </body>
                </html>
                """
                email_send.delay(user.email, "Статус ваших цілей", email_body)

    except Exception as e:
        print(f"Failed to send reminders: {e}")
    finally:
        session.close()


greeting_email_body: str = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Email</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                margin: 0;
                padding: 0;
                background-color: #f4f4f4;
            }}
            .container {{
                max-width: 600px;
                margin: 20px auto;
                background: #ffffff;
                padding: 20px;
                border-radius: 10px;
                box-shadow: 0px 0px 10px rgba(0, 0, 0, 0.1);
            }}
            .header {{
                text-align: center;
                font-size: 24px;
                font-weight: bold;
                color: #333;
            }}
            .content {{
                font-size: 16px;
                color: #555;
                line-height: 1.6;
            }}
            .button {{
                display: block;
                width: 200px;
                text-align: center;
                background: #007bff;
                color: white;
                text-decoration: none;
                padding: 10px;
                border-radius: 5px;
                margin: 20px auto;
            }}
            .footer {{
                text-align: center;
                font-size: 14px;
                color: #777;
                margin-top: 20px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">Welcome to Our Service!</div>
            <div class="content">
                <p>Hello [Name],</p>
                <p>Thank you for signing up. We are excited to have you on board.</p>
                <p>Click the button below to get started:</p>
                <a href="#" class="button">Get Started</a>
                <p>If you have any questions, feel free to reply to this email.</p>
            </div>
            <div class="footer">
                &copy; 2025 Your Company | Unsubscribe
            </div>
        </div>
    </body>
    </html>
"""


app.conf.beat_schedule = {
    'send-step-status-reminders-daily': {
        'task': 'celery_tasks.tasks.send_step_status_reminders',
        'schedule': crontab( minute='*/5'),
    },
}
