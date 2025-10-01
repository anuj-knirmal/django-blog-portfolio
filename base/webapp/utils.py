from django.core.mail import send_mail
from django.conf import settings


def send_contact_mail(username, message, email,mobile):
    from_email = settings.EMAIL_HOST_USER
    recipient_list = ['anujkumarnirmal199@gmail.com']  

    # Combine all info into the email body
    full_message = f"""
    You have a new message from your Blog contact form:

    Name: {username}
    Email: {email}

    Message:
    {message}
    Mobile:{mobile}
    """

    try:
        send_mail(
            subject=username,
            message=full_message,
            from_email=from_email,
            recipient_list=recipient_list,
            fail_silently=False  # Good for debugging, will raise exceptions
        )
        print("Email sent successfully!")
    except Exception as e:
        print("Error sending email:", e)
