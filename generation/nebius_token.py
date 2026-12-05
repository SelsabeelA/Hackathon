"""Exchange a Nebius service-account key pair for an IAM access token.

Needs in .env: NEBIUS_SA_ID, NEBIUS_PUBLIC_KEY_ID  (and private.pem in the repo root, git-ignored).
Usage: python generation/nebius_token.py   -> prints the access token's length only.
Written from memory of the Nebius docs (service-account JWT exchange); verify if it errors.
"""
import pathlib, time, uuid, json, urllib.parse, urllib.request
import jwt
from dotenv import dotenv_values

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = "https://auth.eu.nebius.com:443/oauth2/token/exchange"

def get_token():
    env = dotenv_values(ROOT / ".env")
    sa, kid = env["NEBIUS_SA_ID"], env["NEBIUS_PUBLIC_KEY_ID"]
    now = int(time.time())
    assertion = jwt.encode({"iss": sa, "sub": sa, "aud": "token-exchange.nebius.cloud",
                            "iat": now, "exp": now + 300, "jti": str(uuid.uuid4())},
                           (ROOT / "private.pem").read_text(), algorithm="RS256", headers={"kid": kid})
    body = urllib.parse.urlencode({
        "grant_type": "urn:ietf:params:oauth:grant-type:token-exchange",
        "requested_token_type": "urn:ietf:params:oauth:token-type:access_token",
        "subject_token": assertion,
        "subject_token_type": "urn:ietf:params:oauth:token-type:jwt"}).encode()
    return json.load(urllib.request.urlopen(urllib.request.Request(URL, body), timeout=30))["access_token"]

if __name__ == "__main__":
    print("access token obtained, length", len(get_token()))
