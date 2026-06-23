"""The SkyWatch integration."""

from __future__ import annotations

from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import (
    CONF_LAYERS,
    CONF_REGIONS,
    CONF_SCAN_INTERVAL_HOURS,
    DEFAULT_LAYERS,
    DEFAULT_REGIONS,
    LAYERS,
    REGIONS,
)
from .coordinator import SkyWatchCoordinator, ViewKey

PLATFORMS: list[Platform] = [Platform.IMAGE]

type SkyWatchConfigEntry = ConfigEntry[SkyWatchCoordinator]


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
    regions = options.get(CONF_REGIONS, DEFAULT_REGIONS)
    layers = options.get(CONF_LAYERS, DEFAULT_LAYERS)
    scan_hours = options.get(CONF_SCAN_INTERVAL_HOURS, 3)

    views = _build_views(regions, layers)
    coordinator = SkyWatchCoordinator(
        hass,
        views=views,
        scan_interval=timedelta(hours=scan_hours),
    )
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator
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
