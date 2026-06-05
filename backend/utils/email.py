"""
Email utilities (placeholder - implement with your preferred email service)
For production, use a service like:
- SMTP (built-in)
- SendGrid
- Mailgun
- AWS SES
"""
import logging
from typing import Optional
from config.settings import settings

logger = logging.getLogger(__name__)


async def send_verification_email(email: str, code: str) -> bool:
    """
    Send verification email with code.
    This is a placeholder - implement with your email service.
    """
    logger.info(f"Verification email would be sent to {email} with code: {code}")
    logger.warning("Email sending is not implemented. Please configure an email service.")
    
    # In production, implement something like:
    # from sendgrid import SendGridAPIClient
    # from sendgrid.helpers.mail import Mail
    # 
    # message = Mail(
    #     from_email='noreply@mutualaid.local',
    #     to_emails=email,
    #     subject='Verify Your Mutual Aid Account',
    #     html_content=f'Your verification code is: <strong>{code}</strong>'
    # )
    # try:
    #     sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
    #     response = sg.send(message)
    #     return response.status_code == 202
    # except Exception as e:
    #     logger.error(f"Failed to send email: {e}")
    #     return False
    
    return True  # Pretend it worked for development


async def send_password_reset_email(email: str, token: str) -> bool:
    """
    Send password reset email with token.
    """
    reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"
    logger.info(f"Password reset email would be sent to {email} with URL: {reset_url}")
    logger.warning("Email sending is not implemented. Please configure an email service.")
    
    return True  # Pretend it worked for development


async def send_notification_email(
    email: str,
    subject: str,
    message: str
) -> bool:
    """
    Send a notification email.
    """
    logger.info(f"Notification email to {email}: {subject}")
    logger.warning("Email sending is not implemented. Please configure an email service.")
    
    return True  # Pretend it worked for development
