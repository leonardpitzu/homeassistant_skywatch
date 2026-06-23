"""DataUpdateCoordinator for SkyWatch.

Fetches EUMETView WMS imagery for each selected (region, layer) combination on a
fixed interval and caches the raw PNG bytes so the `image` entities can serve
them locally without the frontend reaching out to EUMETView directly.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
from urllib.parse import urlencode

from aiohttp import ClientError
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import (
    DOMAIN,
    IMAGE_MAX_HEIGHT,
    IMAGE_MIN_HEIGHT,
    IMAGE_WIDTH,
    LAYERS,
    REGIONS,
    USER_AGENT,
    WMS_BASE_URL,
    WMS_CRS,
    WMS_VERSION,
)

_LOGGER = logging.getLogger(__name__)

# How long to wait for a single WMS tile before giving up on it.
_REQUEST_TIMEOUT = 60


@dataclass(slots=True)
class ViewKey:
    """Identifies one rendered view (a region rendered with one layer)."""

    region: str
    layer: str

    @property
    def id(self) -> str:
        """Stable identifier used for entity unique ids and coordinator data."""
        return f"{self.region}_{self.layer}"


@dataclass(slots=True)
class ViewData:
    """Cached render for a single view."""

    image: bytes | None = None
    content_type: str = "image/png"
    updated: datetime | None = None


def _derived_height(bbox: tuple[float, float, float, float]) -> int:
    """Return an image height that preserves the bbox aspect ratio."""
    min_lat, min_lon, max_lat, max_lon = bbox
    lon_span = abs(max_lon - min_lon) or 1.0
    lat_span = abs(max_lat - min_lat) or 1.0
    height = round(IMAGE_WIDTH * (lat_span / lon_span))
    return max(IMAGE_MIN_HEIGHT, min(IMAGE_MAX_HEIGHT, height))


def build_wms_url(region: str, layer: str) -> str:
    """Build a WMS GetMap URL for the given region and layer keys."""
    bbox = REGIONS[region]["bbox"]  # type: ignore[assignment]
    layer_id = LAYERS[layer][0]
    min_lat, min_lon, max_lat, max_lon = bbox
    params = {
        "service": "WMS",
        "version": WMS_VERSION,
        "request": "GetMap",
        "layers": layer_id,
        "styles": "",
        "crs": WMS_CRS,
        # WMS 1.3.0 + EPSG:4326 expects lat,lon (min,min,max,max).
        "bbox": f"{min_lat},{min_lon},{max_lat},{max_lon}",
        "width": IMAGE_WIDTH,
        "height": _derived_height(bbox),  # type: ignore[arg-type]
        "format": "image/png",
        "transparent": "false",
    }
    return f"{WMS_BASE_URL}?{urlencode(params)}"


class SkyWatchCoordinator(DataUpdateCoordinator[dict[str, ViewData]]):
    """Coordinator that keeps the configured imagery up to date."""

    def __init__(
        self,
        hass: HomeAssistant,
        views: list[ViewKey],
        scan_interval: timedelta,
    ) -> None:
        """Initialise the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=scan_interval,
        )
        self.views = views
        self._session = async_get_clientsession(hass)

    async def _async_update_data(self) -> dict[str, ViewData]:
        """Fetch every configured view, keeping the last good image on failure."""
        previous = self.data or {}
        result: dict[str, ViewData] = {}
        any_success = False

        for view in self.views:
            url = build_wms_url(view.region, view.layer)
            try:
                async with self._session.get(
                    url,
                    headers={"User-Agent": USER_AGENT},
                    timeout=_REQUEST_TIMEOUT,
                ) as response:
                    response.raise_for_status()
                    content_type = response.headers.get("Content-Type", "")
                    if not content_type.startswith("image/"):
                        raise UpdateFailed(
                            f"Unexpected content type '{content_type}' for {view.id}"
                        )
                    data = await response.read()
            except (ClientError, TimeoutError, UpdateFailed) as err:
                _LOGGER.warning("Failed to fetch %s: %s", view.id, err)
                # Preserve the previous good render so the card does not blank out.
                result[view.id] = previous.get(view.id, ViewData())
                continue

            any_success = True
            result[view.id] = ViewData(
                image=data,
                content_type=content_type,
                updated=dt_util.utcnow(),
            )

        if not any_success and not any(v.image for v in result.values()):
            raise UpdateFailed("No imagery could be fetched from EUMETView")

        return result
