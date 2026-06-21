"""
NEXUS Contact Backend
Flask server for contact form handling.
Deploy to Render.com free tier.
"""

import os
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Configuration
CONTACT_EMAIL = os.environ.get("CONTACT_EMAIL", "inoisrael2009@gmail.com")
SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", 587))
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASS = os.environ.get("SMTP_PASS", "")


def send_email(name, email, subject, message):
    """Send contact form submission via email."""
    if not SMTP_USER or not SMTP_PASS:
        # No SMTP configured — log to stdout (Render logs)
        print(f"[CONTACT FORM] From: {name} <{email}> | Subject: {subject}")
        print(f"Message: {message}")
        return True

    try:
        msg = MIMEMultipart()
        msg["From"] = SMTP_USER
        msg["To"] = CONTACT_EMAIL
        msg["Reply-To"] = email
        msg["Subject"] = f"[NEXUS Contact] {subject}"

        body = f"""
New contact form submission:

Name: {name}
Email: {email}
Subject: {subject}

Message:
{message}
"""
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.send_message(msg)

        return True
    except Exception as e:
        print(f"Email send failed: {e}")
        return False


@app.route("/api/contact", methods=["POST"])
def contact():
    """Handle contact form submission."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "error": "No data provided"}), 400

        name = data.get("name", "").strip()
        email = data.get("email", "").strip()
        subject = data.get("subject", "").strip()
        message = data.get("message", "").strip()

        # Validation
        if not all([name, email, subject, message]):
            return jsonify({"success": False, "error": "All fields are required"}), 400

        if "@" not in email or "." not in email:
            return jsonify({"success": False, "error": "Invalid email address"}), 400

        if len(message) > 5000:
            return jsonify({"success": False, "error": "Message too long"}), 400

        # Send email
        sent = send_email(name, email, subject, message)

        if sent:
            return jsonify({"success": True, "message": "Message sent successfully"})
        else:
            return jsonify({"success": False, "error": "Failed to send message"}), 500

    except Exception as e:
        print(f"Contact form error: {e}")
        return jsonify({"success": False, "error": "Server error"}), 500


@app.route("/api/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok", "service": "nexus-contact-backend"})


@app.route("/", methods=["GET"])
def index():
    """Root endpoint."""
    return jsonify({
        "service": "NEXUS Contact Backend",
        "version": "1.0.0",
        "endpoints": ["/api/contact", "/api/health"]
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
