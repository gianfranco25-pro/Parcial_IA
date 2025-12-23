#!/usr/bin/env python3
"""
Generate correct bcrypt hash for password123
"""

import bcrypt

password = "password123"

# Generar hash
salt = bcrypt.gensalt(rounds=12)
hash_val = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

print(f"Password: {password}")
print(f"Generated Hash: {hash_val}")
print()

# Verify
result = bcrypt.checkpw(password.encode('utf-8'), hash_val.encode('utf-8'))
print(f"✅ Verification: {result}")
