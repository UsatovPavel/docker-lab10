"""Generate local nginx settings from this deployment's resource inventory."""

import argparse
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--local-only", action="store_true", help="Generate only the local TLS certificate")
args = parser.parse_args()
generated = ROOT / "generated"
certs = generated / "certs"
certs.mkdir(parents=True, exist_ok=True)
certs.chmod(0o700)

if not args.local_only:
    state_path = ROOT / "state.json"
    if not state_path.exists():
        state_path = ROOT / "deployment.json"
    state = json.loads(state_path.read_text())
    lines = []
    for app in ("app1", "app2"):
        url = urlsplit(state["containers"][app]["url"])
        host = url.hostname or ""
        if url.scheme != "https" or not re.fullmatch(
            r"[a-z0-9-]+\.containers\.yandexcloud\.net", host
        ):
            raise ValueError(f"Unexpected endpoint for {app}: {url.geturl()}")
        lines.append(f"{app.upper()}_HOST={host}")
    (generated / "cloud.env").write_text("\n".join(lines) + "\n")

cert = certs / "localhost.crt"
key = certs / "localhost.key"
valid = cert.exists() and key.exists()
if valid:
    valid = subprocess.run(
        ["openssl", "x509", "-in", str(cert), "-noout", "-checkend", "86400"],
        capture_output=True,
    ).returncode == 0
if not valid:
    subprocess.run(
        [
            "openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
            "-days", "30", "-subj", "/CN=localhost",
            "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1",
            "-keyout", str(key), "-out", str(cert),
        ],
        check=True,
        capture_output=True,
    )
key.chmod(0o600)
if not args.local_only:
    print(f"nginx environment: {generated / 'cloud.env'}")
print(f"Local certificate: {cert}")
