"""Create secrets on the target host, without printing or overwriting them."""
import argparse
import os
from pathlib import Path
import secrets
from urllib.parse import urlsplit

parser = argparse.ArgumentParser()
parser.add_argument("--public-url", required=True, help="Approved HTTPS origin of this gateway")
args = parser.parse_args()
url = urlsplit(args.public_url)
if url.scheme != "https" or not url.netloc or url.username or url.password or url.query or url.fragment or url.path not in ("", "/"):
    parser.error("Use an HTTPS origin without path, credentials, query or fragment")
origin = args.public_url.rstrip("/")
target = Path(__file__).resolve().parent / ".env"
values = {
    "INITIAL_PASSWORD": secrets.token_urlsafe(32),
    "API_KEY_SECRET": secrets.token_hex(32),
    "STORAGE_ENCRYPTION_KEY": secrets.token_hex(32),
    "BASE_URL": origin,
    "NEXT_PUBLIC_BASE_URL": origin,
    "OMNIROUTE_PUBLIC_BASE_URL": origin,
}
with os.fdopen(os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as handle:
    handle.write("\n".join(f"{key}={value}" for key, value in values.items()) + "\n")
print("Created private .env. Store it securely; do not commit or paste its contents into chat.")
