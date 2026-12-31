"""Gesprächsagent: zuerst Home Assistant selbst, dann der ähnlichste Satz aus Sprachwerk."""
import inspect
import json
import logging
from pathlib import Path

from homeassistant.components import conversation
from homeassistant.const import MATCH_ALL
from homeassistant.helpers import intent

from .match import Matcher

LOG = logging.getLogger(__name__)
FILE = "sprachwerk_saetze.json"


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([SprachwerkAgent(entry)])


class SprachwerkAgent(conversation.ConversationEntity):
    _attr_name = "Sprachwerk"
    _attr_icon = "mdi:account-voice"
    _attr_supported_features = conversation.ConversationEntityFeature.CONTROL

    def __init__(self, entry):
        self._attr_unique_id = entry.entry_id
        self._stamp, self._matcher = None, None

    @property
    def supported_languages(self):
        return MATCH_ALL

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        await self.hass.async_add_executor_job(self._load)

    def _load(self):
        path = Path(self.hass.config.path(FILE))
        try:
            stamp = path.stat().st_mtime_ns
            if stamp != self._stamp:
                self._matcher = Matcher(json.loads(path.read_text("utf-8")))
                self._stamp = stamp
        except FileNotFoundError:
            self._stamp, self._matcher = None, None
        except Exception:  # noqa: BLE001
            LOG.exception("Die Satzliste von Sprachwerk ist nicht lesbar")
            self._matcher = None

    def _find(self, text):
        self._load()
        return self._matcher.find(text) if self._matcher else None

    async def _ask(self, user_input, text):
        args = {
            "conversation_id": user_input.conversation_id,
            "context": user_input.context,
            "language": user_input.language,
            "agent_id": conversation.HOME_ASSISTANT_AGENT,
            "device_id": user_input.device_id,
            "satellite_id": getattr(user_input, "satellite_id", None),
        }
        known = inspect.signature(conversation.async_converse).parameters
        return await conversation.async_converse(self.hass, text, **{k: v for k, v in args.items() if k in known})

    async def async_process(self, user_input):
        result = await self._ask(user_input, user_input.text)
        if result.response.response_type != intent.IntentResponseType.ERROR:
            return result
        hit = await self.hass.async_add_executor_job(self._find, user_input.text)
        if not hit:
            return result
        LOG.info("„%s“ verstanden als „%s“ (%s)", user_input.text, hit[1], hit[2])
        self.hass.bus.async_fire("sprachwerk_aehnlich", {"gehoert": user_input.text, "satz": hit[1], "guete": hit[2]}, context=user_input.context)
        return await self._ask(user_input, hit[1])
