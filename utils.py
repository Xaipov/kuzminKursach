import hashlib
import logging

logging.basicConfig(filename='operations.log', level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password: str, hashed: str) -> bool:
    return hash_password(password) == hashed

def log_action(action: str):
    logging.info(action)