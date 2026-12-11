"""Fetching a site's page, stylesheets and font files for theme inference.

Only http(s), only public addresses (checked on every redirect), size and count limits, so a
server running this can't be pointed at its own network."""
import ipaddress
import socket
import urllib.error
import urllib.parse
import urllib.request

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36 "
      "svgslid.es-theme-reader/1.0 (+https://svgslid.es/mcp)")


class FetchError(Exception):
    pass


def _public(host, allow_private):
    if allow_private:
        return
    try:
        infos = socket.getaddrinfo(host, None)
    except OSError:
        raise FetchError(f"Could not resolve {host}")
    for info in infos:
        if not ipaddress.ip_address(info[4][0].split("%")[0]).is_global:
            raise FetchError(f"{host} is not a public address")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def fetch(url, accept="*/*", max_bytes=3_000_000, timeout=10, allow_private=False):
    """GET url → (final_url, content_type, bytes)."""
    for _ in range(6):
        u = urllib.parse.urlsplit(url)
        if u.scheme not in ("http", "https") or not u.hostname:
            raise FetchError(f"Only http(s) URLs: {url}")
        _public(u.hostname, allow_private)
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept, "Accept-Language": "en-US,en;q=0.9"})
        try:
            with urllib.request.build_opener(_NoRedirect).open(req, timeout=timeout) as r:
                data = r.read(max_bytes + 1)
                if len(data) > max_bytes:
                    raise FetchError(f"{url} is larger than {max_bytes // 1_000_000} MB")
                return r.geturl(), r.headers.get("Content-Type", ""), data
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308) and e.headers.get("Location"):
                url = urllib.parse.urljoin(url, e.headers["Location"])
                continue
            raise FetchError(f"{url} returned HTTP {e.code}")
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            raise FetchError(f"Could not fetch {url}: {getattr(e, 'reason', e)}")
    raise FetchError(f"Too many redirects: {url}")


def text_of(data, content_type=""):
    enc = "utf-8"
    if "charset=" in content_type:
        enc = content_type.split("charset=")[-1].split(";")[0].strip() or "utf-8"
    try:
        return data.decode(enc, "replace")
    except LookupError:
        return data.decode("utf-8", "replace")
