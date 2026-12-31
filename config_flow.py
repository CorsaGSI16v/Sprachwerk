"""Einrichtung ohne Eingaben."""
from homeassistant import config_entries


class SprachwerkFlow(config_entries.ConfigFlow, domain="sprachwerk"):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id("sprachwerk")
        self._abort_if_unique_id_configured()
        return self.async_create_entry(title="Sprachwerk", data={})
