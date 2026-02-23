from flask import Flask, request
import subprocess

app = Flask(__name__)

@app.route('/send', methods=['POST'])
def send_mail():
    to = request.form.get('to')
    subject = request.form.get('subject')
    body = request.form.get('body')
    error = request.form.get('error')

    if not to or not subject or not body:
        return "Missing parameters", 400

    subprocess.run([
        "python",
        "C:/Users/ngadm/Downloads/send_mail.py",
        to,
        subject,
        body,
        error
    ])

    return "OK"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
