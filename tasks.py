def send_booking_confirmation(email: str, event_title: str):
    print(f"\n[TASK 1] EMAIL SENT to {email}: Confirmed for '{event_title}'")

def notify_event_update(emails: list, event_title: str):
    print(f"\n[TASK 2] NOTIFICATION SENT to {len(emails)} users: '{event_title}' has been updated.")