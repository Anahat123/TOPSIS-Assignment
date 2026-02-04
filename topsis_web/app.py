from flask import Flask, render_template, request
import os
import re
import smtplib
from email.message import EmailMessage
import pandas as pd
import numpy as np

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
RESULT_FOLDER = "results"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULT_FOLDER, exist_ok=True)

# ---------- TOPSIS LOGIC ----------
def topsis(input_file, weights, impacts, output_file):

    data = pd.read_csv(input_file)
    matrix = data.iloc[:, 1:].astype(float)

    weights = list(map(float, weights.split(',')))
    impacts = impacts.split(',')

    if len(weights) != len(impacts) or len(weights) != matrix.shape[1]:
        raise ValueError("Weights and impacts count mismatch")

    for i in impacts:
        if i not in ['+', '-']:
            raise ValueError("Invalid impact")

    norm = matrix / np.sqrt((matrix ** 2).sum())
    weighted = norm * weights

    ideal_best, ideal_worst = [], []

    for i in range(len(impacts)):
        if impacts[i] == '+':
            ideal_best.append(weighted.iloc[:, i].max())
            ideal_worst.append(weighted.iloc[:, i].min())
        else:
            ideal_best.append(weighted.iloc[:, i].min())
            ideal_worst.append(weighted.iloc[:, i].max())

    dist_best = np.sqrt(((weighted - ideal_best) ** 2).sum(axis=1))
    dist_worst = np.sqrt(((weighted - ideal_worst) ** 2).sum(axis=1))

    score = dist_worst / (dist_best + dist_worst)
    data['Topsis Score'] = score
    data['Rank'] = score.rank(ascending=False).astype(int)

    data.to_csv(output_file, index=False)

# ---------- ROUTES ----------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/submit', methods=['POST'])
def submit():
    file = request.files['file']
    weights = request.form['weights']
    impacts = request.form['impacts']
    email = request.form['email']

    # Email validation
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        return "Invalid Email ID"

    input_path = os.path.join(UPLOAD_FOLDER, file.filename)
    output_path = os.path.join(RESULT_FOLDER, "result.csv")

    file.save(input_path)

    try:
        topsis(input_path, weights, impacts, output_path)
    except Exception as e:
        return str(e)

    # ---------- EMAIL ----------
    msg = EmailMessage()
    msg['Subject'] = "TOPSIS Result"
    msg['From'] = "yourgmail@gmail.com"
    msg['To'] = email
    msg.set_content("Attached is your TOPSIS result file.")

    with open(output_path, 'rb') as f:
        msg.add_attachment(
            f.read(),
            maintype='application',
            subtype='csv',
            filename='result.csv'
        )

    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
        server.login("abilling_be23@thapar.edu", "uihglnesxskpjxpx")
        server.send_message(msg)

    return "Result has been sent to your email."

if __name__ == '__main__':
    app.run(debug=True)
