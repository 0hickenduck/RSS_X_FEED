from datetime import datetime
import os

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def send_email(subject: str, body: str):
    """
    Sends an email using SMTP settings from environment variables.
    """
    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = os.getenv("SMTP_PORT")
    sender_email = os.getenv("SENDER_EMAIL")
    sender_password = os.getenv("SENDER_PASSWORD")
    receiver_email = os.getenv("RECEIVER_EMAIL")

    if not all([smtp_server, smtp_port, sender_email, sender_password, receiver_email]):
        print("[!] Email configuration missing. Skipping email.")
        return

    try:
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = receiver_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'markdown')) # Sending as markdown/plain text

        with smtplib.SMTP(smtp_server, int(smtp_port)) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)
        print(f"[*] Email sent to {receiver_email}")
    except Exception as e:
        print(f"[!] Failed to send email: {e}")

def send(content: str, level: str = "info"):
    """
    Sends a notification.
    Prints to console, saves to file, and optionally sends email.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    icon = "🔔" if level == "info" else "⚠️"
    
    # Console Output
    print(f"\n{icon} [NOTIFICATION] {timestamp}")
    print("-" * 40)
    print(content)
    print("-" * 40 + "\n")

    # Save to file
    report_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "latest_report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(f"# {icon} VibeFeed Report ({timestamp})\n\n")
        f.write(content)
    print(f"[*] Report saved to: {report_path}")

    # Send Email
    send_email(f"VibeFeed Digest - {timestamp}", content)
