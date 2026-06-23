"""Air-quality coordinator for SkyWatch (Copernicus CAMS via Open-Meteo)."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timedelta

from aiohttp import ClientError
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import AIR_QUALITY_URL, AQ_VARIABLES, DOMAIN, USER_AGENT

_LOGGER = logging.getLogger(__name__)

_REQUEST_TIMEOUT = 30


@dataclass(slots=True)
class AirQualityData:
    """Current air-quality values sampled at the configured location."""

    pm10: float | None = None
    pm2_5: float | None = None
    dust: float | None = None
    aerosol_optical_depth: float | None = None
    measured: datetime | None = None


class SkyWatchAirQualityCoordinator(DataUpdateCoordinator[AirQualityData]):
    """Fetch CAMS-backed air quality for a single point on a fixed interval."""

    def __init__(
        self,
        hass: HomeAssistant,
        latitude: float,
        longitude: float,
        scan_interval: timedelta,
    ) -> None:
        """Initialise the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_air_quality",
            update_interval=scan_interval,
        )
        self._latitude = latitude
        self._longitude = longitude
        self._session = async_get_clientsession(hass)

    async def _async_update_data(self) -> AirQualityData:
        """Fetch the forecast and return the value for the current hour."""
        params = {
            "latitude": self._latitude,
            "longitude": self._longitude,
            "hourly": ",".join(AQ_VARIABLES),
            "forecast_days": 1,
            "timezone": "auto",
        }
        try:
            async with self._session.get(
                AIR_QUALITY_URL,
                params=params,
                headers={"User-Agent": USER_AGENT},
                timeout=_REQUEST_TIMEOUT,
            ) as response:
                response.raise_for_status()
                payload = await response.json()
        except (ClientError, TimeoutError) as err:
            raise UpdateFailed(f"Air-quality request failed: {err}") from err

        hourly = payload.get("hourly") or {}
        times = hourly.get("time") or []
        if not times:
            raise UpdateFailed("Air-quality response had no hourly data")

        index = _current_hour_index(times)
        return AirQualityData(
            pm10=_pick(hourly, "pm10", index),
            pm2_5=_pick(hourly, "pm2_5", index),
            dust=_pick(hourly, "dust", index),
            aerosol_optical_depth=_pick(hourly, "aerosol_optical_depth", index),
            measured=dt_util.parse_datetime(times[index]),
        )


def _current_hour_index(times: list[str]) -> int:
    """Return the index of the most recent hour that is not in the future."""
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    chosen = 0
    for idx, value in enumerate(times):
        parsed = dt_util.parse_datetime(value)
        if parsed is None:
            continue
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=now.tzinfo)
        if parsed <= now:
            chosen = idx
        else:
            break
    return chosen


def _pick(hourly: dict[str, list], key: str, index: int) -> float | None:
    """Return the value for ``key`` at ``index`` if present and numeric."""
    values = hourly.get(key) or []
    if index < len(values) and isinstance(values[index], (int, float)):
        return float(values[index])
    return None
