import os
import time
import requests

from dotenv import load_dotenv
from urllib.parse import urlencode
from http.server import HTTPServer, BaseHTTPRequestHandler
import webbrowser


load_dotenv()

CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")

REDIRECT_URI = "http://127.0.0.1:8888/callback"

SCOPES = (
    "user-read-private "
    "user-read-email "
    "playlist-modify-private "
    "playlist-modify-public"
)

access_token = None
refresh_token = None
expires_at = 0


class CallbackHandler(BaseHTTPRequestHandler):
    code = None

    def do_GET(self):
        if self.path.startswith("/callback"):
            query = self.path.split("?", 1)[1]

            params = {}

            for item in query.split("&"):
                key, value = item.split("=", 1)
                params[key] = value

            CallbackHandler.code = params.get("code")

            self.send_response(200)
            self.send_header(
                "Content-Type",
                "text/html"
            )
            self.end_headers()

            self.wfile.write(
                b"""
                <html>
                <body>
                <h2>Spotify connected!</h2>
                <p>You can close this window.</p>
                </body>
                </html>
                """
            )

    def log_message(self, format, *args):
        return


def get_access_token(force_login=False):
    global access_token
    global refresh_token
    global expires_at

    if not force_login and access_token and time.time() < expires_at - 60:
        return {
            "access_token": access_token,
            "token_type": "Bearer",
            "expires_in": int(
                expires_at - time.time()
            ),
            "refresh_token": refresh_token
        }

    if not CLIENT_ID or not CLIENT_SECRET:
        raise Exception(
            "SPOTIFY_CLIENT_ID atau "
            "SPOTIFY_CLIENT_SECRET belum ditemukan "
            "di file .env"
        )

    auth_url = "https://accounts.spotify.com/authorize"

    params = {
        "client_id": CLIENT_ID,
        "response_type": "code",
        "redirect_uri": REDIRECT_URI,
        "scope": SCOPES,
        "show_dialog": "true" if force_login else "false"
    }

    url = (
        auth_url
        + "?"
        + urlencode(params)
    )

    print("Connecting to Spotify...")

    CallbackHandler.code = None

    server = HTTPServer(
        ("127.0.0.1", 8888),
        CallbackHandler
    )

    webbrowser.open(url)

    while CallbackHandler.code is None:
        server.handle_request()

    code = CallbackHandler.code

    server.server_close()

    token_url = "https://accounts.spotify.com/api/token"

    response = requests.post(
        token_url,
        data={
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": REDIRECT_URI
        },
        auth=(
            CLIENT_ID,
            CLIENT_SECRET
        )
    )

    if response.status_code != 200:
        raise Exception(
            f"Spotify authentication failed: "
            f"{response.text}"
        )

    token_data = response.json()

    access_token = token_data["access_token"]
    refresh_token = token_data.get(
        "refresh_token"
    )

    expires_at = (
        time.time()
        + token_data["expires_in"]
    )

    return token_data


def get_current_user(access_token):
    url = "https://api.spotify.com/v1/me"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    response = requests.get(
        url,
        headers=headers
    )

    if response.status_code != 200:
        raise Exception(
            f"Failed to get Spotify profile: "
            f"{response.text}"
        )

    return response.json()


def clear_session():
    """Forget the app's in-memory Spotify session."""
    global access_token, refresh_token, expires_at
    access_token = None
    refresh_token = None
    expires_at = 0
