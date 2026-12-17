import requests


def search_tracks(
    access_token,
    query,
    limit=10
):
    url = "https://api.spotify.com/v1/search"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    params = {
        "q": query,
        "type": "track",
        "limit": min(limit, 10),
        "market": "ID"
    }

    response = requests.get(
        url,
        headers=headers,
        params=params
    )

    if response.status_code != 200:
        raise Exception(
            f"Spotify search failed: "
            f"{response.text}"
        )

    return response.json()[
        "tracks"
    ]["items"]


def create_playlist(
    access_token,
    user_id,
    name,
    description="",
    public=False
):
    url = "https://api.spotify.com/v1/me/playlists"

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    data = {
        "name": name,
        "description": description,
        "public": public,
        "collaborative": False
    }

    response = requests.post(
        url,
        headers=headers,
        json=data
    )

    if response.status_code not in [200, 201]:
        raise Exception(
            f"Failed to create playlist: "
            f"{response.text}"
        )

    return response.json()


def add_tracks_to_playlist(
    access_token,
    playlist_id,
    track_ids
):
    url = (
        "https://api.spotify.com/v1/"
        f"playlists/{playlist_id}/items"
    )

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    track_uris = [
        f"spotify:track:{track_id}"
        for track_id in track_ids
    ]

    data = {
        "uris": track_uris
    }

    response = requests.post(
        url,
        headers=headers,
        json=data
    )

    if response.status_code not in [200, 201]:
        raise Exception(
            f"Failed to add tracks: "
            f"{response.text}"
        )

    return response.json()