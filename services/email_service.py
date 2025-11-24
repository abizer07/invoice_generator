import os
import base64
import requests
from core.config import settings

OUTLOOK_EMAIL = settings.OUTLOOK_EMAIL
TENANT_ID = settings.TENANT_ID
CLIENT_ID = settings.CLIENT_ID
CLIENT_SECRET = settings.CLIENT_SECRET

def get_access_token():
    url = f"https://login.microsoftonline.com/{TENANT_ID}/oauth2/v2.0/token"

    data = {
        "grant_type": "client_credentials",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "scope": "https://graph.microsoft.com/.default",
    }

    response = requests.post(url, data=data)
    response.raise_for_status()
    return response.json()["access_token"]

def send_invoice(email_to, pdf_path, subject="Your Invoice"):
    token = get_access_token()

    with open(pdf_path, "rb") as f:
        pdf_base64 = base64.b64encode(f.read()).decode("utf-8")

    message = {
        "message": {
            "subject": subject,
            "body": {
                "contentType": "Text",
                "content": "Dear Customer,\n\nPlease find your attached invoice.\n\nRegards,\n" + settings.COMPANY_NAME,
            },
            "toRecipients": [{"emailAddress": {"address": email_to}}],
            "attachments": [
                {
                    "@odata.type": "#microsoft.graph.fileAttachment",
                    "name": os.path.basename(pdf_path),
                    "contentType": "application/pdf",
                    "contentBytes": pdf_base64,
                }
            ],
        },
        "saveToSentItems": "true",
    }

    url = f"https://graph.microsoft.com/v1.0/users/{OUTLOOK_EMAIL}/sendMail"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    r = requests.post(url, headers=headers, json=message)

    if r.status_code in (200, 202):
        print(f"Email sent to {email_to}")
    else:
        print(f"Email failed: {r.status_code} {r.text}")
