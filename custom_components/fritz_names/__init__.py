"""Rename network devices in the FRITZ!Box itself."""

import re

try:
    import probatio as vol  # newer Home Assistant versions
except ImportError:
    import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN

NAME = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?")
MAC = re.compile(r"(?:[0-9A-F]{2}:){5}[0-9A-F]{2}")

SCHEMA = vol.Schema(
    {
        vol.Required("mac"): cv.string,
        vol.Required("name"): cv.string,
        vol.Optional("config_entry_id"): cv.string,
    }
)


def _connection(hass: HomeAssistant, entry_id: str | None):
    entries = [
        entry
        for entry in hass.config_entries.async_entries("fritz")
        if entry.state is ConfigEntryState.LOADED
        and entry_id in (None, entry.entry_id)
    ]
    if len(entries) != 1:
        raise ServiceValidationError(
            f"Expected one loaded FRITZ!Box Tools entry, found {len(entries)}"
        )
    return entries[0].runtime_data.connection


def _rename(connection, mac: str, name: str) -> dict[str, str]:
    def current() -> str:
        return connection.call_action(
            "Hosts1", "GetSpecificHostEntry", NewMACAddress=mac
        )["NewHostName"]

    # fritz caches read actions in some versions, so clear before each read.
    clear = getattr(connection, "clear_cache", lambda: None)
    clear()
    old = current()
    if old != name:
        connection.call_action(
            "Hosts1",
            "X_AVM-DE_SetHostNameByMACAddress",
            NewMACAddress=mac,
            NewHostName=name,
        )
        clear()
    return {"mac": mac, "old_name": old, "new_name": current()}


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Register the rename action."""

    async def set_name(call: ServiceCall) -> dict[str, str]:
        mac = call.data["mac"].strip().upper().replace("-", ":")
        name = call.data["name"].strip()
        if not MAC.fullmatch(mac):
            raise ServiceValidationError(f"Invalid MAC address: {mac}")
        if not NAME.fullmatch(name):
            raise ServiceValidationError(
                f"Invalid name: {name} (letters, digits and hyphens only)"
            )
        connection = _connection(hass, call.data.get("config_entry_id"))
        try:
            return await hass.async_add_executor_job(_rename, connection, mac, name)
        except Exception as err:
            raise HomeAssistantError(f"FRITZ!Box refused {mac}: {err}") from err

    hass.services.async_register(
        DOMAIN,
        "set_name",
        set_name,
        schema=SCHEMA,
        supports_response=SupportsResponse.OPTIONAL,
    )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Remove the rename action."""
    hass.services.async_remove(DOMAIN, "set_name")
    return True
