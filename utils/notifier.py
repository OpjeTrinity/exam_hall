"""Notification utilities for ExamHall Pro."""


def format_absence_message(student_name, roll_number, subject_name, exam_date, exam_time, hall_name, institution="Your Institution"):
    """Format the absence notification message."""
    return (
        f"Dear Parent,\n\n"
        f"This is to inform you that your ward {student_name} "
        f"(Roll No: {roll_number}) was ABSENT for the "
        f"{subject_name} examination held on {exam_date} at {exam_time} "
        f"in {hall_name}.\n\n"
        f"Please contact the examination cell for further details.\n\n"
        f"Regards,\n"
        f"Examination Cell\n"
        f"{institution}"
    )


def send_email_notification(to_email, subject, message):
    """
    Send an email notification.
    For localhost demo, this just logs to console.
    In production, configure SMTP settings.
    """
    print(f"\n{'='*50}")
    print(f"  EMAIL NOTIFICATION")
    print(f"{'='*50}")
    print(f"  To:      {to_email}")
    print(f"  Subject: {subject}")
    print(f"  Message:")
    for line in message.split('\n'):
        print(f"    {line}")
    print(f"{'='*50}\n")

    # Return True to indicate success (simulated)
    return True


def send_sms_notification(to_phone, message):
    """
    Send an SMS notification.
    For localhost demo, this just logs to console.
    In production, integrate with an SMS API (Twilio, etc.)
    """
    print(f"\n{'='*50}")
    print(f"  SMS NOTIFICATION")
    print(f"{'='*50}")
    print(f"  To:      {to_phone}")
    print(f"  Message:")
    for line in message.split('\n'):
        print(f"    {line}")
    print(f"{'='*50}\n")

    return True
