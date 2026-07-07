"""
Utility to generate a bcrypt hash for config/auth_config.yaml.

Usage:
    python scripts/generate_password.py
"""
import bcrypt
import getpass


def main():
    pw = getpass.getpass("Enter the password to hash: ")
    hashed = bcrypt.hashpw(pw.encode(), bcrypt.gensalt())
    print("\nPaste this into config/auth_config.yaml under the user's `password` field:\n")
    print(hashed.decode())


if __name__ == "__main__":
    main()
