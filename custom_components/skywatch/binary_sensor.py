"""Dust-hazard binary sensor for SkyWatch (Copernicus CAMS via Open-Meteo)."""

from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import SkyWatchConfigEntry
from .air_quality import SkyWatchAirQualityCoordinator
from .const import DOMAIN, DUST_HAZARD_THRESHOLD


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SkyWatchConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the dust-hazard binary sensor."""
    async_add_entities(
        [SkyWatchDustHazard(entry.runtime_data.air_quality, entry.entry_id)]
    )


class SkyWatchDustHazard(
    CoordinatorEntity[SkyWatchAirQualityCoordinator], BinarySensorEntity
):
    """On when forecast dust concentration reaches the hazard threshold."""

    _attr_has_entity_name = True
    _attr_translation_key = "dust_hazard"
    _attr_device_class = BinarySensorDeviceClass.SAFETY

    def __init__(
        self,
        coordinator: SkyWatchAirQualityCoordinator,
        entry_id: str,
    ) -> None:
        """Initialise the binary sensor."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry_id}_dust_hazard"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{entry_id}_air_quality")},
            name="SkyWatch Air Quality",
            manufacturer="Copernicus CAMS via Open-Meteo",
            entry_type=None,
        )

    @property
    def is_on(self) -> bool | None:
        """Return True when dust is at or above the hazard threshold."""
        dust = self.coordinator.data.dust
        if dust is None:
            return None
        return dust >= DUST_HAZARD_THRESHOLD

    @property
    def extra_state_attributes(self) -> dict[str, float]:
        """Expose the threshold for transparency on the card."""
        return {"threshold": DUST_HAZARD_THRESHOLD}
