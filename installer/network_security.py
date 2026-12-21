from urllib.parse import urlsplit
ALLOWED={"github.com","release-assets.githubusercontent.com","objects.githubusercontent.com"}
def validate_release_url(url):
    u=urlsplit(url)
    if u.scheme!="https" or u.hostname not in ALLOWED or u.username or u.password:raise ValueError("Release URL is not on an approved HTTPS GitHub host")
    return url
