#!/usr/bin/env python3
"""
Test bcrypt password checking
"""

import bcrypt

# Test password
password = "password123"
hash_val = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqJw5EZWp."

print(f"Password: {password}")
print(f"Hash: {hash_val}")
print()

try:
    # Test 1: Direct bcrypt
    result = bcrypt.checkpw(
        password.encode('utf-8'),
        hash_val.encode('utf-8')
    )
    print(f"✅ bcrypt.checkpw result: {result}")
except Exception as e:
    print(f"❌ Error with bcrypt.checkpw: {e}")
    import traceback
    traceback.print_exc()

print()

# Test 2: Using bcrypt.using method
try:
    result = bcrypt.checkpw(
        password.encode('utf-8'),
        hash_val.encode('utf-8')
    )
    print(f"✅ Direct checkpw result: {result}")
except Exception as e:
    print(f"❌ Error: {e}")
