import os

import requests
from requests_oauthlib import OAuth1

X_TWEETS_URL = "https://api.x.com/2/tweets"
GRAPH_URL = "https://graph.facebook.com"


class SocialError(Exception):
    """Raised when X or Instagram rejects a request. The message never contains credentials."""


def _require(*names: str) -> list[str]:
    values = [os.getenv(name, "") for name in names]
    missing = [name for name, value in zip(names, values) if not value]
    if missing:
        raise SocialError(f"Missing in .env: {', '.join(missing)}")
    return values


def post_to_x(text: str) -> str:
    """Publish a tweet with the X API v2 (OAuth 1.0a user context). Returns the tweet id."""
    api_key, api_secret, access_token, access_secret = _require(
        "X_API_KEY", "X_API_SECRET", "X_ACCESS_TOKEN", "X_ACCESS_SECRET"
    )
    auth = OAuth1(api_key, api_secret, access_token, access_secret)

    response = requests.post(X_TWEETS_URL, json={"text": text}, auth=auth, timeout=30)
    if response.status_code not in (200, 201):
        raise SocialError(f"X returned HTTP {response.status_code}: {response.text[:300]}")
    return response.json()["data"]["id"]


def post_to_instagram(caption: str, image_url: str) -> str:
    """Publish a single image to Instagram with the Graph API. Returns the media id.

    Instagram fetches the image from image_url, so it must be publicly reachable.
    """
    user_id, token, version = _require("IG_USER_ID", "IG_ACCESS_TOKEN", "IG_GRAPH_VERSION")
    base = f"{GRAPH_URL}/{version}/{user_id}"

    # Step 1: create the media container.
    created = requests.post(
        f"{base}/media",
        data={"image_url": image_url, "caption": caption, "access_token": token},
        timeout=60,
    )
    if created.status_code != 200:
        raise SocialError(f"Instagram media HTTP {created.status_code}: {created.text[:300]}")
    creation_id = created.json()["id"]

    # Step 2: publish the container.
    published = requests.post(
        f"{base}/media_publish",
        data={"creation_id": creation_id, "access_token": token},
        timeout=60,
    )
    if published.status_code != 200:
        raise SocialError(
            f"Instagram publish HTTP {published.status_code}: {published.text[:300]}"
        )
    return published.json()["id"]
