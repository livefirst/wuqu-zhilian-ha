"""物趣智联集成入口：客户端 → 协调器 → WS 长连接（控制+推送）"""
from __future__ import annotations

import logging

import voluptuous as vol
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import WuQuAuthError, WuQuClient, WuQuWsListener
from .const import CONF_FAMILY_ID, DOMAIN, PROP_DO_FEED
from .coordinator import WuQuCoordinator
from .video import WuQuMotorView, WuQuStatusView, WuQuVideoView

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [
    Platform.BUTTON,
    Platform.SWITCH,
    Platform.SELECT,
    Platform.NUMBER,
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.CAMERA,
]

FEED_SCHEMA = vol.Schema({
    vol.Optional("device_id"): str,
    vol.Optional("portions", default=1): vol.All(vol.Coerce(int), vol.Range(min=1, max=255)),
})


async def async_setup_entry(hass: HomeAssistant, entry) -> bool:
    session = async_get_clientsession(hass)
    client = WuQuClient(session)
    try:
        await client.async_login(entry.data[CONF_USERNAME], entry.data[CONF_PASSWORD])
    except WuQuAuthError as err:
        raise ConfigEntryAuthFailed from err

    # 2026-12-30 修复（30031 自愈）：保存凭据并注册重认证回调，
    # 供 api.py 在 SIG 密钥失效（code=30031）时自动重新登录恢复。
    client.set_credentials(entry.data[CONF_USERNAME], entry.data[CONF_PASSWORD])

    async def _reauth() -> None:
        await client.async_login(entry.data[CONF_USERNAME], entry.data[CONF_PASSWORD])
        _LOGGER.info("物趣智联凭据已自动恢复（30031 自愈）")

    client.set_reauth_callback(_reauth)

    coordinator = WuQuCoordinator(hass, client, entry.data[CONF_FAMILY_ID])
    await coordinator.async_config_entry_first_refresh()

    listener = WuQuWsListener(client, coordinator.ws_update)

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "client": client,
        "coordinator": coordinator,
        "listener": listener,
    }
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    ws_task = hass.async_create_background_task(listener.run(session), "wuqu_zhilian_ws")
    entry.async_on_unload(lambda: listener.stop())
    hass.data[DOMAIN][entry.entry_id]["ws_task"] = ws_task
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    hass.http.register_view(WuQuVideoView(hass))
    hass.http.register_view(WuQuMotorView(hass))
    hass.http.register_view(WuQuStatusView(hass))

    if not hass.services.has_service(DOMAIN, "feed"):
        async def _async_feed(call):
            portions = call.data.get("portions", 1)
            target = call.data.get("device_id")
            for eid, data in list(hass.data.get(DOMAIN, {}).items()):
                if not isinstance(data, dict) or "coordinator" not in data:
                    continue
                for did, item in data["coordinator"].data.items():
                    if target and did != target:
                        continue
                    supported = item.get("supported_props") or set(item.get("properties", {}))
                    if PROP_DO_FEED in supported:
                        dev = item["device"]
                        await data["listener"].send_control(
                            str(dev.get("productId") or ""), did, {PROP_DO_FEED: portions}
                        )
                        data["coordinator"].notify_command_sent()

        hass.services.async_register(DOMAIN, "feed", _async_feed, schema=FEED_SCHEMA)
    return True


async def _async_update_listener(hass, entry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass, entry) -> bool:
    data = hass.data[DOMAIN].get(entry.entry_id)
    if data:
        await data["listener"].stop()
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok
