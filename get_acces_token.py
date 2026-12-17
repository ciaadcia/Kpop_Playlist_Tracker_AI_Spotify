from spotify.auth import get_access_token

print("Connecting to Spotify...")

token_data = get_access_token()

print("\nSpotify connected!")
print("Access token received.")
print("Token type:", token_data["token_type"])
print("Expires in:", token_data["expires_in"], "seconds")
print("Refresh token received:", "refresh_token" in token_data)