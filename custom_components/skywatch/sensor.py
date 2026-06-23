"""Air-quality sensors for SkyWatch (Copernicus CAMS via Open-Meteo)."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import CONCENTRATION_MICROGRAMS_PER_CUBIC_METER
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import SkyWatchConfigEntry
from .air_quality import AirQualityData, SkyWatchAirQualityCoordinator
from .const import DOMAIN


@dataclass(frozen=True, kw_only=True)
class SkyWatchSensorDescription(SensorEntityDescription):
    """Describes a SkyWatch air-quality sensor."""

    value_fn: Callable[[AirQualityData], float | None]


SENSORS: tuple[SkyWatchSensorDescription, ...] = (
    SkyWatchSensorDescription(
        key="pm10",
        translation_key="pm10",
        device_class=SensorDeviceClass.PM10,
        native_unit_of_measurement=CONCENTRATION_MICROGRAMS_PER_CUBIC_METER,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.pm10,
    ),
    SkyWatchSensorDescription(
        key="pm2_5",
        translation_key="pm2_5",
        device_class=SensorDeviceClass.PM25,
        native_unit_of_measurement=CONCENTRATION_MICROGRAMS_PER_CUBIC_METER,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.pm2_5,
    ),
    SkyWatchSensorDescription(
        key="dust",
        translation_key="dust",
        native_unit_of_measurement=CONCENTRATION_MICROGRAMS_PER_CUBIC_METER,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:weather-dust",
        value_fn=lambda data: data.dust,
    ),
    SkyWatchSensorDescription(
        key="aerosol_optical_depth",
        translation_key="aerosol_optical_depth",
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:weather-hazy",
        value_fn=lambda data: data.aerosol_optical_depth,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SkyWatchConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the air-quality sensors."""
    coordinator = entry.runtime_data.air_quality
    async_add_entities(
        SkyWatchSensor(coordinator, entry.entry_id, description)
        for description in SENSORS
    )


class SkyWatchSensor(CoordinatorEntity[SkyWatchAirQualityCoordinator], SensorEntity):
    """A single CAMS air-quality value."""

    _attr_has_entity_name = True
    entity_description: SkyWatchSensorDescription

    def __init__(
        self,
        coordinator: SkyWatchAirQualityCoordinator,
        entry_id: str,
        description: SkyWatchSensorDescription,
    ) -> None:
        """Initialise the sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{entry_id}_air_quality")},
            name="SkyWatch Air Quality",
            manufacturer="Copernicus CAMS via Open-Meteo",
            entry_type=None,
        )

    @property
    def native_value(self) -> float | None:
        """Return the current value for this sensor."""
        return self.entity_description.value_fn(self.coordinator.data)
