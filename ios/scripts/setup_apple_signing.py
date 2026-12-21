#!/usr/bin/env python3
"""
Self-provisioning App Store signing setup for Codemagic macOS runners.
Given `integrations: app_store_connect: codemagic` and `ios_signing: { certificates: [iphone-dist] }`:
1. Registers both `com.freedomfighter.readerspoems` and `com.freedomfighter.readerspoems.widget` Bundle IDs if missing.
2. Creates `IOS_APP_STORE` provisioning profiles for Apple Distribution certificate `UV32QNP69H` if missing.
3. Downloads both `.mobileprovision` payloads directly into `~/Library/MobileDevice/Provisioning Profiles/`
   so `xcode-project use-profiles` signs both the main app and the WidgetKit extension in one workflow run
   without manual profile fetching in the Codemagic web UI.
"""

import base64
import json
import os
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import jwt  # PyJWT, preinstalled with codemagic-cli-tools

CERT_ID = os.environ.get("CERT_ID", "UV32QNP69H")
TARGETS = [
    ("com.freedomfighter.readerspoems", "Readers Poems"),
    ("com.freedomfighter.readerspoems.widget", "Readers Poems Widget"),
]


def make_jwt() -> str:
    key_id = os.environ["APP_STORE_CONNECT_KEY_IDENTIFIER"]
    issuer_id = os.environ["APP_STORE_CONNECT_ISSUER_ID"]
    private_key = os.environ["APP_STORE_CONNECT_PRIVATE_KEY"]
    if os.path.isfile(private_key):
        private_key = Path(private_key).read_text(encoding="utf-8")
    now = int(time.time())
    payload = {
        "iss": issuer_id,
        "iat": now - 30,
        "exp": now + 900,
        "aud": "appstoreconnect-v1",
    }
    return jwt.encode(payload, private_key, algorithm="ES256", headers={"kid": key_id, "typ": "JWT"})


def asc_request(token: str, method: str, path: str, body: dict | None = None) -> dict:
    url = f"https://api.appstoreconnect.apple.com{path}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read().decode("utf-8")
        return json.loads(raw) if raw else {}


def ensure_bundle_id(token: str, identifier: str, name: str) -> str:
    q = urllib.parse.urlencode({"filter[identifier]": identifier, "filter[platform]": "IOS"})
    res = asc_request(token, "GET", f"/v1/bundleIds?{q}")
    for item in res.get("data", []):
        if item.get("attributes", {}).get("identifier") == identifier:
            print(f"Bundle ID exists: {identifier} -> {item['id']}")
            return item["id"]
    created = asc_request(token, "POST", "/v1/bundleIds", {
        "data": {
            "type": "bundleIds",
            "attributes": {
                "identifier": identifier,
                "name": name,
                "platform": "IOS",
            },
        }
    })
    bid = created["data"]["id"]
    print(f"Registered new Bundle ID: {identifier} -> {bid}")
    return bid


def ensure_and_install_profile(token: str, bundle_res_id: str, identifier: str, profiles_dir: Path) -> Path:
    profile_name = f"{identifier} app store"
    q = urllib.parse.urlencode({"filter[name]": profile_name, "filter[profileType]": "IOS_APP_STORE"})
    res = asc_request(token, "GET", f"/v1/profiles?{q}")
    active = [
        p for p in res.get("data", [])
        if p.get("attributes", {}).get("name") == profile_name
        and p.get("attributes", {}).get("profileState") == "ACTIVE"
    ]
    if active:
        prof = active[0]
        print(f"Found active profile: {profile_name} ({prof['id']})")
    else:
        for stale in res.get("data", []):
            if stale.get("attributes", {}).get("name") == profile_name:
                try:
                    asc_request(token, "DELETE", f"/v1/profiles/{stale['id']}")
                except Exception:
                    pass
        created = asc_request(token, "POST", "/v1/profiles", {
            "data": {
                "type": "profiles",
                "attributes": {
                    "name": profile_name,
                    "profileType": "IOS_APP_STORE",
                },
                "relationships": {
                    "bundleId": {"data": {"type": "bundleIds", "id": bundle_res_id}},
                    "certificates": {"data": [{"type": "certificates", "id": CERT_ID}]},
                },
            }
        })
        prof = created["data"]
        print(f"Created new profile: {profile_name} ({prof['id']})")

    attrs = prof["attributes"]
    uuid = attrs["uuid"]
    raw_bytes = base64.b64decode(attrs["profileContent"])
    out_path = profiles_dir / f"{uuid}.mobileprovision"
    out_path.write_bytes(raw_bytes)
    print(f"Installed profile {profile_name} -> {out_path} ({len(raw_bytes)} bytes)")
    return out_path


def main():
    token = make_jwt()
    profiles_dir = Path.home() / "Library" / "MobileDevice" / "Provisioning Profiles"
    profiles_dir.mkdir(parents=True, exist_ok=True)
    for identifier, name in TARGETS:
        bid = ensure_bundle_id(token, identifier, name)
        ensure_and_install_profile(token, bid, identifier, profiles_dir)


if __name__ == "__main__":
    main()
