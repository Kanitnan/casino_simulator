"""auth.py - Store passwords as salted hashes (never the real password)."""
import hashlib
import hmac
import os

ITERATIONS = 100_000


def make_salt():
    return os.urandom(16).hex()


def hash_password(password, salt):
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), ITERATIONS
    )
    return digest.hex()


def verify_password(password, salt, expected_hash):
    return hmac.compare_digest(hash_password(password, salt), expected_hash)