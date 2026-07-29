import hashlib
import random

def generate_key(password):

    key = hashlib.sha256(password.encode()).hexdigest()

    return int(key,16)


def seed_random(password):

    key = generate_key(password)

    random.seed(key)