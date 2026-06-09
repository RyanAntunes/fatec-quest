import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from app.core.config import settings


class EmailService:
    def send_reset_password_email(self, to_email: str, token: str) -> None:
        reset_link = f"{settings.frontend_url}/reset-password?token={token}"
        self.send_password_reset_email(to_email, reset_link)

    @staticmethod
    def send_password_reset_email(to_email: str, reset_link: str) -> None:
        if not settings.smtp_host or not settings.smtp_user or not settings.smtp_password:
            print("SMTP não configurado. Link de recuperação:")
            print(reset_link)
            return

        from_email = settings.smtp_from_email or settings.smtp_user
        from_name = settings.smtp_from_name or "FATEC Quest"

        message = MIMEMultipart("alternative")
        message["Subject"] = "Recuperação de senha - FATEC Quest"
        message["From"] = f"{from_name} <{from_email}>"
        message["To"] = to_email

        text = f"""
Olá!

Recebemos uma solicitação para redefinir sua senha no FATEC Quest.

Acesse o link abaixo para criar uma nova senha:
{reset_link}

Este link expira em 30 minutos.

Se você não solicitou essa alteração, ignore este e-mail.
"""

        html = f"""
        <html>
          <body style="font-family: Arial, sans-serif; color: #0f172a;">
            <h2>Recuperação de senha</h2>
            <p>Recebemos uma solicitação para redefinir sua senha no <strong>FATEC Quest</strong>.</p>
            <p>Clique no botão abaixo para criar uma nova senha:</p>
            <p>
              <a href="{reset_link}"
                 style="background:#e30613;color:white;padding:12px 18px;text-decoration:none;border-radius:10px;display:inline-block;">
                Redefinir senha
              </a>
            </p>
            <p>Este link expira em 30 minutos.</p>
            <p>Se você não solicitou essa alteração, ignore este e-mail.</p>
          </body>
        </html>
        """

        message.attach(MIMEText(text, "plain", "utf-8"))
        message.attach(MIMEText(html, "html", "utf-8"))

        with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
            server.starttls()
            server.login(settings.smtp_user, settings.smtp_password)
            server.sendmail(from_email, to_email, message.as_string())