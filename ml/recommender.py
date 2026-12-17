import random
from spotify.api import search_tracks

PREFERRED_ARTISTS = [
    "THE BOYZ",
    "ATEEZ",
    "TXT",
    "ILLIT",
    "JENNIE",
    "ITZY",
    "Xdinary Heroes",
    "DAY6",
    "WOODZ",
    "wave to earth",
    "KATSEYE",
    "YEONJUN",
    "ALLDAY PROJECT",
    "KISS OF LIFE",
    "The Rose",
    "SUNWOO",
    "JAY PARK"
]

CATEGORY_ARTISTS = {
    "K-Pop Upbeat": [
        "THE BOYZ",
        "ATEEZ",
        "TXT",
        "ILLIT",
        "JENNIE",
        "ITZY",
        "KATSEYE",
        "Xdinary Heroes",
        "ALLDAY PROJECT",
        "KISS OF LIFE"
    ],
    "K-Pop Chill": [
        "THE BOYZ",
        "TXT",
        "DAY6",
        "WOODZ",
        "Xdinary Heroes",
        "wave to earth",
        "The Rose",
        "YEONJUN"
    ],
    "K-Pop Emotional": [
        "THE BOYZ",
        "TXT",
        "DAY6",
        "WOODZ",
        "Xdinary Heroes",
        "The Rose",
        "YEONJUN"
    ],
    "K-Pop Powerful": [
        "THE BOYZ",
        "ATEEZ",
        "TXT",
        "ITZY",
        "Xdinary Heroes",
        "JAY PARK",
        "KISS OF LIFE"
    ],

    "K-Pop Romantic": [
        "THE BOYZ",
        "TXT",
        "WOODZ",
        "DAY6",
        "The Rose",
        "YEONJUN",
        "JENNIE",
        "Xdinary Heroes",
        "wave to earth"
    ]
}


RANDOM_ARTISTS = [
    "SEVENTEEN",
    "ENHYPEN",
    "NMIXX",
    "LE SSERAFIM",
    "aespa",
    "IVE",
    "Red Velvet",
    "TWICE",
    "NCT",
    "RIIZE",
    "BOYNEXTDOOR",
    "ZEROBASEONE",
    "STAYC",
    "fromis_9",
    "BABYMONSTER",
    "Stray Kids",
    "P1Harmony",
    "TREASURE",
    "PURPLE KISS",
    "BTOB"
]


def predict_category(mood, activity, time):
    if mood == "Happy" and activity == "Workout":
        return "K-Pop Upbeat"
    if mood == "Energetic":
        return "K-Pop Powerful"
    if mood == "Sad":
        return "K-Pop Emotional"
    if mood == "Romantic":
        return "K-Pop Romantic"
    if mood == "Calm":
        return "K-Pop Chill"
    if activity == "Workout":
        return "K-Pop Powerful"
    if activity == "Study":
        return "K-Pop Chill"
    if activity == "Relax":
        return "K-Pop Chill"
    if activity == "Party":
        return "K-Pop Upbeat"
    return "K-Pop Upbeat"

def get_recommended_artists(category):
    preferred = CATEGORY_ARTISTS.get(category, []).copy()
    random_artists = RANDOM_ARTISTS.copy()
    random.shuffle(preferred)
    random.shuffle(random_artists)
    return preferred, random_artists
def search_artist_tracks(access_token, artist, limit=10):
    query = f'artist:"{artist}"'
    return search_tracks(access_token, query, limit=limit)
def recommend_tracks(access_token, mood, activity, time, limit=20):
    category = predict_category(mood, activity, time)
    preferred_artists, random_artists = get_recommended_artists(category)
    tracks = []
    used_track_ids = set()
    for artist in preferred_artists:
        if len(tracks) >= limit:
            break
        try:
            artist_tracks = search_artist_tracks(access_token, artist, limit=10)
        except Exception:
            continue
        random.shuffle(artist_tracks)
        for track in artist_tracks:
            if len(tracks) >= limit:
                break
            track_id = track.get("id")
            if not track_id:
                continue
            if track_id in used_track_ids:
                continue
            tracks.append(track)
            used_track_ids.add(track_id)
    for artist in random_artists:
        if len(tracks) >= limit:
            break
        try:
            artist_tracks = search_artist_tracks(access_token, artist, limit=10)
        except Exception:
            continue
        random.shuffle(artist_tracks)
        for track in artist_tracks:
            if len(tracks) >= limit:
                break
            track_id = track.get("id")
            if not track_id:
                continue
            if track_id in used_track_ids:
                continue
            tracks.append(track)
            used_track_ids.add(track_id)
    random.shuffle(tracks)
    return category, tracks[:limit]