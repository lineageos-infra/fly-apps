import os
import sys
import time
from pathlib import Path

import jwt
import requests
import yaml

API = "https://api.github.com"


def request(method, path, token, **kwargs):
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    response = requests.request(method, API + path, headers=headers, timeout=30, **kwargs)
    response.raise_for_status()
    return response.json() if response.content else {}


def installation_token(repo):
    now = int(time.time())
    key = Path("private-key.pem").read_text()
    payload = {"iat": now - 60, "exp": now + 540, "iss": "6358688"}
    app_token = jwt.encode(payload, key, algorithm="RS256")
    installation = request("GET", f"/repos/{repo}/installation", app_token)
    path = f"/app/installations/{installation['id']}/access_tokens"
    return request("POST", path, app_token)["token"]


def run(config_path):
    config = yaml.safe_load(Path(config_path).read_text())
    for entry in config["repos"]:
        repo = entry["repo"]
        try:
            token = installation_token(repo)
        except Exception as error:
            print(f"FAIL {repo}: {error}", flush=True)
            continue
        for workflow in entry["workflows"]:
            body = {"ref": entry.get("ref", "main")}
            try:
                request("POST", f"/repos/{repo}/actions/workflows/{workflow}/dispatches", token, json=body)
                print(f"OK {repo} {workflow}", flush=True)
            except Exception as error:
                print(f"FAIL {repo} {workflow}: {error}", flush=True)


if __name__ == "__main__":
    config_path = sys.argv[1] if len(sys.argv) > 1 else "config.yml"
    while True:
        started = time.monotonic()
        try:
            run(config_path)
        except Exception as error:
            print(f"FAIL {config_path}: {error}", flush=True)
        time.sleep(max(0, 3600 - (time.monotonic() - started)))
