"""Optional online catalog import.

No documented public API was found for ValorantCrosshairDB or the major
pro-settings databases, so this app does not scrape them. If a provider
publishes a JSON catalog/API, users can load it explicitly over HTTPS.

Accepted payloads:
  [{"name": "TenZ", "code": "0;P;..."}]
  {"crosshairs": [{"name": "Mine", "config": {...}}]}
"""

from __future__ import annotations

import json
import urllib.request
from urllib.parse import urlparse

from .codes import import_any
from .config import CrosshairConfig

MAX_BYTES = 1_000_000
MAX_ITEMS = 200


def parse_catalog(payload: bytes | str) -> list[tuple[str, CrosshairConfig]]:
    data = json.loads(payload)
    items = data.get("crosshairs", []) if isinstance(data, dict) else data
    if not isinstance(items, list):
        raise ValueError("Catalog JSON must be a list or contain 'crosshairs'")
    out: list[tuple[str, CrosshairConfig]] = []
    for item in items[:MAX_ITEMS]:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name") or "Imported")[:80]
        if isinstance(item.get("config"), dict):
            out.append((name, CrosshairConfig.from_dict(item["config"])))
        elif item.get("code"):
            _name, cfg, _fmt = import_any(str(item["code"]))
            out.append((name, cfg))
    if not out:
        raise ValueError("No crosshairs found in catalog JSON")
    return out


def fetch_catalog(url: str, timeout: float = 10.0) -> list[tuple[str, CrosshairConfig]]:
    parsed = urlparse(url.strip())
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError("Catalog URL must start with https://")
    request = urllib.request.Request(
        url.strip(), headers={"User-Agent": "Free-Crosshair/2.1", "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310 - explicit user URL, HTTPS only
        payload = response.read(MAX_BYTES + 1)
    if len(payload) > MAX_BYTES:
        raise ValueError("Catalog is too large (1 MB limit)")
    return parse_catalog(payload)
