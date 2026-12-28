"""Button platform: manual feeding (doFeed)."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, PROP_DO_FEED
from .helpers import entry_unique_id


async def async_setup_entry(hass, entry, async_add_entities):
    data = hass.data[DOMAIN][entry.entry_id]
    coordinator = data["coordinator"]
    listener = data["listener"]
    entities = []
    for did, item in coordinator.data.items():
        supported = item.get("supported_props") or set(item.get("properties", {}))
        if PROP_DO_FEED in supported:
            entities.append(WuQuFeedButton(coordinator, did, listener))
    async_add_entities(entities)


class WuQuFeedButton(CoordinatorEntity, ButtonEntity):
    _attr_has_entity_name = True
    _attr_name = "立即加餐"

    def __init__(self, coordinator, dev_device_id: str, listener) -> None:
        super().__init__(coordinator)
        self._id = dev_device_id
        self._listener = listener
        dev = coordinator.data[dev_device_id]["device"]
        self._product_id = str(dev.get("productId") or "")
        self._attr_unique_id = f"{entry_unique_id(dev)}_{dev_device_id}_doFeed"

    @property
    def device_info(self):
        dev = self.coordinator.data[self._id]["device"]
        return {
            "identifiers": {(DOMAIN, str(dev.get("deviceId") or self._id))},
            "name": dev.get("deviceName"),
            "manufacturer": "物趣智联",
            "model": dev.get("productId"),
        }

    async def async_press(self) -> None:
        await self._listener.send_control(self._product_id, self._id, {PROP_DO_FEED: 1})
        self.coordinator.notify_command_sent()
