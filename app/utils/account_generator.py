import random
import uuid

def generate_account_number() -> str:
    """Generate a 12‑digit numeric account number.
    Collisions are extremely unlikely; if needed you can add a check
    against the DB and regenerate.
    """
    return "".join(str(random.randint(0, 9)) for _ in range(12))

def generate_customer_id() -> str:
    """Generate a UUID4 string to act as a customer identifier."""
    return str(uuid.uuid4())
