import random
import smtplib
from email.mime.text import MIMEText

# Temporary storage (for demo)
email_otps = {}

def generate_otp():
    return str(random.randint(100000, 999999))

def send_email_otp(email):
    otp = generate_otp()
    email_otps[email] = otp

    # Configure your Gmail
    sender_email = "yourgmail@gmail.com"
    sender_password = "your_app_password"

    msg = MIMEText(f"Your EcoVoyage OTP is: {otp}")
    msg['Subject'] = "EcoVoyage Email Verification OTP"
    msg['From'] = sender_email
    msg['To'] = email

    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
        server.login(sender_email, sender_password)
        server.send_message(msg)

    return otp

def verify_email_otp(email, otp):
    return email_otps.get(email) == otp
