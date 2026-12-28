"""Binary sensor platform: online status + device state flags."""
from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import BINARY_SENSOR_PROPS, DOMAIN
from .helpers import entry_unique_id


async def async_setup_entry(hass, entry, async_add_entities):
    data = hass.data[DOMAIN][entry.entry_id]
    coordinator = data["coordinator"]
    entities = []
    for did, item in coordinator.data.items():
        entities.append(WuQuOnlineSensor(coordinator, did))
        props = item.get("properties", {})
        for prop, label in BINARY_SENSOR_PROPS.items():
            if prop in props:
                entities.append(WuQuPropBinarySensor(coordinator, did, prop, label))
    async_add_entities(entities)


class _WuQuBinarySensorBase(CoordinatorEntity, BinarySensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, device_id: str) -> None:
        super().__init__(coordinator)
        self._id = device_id

    @property
    def device_info(self):
        dev = self.coordinator.data[self._id]["device"]
        return {
            "identifiers": {(DOMAIN, str(dev.get("deviceId") or self._id))},
            "name": dev.get("deviceName"),
            "manufacturer": "物趣智联",
            "model": dev.get("productId"),
        }


class WuQuOnlineSensor(_WuQuBinarySensorBase):
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_translation_key = "online"

    def __init__(self, coordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id)
        dev = coordinator.data[device_id]["device"]
        self._attr_unique_id = f"{entry_unique_id(dev)}_{device_id}_online"

    @property
    def is_on(self) -> bool:
        return str(
            self.coordinator.data[self._id]["device"].get("onLineState", "")
        ) in ("1", "true", "online", "ON")


class WuQuPropBinarySensor(_WuQuBinarySensorBase):
    def __init__(self, coordinator, device_id: str, prop: str, label: str) -> None:
        super().__init__(coordinator, device_id)
        self._prop = prop
        dev = coordinator.data[device_id]["device"]
        self._attr_unique_id = f"{entry_unique_id(dev)}_{device_id}_{prop}"
        self._attr_name = label

    @property
    def is_on(self) -> bool | None:
        val = self.coordinator.data[self._id].get("properties", {}).get(self._prop)
        if val is None:
            return None
        return str(val) in ("1", "true", "True")
