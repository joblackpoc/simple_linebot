# linecontrolbot/security.py
import os
from pathlib import Path

def get_secret_key():
    # Try to get from environment, fallback to file, or generate new
    key = os.getenv('DJANGO_SECRET_KEY')
    if key:
        return key
    
    key_file = Path(__file__).parent / 'secret_key.txt'
    if key_file.exists():
        return key_file.read_text().strip()
    
    from django.core.management.utils import get_random_secret_key
    new_key = get_random_secret_key()
    key_file.write_text(new_key)
    return new_key