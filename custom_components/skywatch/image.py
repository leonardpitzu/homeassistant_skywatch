"""Image platform for SkyWatch (EUMETView satellite imagery)."""

from __future__ import annotations

from datetime import datetime

from homeassistant.components.image import ImageEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import SkyWatchConfigEntry
from .const import DOMAIN, LAYERS, REGIONS
from .coordinator import SkyWatchCoordinator, ViewKey


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SkyWatchConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up SkyWatch image entities from a config entry."""
    coordinator = entry.runtime_data.imagery
    async_add_entities(
        SkyWatchImage(hass, coordinator, entry.entry_id, view)
        for view in coordinator.views
    )


class SkyWatchImage(CoordinatorEntity[SkyWatchCoordinator], ImageEntity):
    """A single EUMETView region/layer rendered as an image entity."""

    _attr_has_entity_name = True
    _attr_content_type = "image/png"

    def __init__(
        self,
        hass: HomeAssistant,
        coordinator: SkyWatchCoordinator,
        entry_id: str,
        view: ViewKey,
    ) -> None:
        """Initialise the image entity."""
        CoordinatorEntity.__init__(self, coordinator)
        ImageEntity.__init__(self, hass)
        self._view = view
        self._attr_unique_id = f"{entry_id}_{view.id}"

        region_name = REGIONS[view.region]["name"]
        layer_name = LAYERS[view.layer][1]
        self._attr_name = f"{region_name} {layer_name}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name="SkyWatch",
            manufacturer="EUMETSAT EUMETView",
            entry_type=None,
        )

    @property
    def image_last_updated(self) -> datetime | None:
        """Return when the cached image was last refreshed."""
        data = self.coordinator.data.get(self._view.id)
        return data.updated if data else None

    async def async_image(self) -> bytes | None:
        """Return the cached PNG bytes for this view."""
        data = self.coordinator.data.get(self._view.id)
        return data.image if data else None
