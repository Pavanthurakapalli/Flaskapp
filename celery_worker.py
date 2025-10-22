import os
import smtplib
import ssl
from dotenv import load_dotenv
from celery import Celery
import random

load_dotenv()

MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465


celery_app = Celery('tasks', broker='redis://redis:6379/0',
                    backend='redis://redis:6379/0')


@celery_app.task
def send_welcome_email(user_email, username):

    if not MAIL_USERNAME or not MAIL_PASSWORD:
        print("--- [BACKGROUND TASK ERROR] MAIL_USERNAME or MAIL_PASSWORD is not set. Cannot send email. ---")
        return "Email sending failed due to missing configuration"
    
    sender_email = MAIL_USERNAME
    receiver_email = user_email

    subject = "welcome! to our flask application!"
    body = f"""
Hi {username},

Welcome to our platform! We're excited to have you join us.

Your registration was successful. You can now log in and start using the application.

Best regards,
The Flask API Team
"""
    
    message = f"Subject: {subject}\n\n{body}"

    try:
        context = ssl.create_default_context()

        print(f"--- [BACKGROUND TASK] connecting to SMTP server to send email to {user_email} ---")

        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, context=context) as server:
            server.login(sender_email, MAIL_PASSWORD)
            server.sendmail(sender_email,receiver_email, message.encode("utf-8"))

        print(f"--- [BACKGROUND TASK] Email successfully sent to {username} ({user_email}) ---")
        return f"Email sent to {user_email}"
    
    except Exception as e:
        print(f"--- [BACKGROUND TASK ERROR] Failed to send email to {user_email}. Error: {e} ---")
        return "Email sending failed"
    

@celery_app.task
def send_password_reset_otp_email(user_email):

    if not MAIL_USERNAME or not MAIL_PASSWORD:
        print("--- [BACKGROUND TASK ERROR] Mail credentials not set. ---")
        return f"Email sending failed"
    
    otp = str(random.randint(100000, 999999))

    sender_email = MAIL_USERNAME
    receiver_email = user_email

    subject = "Your Password Reset OTP"
    body = f"""
Hi,

Your One-Time Password (OTP) for resetting your password is: {otp}

This OTP will expire in 10 minutes.

If you did not request this, please ignore this email.

Best regards,
The Flask API Team
"""
    
    message = f"subject: {subject}\n\n{body}"

    try:
        context = ssl.create_default_context()
        print(f"--- [BACKGROUND TASK] Sending password reset OTP to {user_email} ---")

        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, context=context) as server:
            server.login(sender_email, MAIL_PASSWORD)
            server.sendmail(sender_email, receiver_email, message.encode("utf-8"))

        print(f"--- [BACKGROUND TASK] OTP email sent to {user_email} ---")

        return otp

    except Exception as e:
        print(f"--- [BACKGROUND TASK ERROR] Failed to send OTP email. Error: {e} ---")
        return None









    
