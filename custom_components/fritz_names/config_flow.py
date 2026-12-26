"""Config flow for FRITZ!Box Gerätenamen."""

from homeassistant.config_entries import ConfigFlow

from .const import DOMAIN


class FritzNamesConfigFlow(ConfigFlow, domain=DOMAIN):
    """Confirm-only flow; the connection comes from the fritz integration."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is None:
            return self.async_show_form(step_id="user")
        return self.async_create_entry(title="FRITZ!Box Gerätenamen", data={})
