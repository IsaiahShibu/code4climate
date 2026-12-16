"""Run once on your computer to set up the login:  python3 setup_login.py

It makes a random committee password and secret key, and saves them in
.streamlit/secrets.toml. Git ignores that file, so it never goes on GitHub.
"""

import secrets
from pathlib import Path

FILE = Path(__file__).parent / ".streamlit" / "secrets.toml"

if FILE.exists():
    print(f"Already set up. Your committee password is in {FILE}")
else:
    password = secrets.token_hex(4)
    FILE.parent.mkdir(exist_ok=True)
    FILE.write_text(
        f'committee_password = "{password}"\ncode_key = "{secrets.token_hex(32)}"\n'
    )
    print("Login is ready.")
    print(f"Committee password: {password}")
    print(f"It is saved in {FILE}")
