"""Config flow for the SkyWatch integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import (
    CONF_CONTINENTS,
    CONF_COUNTRIES,
    CONF_LAYERS,
    CONF_SCAN_INTERVAL_HOURS,
    CONTINENTS,
    COUNTRIES,
    DEFAULT_CONTINENTS,
    DEFAULT_COUNTRIES,
    DEFAULT_LAYERS,
    DOMAIN,
    LAYERS,
    MAX_SCAN_INTERVAL_HOURS,
    MIN_SCAN_INTERVAL_HOURS,
)

_CONTINENT_OPTIONS = [
    SelectOptionDict(value=key, label=str(meta["name"]))
    for key, meta in CONTINENTS.items()
]
_COUNTRY_OPTIONS = [
    SelectOptionDict(value=key, label=str(meta["name"]))
    for key, meta in COUNTRIES.items()
]
_LAYER_OPTIONS = [
    SelectOptionDict(value=key, label=name) for key, (_, name) in LAYERS.items()
]


def _schema(defaults: dict[str, Any]) -> vol.Schema:
    """Build the shared user/options schema with the given defaults."""
    return vol.Schema(
        {
            vol.Required(
                CONF_CONTINENTS,
                default=defaults.get(CONF_CONTINENTS, DEFAULT_CONTINENTS),
            ): SelectSelector(
                SelectSelectorConfig(
                    options=_CONTINENT_OPTIONS,
                    multiple=True,
                    mode=SelectSelectorMode.LIST,
                )
            ),
            vol.Required(
                CONF_COUNTRIES,
                default=defaults.get(CONF_COUNTRIES, DEFAULT_COUNTRIES),
            ): SelectSelector(
                SelectSelectorConfig(
                    options=_COUNTRY_OPTIONS,
                    multiple=True,
                    mode=SelectSelectorMode.LIST,
                )
            ),
            vol.Required(
                CONF_LAYERS,
                default=defaults.get(CONF_LAYERS, DEFAULT_LAYERS),
            ): SelectSelector(
                SelectSelectorConfig(
                    options=_LAYER_OPTIONS,
                    multiple=True,
                    mode=SelectSelectorMode.LIST,
                )
            ),
            vol.Required(
                CONF_SCAN_INTERVAL_HOURS,
                default=defaults.get(CONF_SCAN_INTERVAL_HOURS, 3),
            ): NumberSelector(
                NumberSelectorConfig(
                    min=MIN_SCAN_INTERVAL_HOURS,
                    max=MAX_SCAN_INTERVAL_HOURS,
                    step=1,
                    mode=NumberSelectorMode.BOX,
                    unit_of_measurement="h",
                )
            ),
        }
    )


def _normalise(user_input: dict[str, Any]) -> dict[str, Any]:
    """Coerce the scan interval to an int."""
    return {
        **user_input,
        CONF_SCAN_INTERVAL_HOURS: int(user_input[CONF_SCAN_INTERVAL_HOURS]),
    }


def _validate(user_input: dict[str, Any]) -> dict[str, str]:
    """Return field errors for an invalid selection, empty if valid."""
    errors: dict[str, str] = {}
    if not user_input[CONF_CONTINENTS] and not user_input[CONF_COUNTRIES]:
        errors[CONF_CONTINENTS] = "no_regions"
    elif not user_input[CONF_LAYERS]:
        errors[CONF_LAYERS] = "no_layers"
    return errors


class SkyWatchConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle the SkyWatch config flow."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        self._async_abort_entries_match()
        errors: dict[str, str] = {}

        if user_input is not None:
            errors = _validate(user_input)
            if not errors:
                return self.async_create_entry(
                    title="SkyWatch",
                    data=_normalise(user_input),
                )

        return self.async_show_form(
            step_id="user",
            data_schema=_schema(user_input or {}),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: Any) -> OptionsFlow:
        """Return the options flow."""
        return SkyWatchOptionsFlow()


class SkyWatchOptionsFlow(OptionsFlow):
    """Handle SkyWatch options."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage the options."""
        errors: dict[str, str] = {}

        if user_input is not None:
            errors = _validate(user_input)
            if not errors:
                return self.async_create_entry(
                    title="", data=_normalise(user_input)
                )

        defaults = {**self.config_entry.data, **self.config_entry.options}
        return self.async_show_form(
            step_id="init",
            data_schema=_schema(defaults),
            errors=errors,
        )
