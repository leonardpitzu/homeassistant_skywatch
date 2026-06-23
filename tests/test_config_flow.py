"""Tests for the SkyWatch config flow."""

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.skywatch.const import (
    CONF_CONTINENTS,
    CONF_COUNTRIES,
    CONF_LAYERS,
    CONF_SCAN_INTERVAL_HOURS,
    DOMAIN,
)


async def test_user_flow_creates_entry(hass: HomeAssistant) -> None:
    """A valid user step creates a config entry."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            CONF_CONTINENTS: ["europe"],
            CONF_COUNTRIES: ["romania"],
            CONF_LAYERS: ["geocolour"],
            CONF_SCAN_INTERVAL_HOURS: 3,
        },
    )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "SkyWatch"
    assert result["data"][CONF_CONTINENTS] == ["europe"]
    assert result["data"][CONF_COUNTRIES] == ["romania"]
    assert result["data"][CONF_LAYERS] == ["geocolour"]
    assert result["data"][CONF_SCAN_INTERVAL_HOURS] == 3


async def test_user_flow_requires_regions(hass: HomeAssistant) -> None:
    """An empty continent and country selection surfaces a validation error."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            CONF_CONTINENTS: [],
            CONF_COUNTRIES: [],
            CONF_LAYERS: ["geocolour"],
            CONF_SCAN_INTERVAL_HOURS: 3,
        },
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {CONF_CONTINENTS: "no_regions"}


async def test_single_instance_only(hass: HomeAssistant) -> None:
    """A second config flow aborts because only one instance is allowed."""
    first = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    await hass.config_entries.flow.async_configure(
        first["flow_id"],
        {
            CONF_CONTINENTS: ["europe"],
            CONF_COUNTRIES: ["romania"],
            CONF_LAYERS: ["geocolour"],
            CONF_SCAN_INTERVAL_HOURS: 3,
        },
    )

    second = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert second["type"] is FlowResultType.ABORT
    assert second["reason"] == "already_configured"
