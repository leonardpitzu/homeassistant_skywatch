"""The SkyWatch integration."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .air_quality import SkyWatchAirQualityCoordinator
from .const import (
    CONF_CONTINENTS,
    CONF_COUNTRIES,
    CONF_LAYERS,
    CONF_SCAN_INTERVAL_HOURS,
    DEFAULT_CONTINENTS,
    DEFAULT_COUNTRIES,
    DEFAULT_LAYERS,
    LAYERS,
    REGIONS,
)
from .coordinator import SkyWatchCoordinator, ViewKey
from .map import SkyWatchMapView

PLATFORMS: list[Platform] = [
    Platform.IMAGE,
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
]

_MAP_VIEW_REGISTERED = "skywatch_map_view_registered"


@dataclass(slots=True)
class SkyWatchRuntimeData:
    """Runtime data shared across SkyWatch platforms."""

    imagery: SkyWatchCoordinator
    air_quality: SkyWatchAirQualityCoordinator


type SkyWatchConfigEntry = ConfigEntry[SkyWatchRuntimeData]


def _build_views(regions: list[str], layers: list[str]) -> list[ViewKey]:
    """Build the cross product of valid regions and layers."""
    return [
        ViewKey(region=region, layer=layer)
        for region in regions
        if region in REGIONS
        for layer in layers
        if layer in LAYERS
    ]


async def async_setup_entry(hass: HomeAssistant, entry: SkyWatchConfigEntry) -> bool:
    """Set up SkyWatch from a config entry."""
    options = {**entry.data, **entry.options}
    continents = options.get(CONF_CONTINENTS, DEFAULT_CONTINENTS)
    countries = options.get(CONF_COUNTRIES, DEFAULT_COUNTRIES)
    layers = options.get(CONF_LAYERS, DEFAULT_LAYERS)
    scan_hours = options.get(CONF_SCAN_INTERVAL_HOURS, 3)
    scan_interval = timedelta(hours=scan_hours)
    regions = [*continents, *countries]

    imagery = SkyWatchCoordinator(
        hass,
        views=_build_views(regions, layers),
        scan_interval=scan_interval,
    )
    air_quality = SkyWatchAirQualityCoordinator(
        hass,
        latitude=hass.config.latitude,
        longitude=hass.config.longitude,
        scan_interval=scan_interval,
    )
    await imagery.async_config_entry_first_refresh()
    await air_quality.async_config_entry_first_refresh()

    entry.runtime_data = SkyWatchRuntimeData(imagery=imagery, air_quality=air_quality)

    if not hass.data.get(_MAP_VIEW_REGISTERED):
        hass.http.register_view(
            SkyWatchMapView(
                layers,
                regions,
                latitude=hass.config.latitude,
                longitude=hass.config.longitude,
            )
        )
        hass.data[_MAP_VIEW_REGISTERED] = True

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: SkyWatchConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def _async_update_listener(
    hass: HomeAssistant, entry: SkyWatchConfigEntry
) -> None:
    """Reload the entry when options change."""
    await hass.config_entries.async_reload(entry.entry_id)
