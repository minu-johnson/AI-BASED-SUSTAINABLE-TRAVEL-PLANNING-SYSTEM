from flask import Blueprint, request, jsonify
import random
import smtplib
from email.mime.text import MIMEText

auth_bp = Blueprint('auth', __name__)

# Temporary OTP storage (for demo)
email_otps = {}

# -----------------------
# Generate OTP
# -----------------------
def generate_otp():
    return str(random.randint(100000, 999999))


# -----------------------
# Send OTP Route
# URL: /api/auth/send-otp
# -----------------------
@auth_bp.route('/send-otp', methods=['POST'])

def send_otp():
    data = request.get_json()
    email = data.get('email')

    if not email:
        return jsonify({"message": "Email is required"}), 400

    otp = generate_otp()
    email_otps[email] = otp

    try:
        # 🔐 PUT YOUR GMAIL HERE
        sender_email = "nithakavalakkat156@gmail.com"
        sender_password = "onyhowuflgtjpnpx"

        msg = MIMEText(f"Your EcoVoyage OTP is: {otp}")
        msg['Subject'] = "EcoVoyage Email Verification OTP"
        msg['From'] = sender_email
        msg['To'] = email

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(sender_email, sender_password)
            server.send_message(msg)

        return jsonify({"message": "OTP sent successfully"}), 200

    except Exception as e:
        print("Email sending error:", e)
        return jsonify({"message": "Failed to send email"}), 500
    
    


# -----------------------
# Signup Route
# URL: /api/auth/signup
# -----------------------

@auth_bp.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()

    username = data.get('username')
    email = data.get('email').strip().lower()
    password = data.get('password')
    phone = data.get('phone')
    otp = data.get('otp')

    print("Email from frontend:", email)
    print("OTP from frontend:", otp)
    print("OTP stored in backend:", email_otps.get(email))

    if email not in email_otps:
        return jsonify({"error": "OTP not requested"}), 400

    if str(email_otps[email]) != str(otp):
        return jsonify({"error": "Invalid OTP"}), 400

    # OTP correct → create account (demo)
    print(f"User created: {username}, {email}")

    del email_otps[email]

    return jsonify({"message": "Account created successfully"}), 201

    # Remove OTP after successful verification
    