import os

import httpx
import markdown


class WordPressError(Exception):
    """Raised when WordPress rejects a request. The message never contains credentials."""


def _settings() -> tuple[str, str, str]:
    url = os.getenv("WP_URL", "").rstrip("/")
    user = os.getenv("WP_USER", "")
    password = os.getenv("WP_APP_PASSWORD", "")
    if not (url and user and password):
        raise WordPressError("WP_URL, WP_USER and WP_APP_PASSWORD must be set in .env")
    return url, user, password


def create_post(title: str, body_markdown: str, status: str = "draft") -> dict:
    """Create a WordPress post from markdown.

    status is 'draft' or 'publish'. Returns the id, link and status WordPress reports.
    Uses the REST API with an application password (WP_USER, WP_APP_PASSWORD).
    """
    if status not in ("draft", "publish"):
        raise WordPressError(f"Unsupported post status: {status}")

    url, user, password = _settings()
    html = markdown.markdown(body_markdown)

    response = httpx.post(
        f"{url}/wp-json/wp/v2/posts",
        auth=(user, password),
        json={"title": title, "content": html, "status": status},
        timeout=30,
    )
    if response.status_code not in (200, 201):
        raise WordPressError(
            f"WordPress returned HTTP {response.status_code}: {response.text[:300]}"
        )

    data = response.json()
    return {"id": data["id"], "link": data["link"], "status": data["status"]}
