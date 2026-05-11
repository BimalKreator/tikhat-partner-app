import os
from types import SimpleNamespace
import requests


class _Response:
    def __init__(self, status_code: int, body: str = ""):
        self.status_code = status_code
        self.body = body


class _SendPost:
    def __init__(self, api_key: str):
        self.api_key = api_key

    def post(self, request_body: dict):
        status_code, body = _send_brevo_request(self.api_key, request_body or {})
        return _Response(status_code=status_code, body=body)


class SendGridAPIClient:
    """
    Compatibility shim for legacy SendGrid usage that forwards to Brevo.
    Supports:
      - sg.send(message)
      - sg.client.mail.send.post(request_body=mail.get())
    """

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.getenv("BREVO_API_KEY", "")
        self.client = SimpleNamespace(
            mail=SimpleNamespace(
                send=_SendPost(self.api_key)
            )
        )

    def send(self, message):
        payload = message.get() if hasattr(message, "get") else message
        status_code, body = _send_brevo_request(self.api_key, payload or {})
        return _Response(status_code=status_code, body=body)


def _send_brevo_request(api_key: str, payload: dict) -> tuple[int, str]:
    brevo_api_key = os.getenv("BREVO_API_KEY") or api_key
    if not brevo_api_key:
        return 401, "BREVO_API_KEY missing"

    sender = payload.get("from") or payload.get("sender") or {}
    sender_email = sender.get("email") or os.getenv("BREVO_FROM_EMAIL")
    sender_name = sender.get("name") or "Tikhat Foods"
    if not sender_email:
        return 401, "BREVO_FROM_EMAIL missing"

    data = {
        "sender": {"name": sender_name, "email": sender_email},
        "subject": payload.get("subject", ""),
        "htmlContent": payload.get("htmlContent", "")
    }

    to_list = payload.get("to") or []
    if to_list:
        data["to"] = to_list
    else:
        return 400, "No recipient provided"

    attachments = payload.get("attachment") or []
    if attachments:
        data["attachment"] = attachments

    try:
        response = requests.post(
            "https://api.brevo.com/v3/smtp/email",
            headers={
                "accept": "application/json",
                "api-key": brevo_api_key,
                "content-type": "application/json"
            },
            json=data,
            timeout=15
        )
        return response.status_code, response.text
    except Exception as exc:
        return 500, str(exc)

