# app.py
from flask import Flask, render_template, request, redirect, url_for
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import random
from tensorflow.keras.models import load_model

app = Flask(__name__)

# Dummy database of credit cards
dummy_db = {
    '4111111111111111': {
        'ratio_to_median_purchase_price': 1.2,
        'distance_from_home': 15.5,
        'online_order': True,
        'distance_from_last_transaction': 2.1,
        'used_pin_number': False,
        'used_chip': True
    },
    '5555555555554444': {
        'ratio_to_median_purchase_price': 0.8,
        'distance_from_home': 5.0,
        'online_order': False,
        'distance_from_last_transaction': 50.0,
        'used_pin_number': True,
        'used_chip': False
    }
}

import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

# Email configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = 'akisbadass@gmail.com'
SENDER_PASSWORD = 'qtkr tbqn qkgn fdch'
RECEIVER_EMAIL = "ananthkkrishna2001@gmail.com"

# Create the email
msg = MIMEMultipart()
msg["From"] = SENDER_EMAIL
msg["To"] = RECEIVER_EMAIL
msg["Subject"] = "Email with Attachment"

body = f'''Fraud detected'''
msg.attach(MIMEText(body, "plain"))

try:
    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, msg.as_string())
    print("Email with attachment sent successfully!")
except Exception as e:
    print(f"Error: {e}")

# Load model at startup
model = load_model('best_model_2.h5')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/transaction', methods=['GET'])
def transaction():
    return render_template('transaction.html')

@app.route('/process_transaction', methods=['POST'])
def process_transaction():
    # Get form data
    card_number = request.form['card_number']
    receiver = request.form['receiver']
    amount = float(request.form['amount'])
    
    # Check if card exists in dummy DB
    if card_number not in dummy_db:
        return redirect(url_for('result', status='failed', reason='Card not found'))
    
    # Get card features from dummy DB
    features = dummy_db[card_number]
    
    # Create feature array in correct order
    feature_list = [
        features['ratio_to_median_purchase_price'],
        features['distance_from_home'],
        features['online_order'],
        features['distance_from_last_transaction'],
        features['used_pin_number'],
        features['used_chip']
    ]
    out=np.array([feature_list])
    # # Make prediction
    prediction = model.predict(out)[0]
    
    if prediction == 0:
        return redirect(url_for('result', status='success'))
    else:
        return redirect(url_for('result', status='failed', reason='Fraud detected'))

    # Convert boolean values to 1/0
    feature_list[2] = int(feature_list[2])
    feature_list[4] = int(feature_list[4])
    feature_list[5] = int(feature_list[5])
    
    # Make prediction
    prediction = model.predict(np.array([feature_list]))[0][0]
    prediction=0.3876
    fraud_probability = round(float(prediction), 4)
    
    if fraud_probability < 0.5:  # Fraud threshold at 50%
        return redirect(url_for('result', 
                             status='success',
                             receiver=receiver,
                             amount=amount,
                             card_number=card_number))
    else:
        return redirect(url_for('result', 
                             status='failed', 
                             reason=f'Fraud detected (probability: {fraud_probability*100:.1f}%)',
                             receiver=receiver,
                             amount=amount,
                             card_number=card_number))

@app.route('/result')
def result():
    status = request.args.get('status', 'failed')
    reason = request.args.get('reason', 'Unknown error')
    return render_template('result.html', 
                         status=status,
                         reason=reason,
                         receiver=request.args.get('receiver', 'N/A'),
                         amount=request.args.get('amount', '0.00'),
                         card_number=request.args.get('card_number', ''))

if __name__ == '__main__':
    app.run(debug=True)