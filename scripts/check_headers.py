import sys
import requests

BASE_URL = "http://127.0.0.1:8080"

REQUIRED_HEADERS = [
    "X-Content-Type-Options",
    "X-Frame-Options",
    "Referrer-Policy",
    "Content-Security-Policy",
]

def main():
    session = requests.Session()

    # 1. Check login page headers
    login_resp = session.get(f"{BASE_URL}/login", timeout=5)
    login_resp.raise_for_status()

    # 2. Authenticate as seeded student
    auth_resp = session.post(
        f"{BASE_URL}/login",
        data={"username": "alice", "password": "AliceLab!23"},
        allow_redirects=True,
        timeout=5,
    )
    auth_resp.raise_for_status()

    if "Your Invoices" not in auth_resp.text:
        print("ERROR: Login did not reach dashboard.")
        sys.exit(1)

    # 3. Audit response headers on /dashboard
    missing = [h for h in REQUIRED_HEADERS if h not in auth_resp.headers]

    print(f"Target: {BASE_URL}/dashboard (HTTP {auth_resp.status_code})")
    print("Present headers:")
    for h in REQUIRED_HEADERS:
        if h in auth_resp.headers:
            print(f"  [OK] {h}: {auth_resp.headers[h]}")
        else:
            print(f"  [MISSING] {h}")

    sys.exit(1 if missing else 0)

if __name__ == "__main__":
    main()