import json
import os
import smtplib
from email.mime.text import MIMEText
from urllib import request


class AlertService:
    """Dispatches CRITICAL fraud and pipeline failure alerts to Slack, Webhook, or Email."""

    @staticmethod
    def _post_json(url: str, payload: dict) -> None:
        if not url:
            return
        try:
            data = json.dumps(payload).encode("utf-8")
            req = request.Request(
                url,
                data=data,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with request.urlopen(req, timeout=5):
                pass
        except Exception as exc:
            print(f"[AlertService] Webhook error ({url}): {exc}")

    @staticmethod
    def _send_email(subject: str, body: str) -> None:
        host = os.getenv("SMTP_HOST", "")
        port = int(os.getenv("SMTP_PORT", "587"))
        user = os.getenv("SMTP_USER", "")
        password = os.getenv("SMTP_PASSWORD", "")
        to_addr = os.getenv("ALERT_EMAIL_TO", "")

        if not (host and user and password and to_addr):
            return

        try:
            msg = MIMEText(body)
            msg["Subject"] = subject
            msg["From"] = user
            msg["To"] = to_addr
            with smtplib.SMTP(host, port, timeout=10) as server:
                server.starttls()
                server.login(user, password)
                server.sendmail(user, [to_addr], msg.as_string())
        except Exception as exc:
            print(f"[AlertService] Email error: {exc}")

    @classmethod
    def send_critical_fraud_alert(cls, execution_id: str, critical_rows: list[dict]) -> None:
        if not critical_rows:
            return

        count = len(critical_rows)
        sample = critical_rows[0]
        amount = float(sample.get("transaction_amount") or 0)
        message = (
            f"🚨 *DataVault CRITICAL Fraud Alert* ({execution_id})\n"
            f"*{count}* critical transaction(s) flagged (>= ₹3,00,000).\n"
            f"Top example: `{sample.get('transaction_id')}` — ₹{amount:,.2f} "
            f"(Customer: `{sample.get('customer_id')}`)"
        )

        cls._post_json(os.getenv("SLACK_WEBHOOK_URL", ""), {"text": message})
        cls._post_json(
            os.getenv("ALERT_WEBHOOK_URL", ""),
            {
                "event": "CRITICAL_FRAUD_FLAGGED",
                "execution_id": execution_id,
                "count": count,
                "sample": sample,
            },
        )
        cls._send_email(
            subject=f"[DataVault] {count} CRITICAL Fraud Alert(s) — {execution_id}",
            body=message.replace("*", "").replace("`", ""),
        )

    @classmethod
    def send_pipeline_failure_alert(cls, execution_id: str, error_message: str) -> None:
        message = (
            f"❌ *DataVault Pipeline Failed* ({execution_id})\n"
            f"Error: `{error_message}`"
        )

        cls._post_json(os.getenv("SLACK_WEBHOOK_URL", ""), {"text": message})
        cls._post_json(
            os.getenv("ALERT_WEBHOOK_URL", ""),
            {
                "event": "PIPELINE_FAILED",
                "execution_id": execution_id,
                "error": error_message,
            },
        )
        cls._send_email(
            subject=f"[DataVault] Pipeline FAILED — {execution_id}",
            body=message.replace("*", "").replace("`", ""),
        )
