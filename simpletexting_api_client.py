#!/usr/bin/env python3
"""SimpleTexting API client with auto token rotation and CSRF handling.

Usage:
    python3 simpletexting_api_client.py <access-jwt> <refresh-uuid>

The script rotates tokens, gets a CSRF token, and makes test API calls.
Saves the rotated session to /opt/data/simpletexting_session.json for reuse.
"""

import requests
import json
import sys
from pathlib import Path

BASE = "https://app2.simpletexting.com"
SESSION_FILE = Path("/opt/data/simpletexting_session.json")


def rotate_tokens(session, access, refresh):
    """Rotate tokens via /auth-rest/rotate-tokens. Returns (new_access, new_refresh)."""
    resp = session.post(
        f"{BASE}/auth-rest/rotate-tokens",
        cookies={"st-auth-access": access, "st-auth-refresh": refresh},
    )
    if resp.status_code != 200:
        print(f"Rotate failed: {resp.status_code} {resp.text[:200]}")
        return None, None

    # Extract new tokens from Set-Cookie headers
    new_access = None
    new_refresh = None
    set_cookie_header = resp.headers.get("set-cookie", "")
    # requests library may join multiple Set-Cookie with commas
    for part in set_cookie_header.split(","):
        part = part.strip()
        if part.startswith("st-auth-access="):
            new_access = part.split(";")[0].split("=", 1)[1]
        elif part.startswith("st-auth-refresh="):
            new_refresh = part.split(";")[0].split("=", 1)[1]

    print(f"  Rotated: access={'✓' if new_access else '✗'} refresh={'✓' if new_refresh else '✗'}")
    return new_access, new_refresh


def get_csrf(session, access, refresh):
    """Get CSRF token via PUT /rest/csrf-token."""
    resp = session.put(
        f"{BASE}/rest/csrf-token",
        cookies={"st-auth-access": access, "st-auth-refresh": refresh},
    )
    if resp.status_code == 200:
        try:
            data = resp.json()
            csrf = data.get("id", "")
            print(f"  CSRF token: {csrf[:20]}...")
            return csrf
        except Exception:
            pass
    print(f"  CSRF failed: {resp.status_code} {resp.text[:100]}")
    return None


def api_call(session, access, refresh, csrf, method, path, json_body=None):
    """Make an authenticated API call to /rest/*."""
    headers = {"X-CSRF-Token": csrf} if csrf else {}
    cookies = {"st-auth-access": access, "st-auth-refresh": refresh}
    url = f"{BASE}{path}"

    if method == "GET":
        resp = session.get(url, cookies=cookies, headers=headers)
    elif method == "POST":
        resp = session.post(url, cookies=cookies, headers=headers, json=json_body)
    elif method == "PUT":
        resp = session.put(url, cookies=cookies, headers=headers, json=json_body)
    else:
        resp = session.request(method, url, cookies=cookies, headers=headers, json=json_body)

    return resp


def full_flow(access, refresh):
    """Complete flow: rotate → csrf → test API calls."""
    session = requests.Session()

    # 1. Rotate tokens (required — access tokens expire in 60s)
    access, refresh = rotate_tokens(session, access, refresh)
    if not access:
        return None

    # 2. Get CSRF token
    csrf = get_csrf(session, access, refresh)
    if not csrf:
        return None

    # 3. Test API calls
    endpoints = [
        ("GET", "/rest/tenant/display-info"),
        ("GET", "/rest/lists"),
        ("GET", "/rest/subscribers/counters"),
        ("GET", "/rest/tenant/tenant-phones"),
    ]

    results = {}
    for method, path in endpoints:
        resp = api_call(session, access, refresh, csrf, method, path)
        results[path] = {"status": resp.status_code, "body": resp.text[:500]}
        print(f"  {method} {path} → {resp.status_code}")

    return {"access": access, "refresh": refresh, "csrf": csrf, "results": results}


if __name__ == "__main__":
    if len(sys.argv) < 3:
        # Try loading from saved session
        if SESSION_FILE.exists():
            saved = json.loads(SESSION_FILE.read_text())
            access = saved["access"]
            refresh = saved["refresh"]
            print("Loaded saved session.")
        else:
            print("Usage: python3 simpletexting_api_client.py <st-auth-access-JWT> <st-auth-refresh-UUID>")
            print("Or save tokens to /opt/data/simpletexting_session.json as {\"access\":\"...\",\"refresh\":\"...\"}")
            sys.exit(1)
    else:
        access = sys.argv[1]
        refresh = sys.argv[2]

    print("=== SimpleTexting API Full Flow ===")
    result = full_flow(access, refresh)

    if result:
        SESSION_FILE.write_text(json.dumps({
            "access": result["access"],
            "refresh": result["refresh"],
        }))
        print(f"\n✅ Session saved to {SESSION_FILE}")
        for path, r in result["results"].items():
            print(f"  {path}: {r['status']}")
            if r["body"]:
                try:
                    parsed = json.loads(r["body"])
                    if isinstance(parsed, dict):
                        print(f"    keys: {list(parsed.keys())[:10]}")
                    elif isinstance(parsed, list):
                        print(f"    {len(parsed)} items")
                except Exception:
                    print(f"    {r['body'][:100]}")
    else:
        print("\n❌ Flow failed — tokens likely expired.")
        sys.exit(1)
