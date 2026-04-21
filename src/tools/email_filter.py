import re

def is_personal_email(email: str) -> bool:
    """
    Returns True if the email looks like a personal email, False if it is a generic/role-based email.
    """
    generic_prefixes = [
        "info", "sales", "contact", "support", "hello", "admin", "webmaster",
        "enquiries", "marketing", "billing", "press", "careers", "jobs", "office"
    ]

    # Check if the email is valid
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        return False

    local_part = email.split('@')[0].lower()

    if local_part in generic_prefixes:
        return False

    return True

def extract_emails(text: str) -> list[str]:
    """
    Extracts all email addresses from a given text string.
    """
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    emails = re.findall(email_pattern, text)
    # Deduplicate while preserving order
    return list(dict.fromkeys(emails))

def get_best_personal_emails(text: str) -> list[str]:
    """
    Extracts all emails from text and returns only the ones that pass the personal filter.
    """
    all_emails = extract_emails(text)
    return [email for email in all_emails if is_personal_email(email)]
