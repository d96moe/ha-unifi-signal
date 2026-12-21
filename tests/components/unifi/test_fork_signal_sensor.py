"""Tests for this fork's addition: signal strength sensors for wireless clients."""

from copy import deepcopy
from types import MappingProxyType
from typing import Any

from aiounifi.models.message import MessageKey
import pytest
from pytest_homeassistant.common import MockConfigEntry

from homeassistant.components.sensor import (
    ATTR_STATE_CLASS,
    DOMAIN as SENSOR_DOMAIN,
    SensorDeviceClass,
    SensorStateClass,
)
from homeassistant.components.unifi.const import (
    CONF_ALLOW_SIGNAL_SENSORS,
    CONF_TRACK_CLIENTS,
    CONF_TRACK_DEVICES,
)
from homeassistant.const import (
    ATTR_DEVICE_CLASS,
    ATTR_UNIT_OF_MEASUREMENT,
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
    STATE_HOME,
    EntityCategory,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from .conftest import WebsocketMessageMock

WIRED_CLIENT = {
    "hostname": "Wired client",
    "is_wired": True,
    "mac": "00:00:00:00:00:01",
    "oui": "Producer",
    "uptime": 1600094505,
}
WIRELESS_CLIENT = {
    "is_wired": False,
    "mac": "00:00:00:00:00:02",
    "name": "Wireless client",
    "oui": "Producer",
    "signal": -61,
    "uptime": 60,
}
SIGNAL_ENTITY = "sensor.wireless_client_signal_strength"
OPTIONS = {CONF_ALLOW_SIGNAL_SENSORS: True, CONF_TRACK_CLIENTS: False, CONF_TRACK_DEVICES: False}


@pytest.mark.parametrize("config_entry_options", [OPTIONS])
@pytest.mark.parametrize("client_payload", [[WIRED_CLIENT, WIRELESS_CLIENT]])
@pytest.mark.usefixtures("config_entry_setup")
async def test_signal_sensor_created_for_wireless_only(
    hass: HomeAssistant, entity_registry: er.EntityRegistry
) -> None:
    """A wireless client gets a dBm sensor; a wired client gets none."""
    state = hass.states.get(SIGNAL_ENTITY)
    assert state is not None
    assert state.state == "-61"
    assert state.attributes[ATTR_DEVICE_CLASS] == SensorDeviceClass.SIGNAL_STRENGTH
    assert state.attributes[ATTR_STATE_CLASS] == SensorStateClass.MEASUREMENT
    assert state.attributes[ATTR_UNIT_OF_MEASUREMENT] == SIGNAL_STRENGTH_DECIBELS_MILLIWATT

    entry = entity_registry.async_get(SIGNAL_ENTITY)
    assert entry.unique_id == "signal-00:00:00:00:00:02"
    assert entry.entity_category is EntityCategory.DIAGNOSTIC

    assert hass.states.get("sensor.wired_client_signal_strength") is None
    assert len(hass.states.async_entity_ids(SENSOR_DOMAIN)) == 1


@pytest.mark.parametrize("config_entry_options", [OPTIONS])
@pytest.mark.parametrize("client_payload", [[WIRELESS_CLIENT]])
async def test_signal_sensor_updates_and_option_toggle(
    hass: HomeAssistant,
    mock_websocket_message: WebsocketMessageMock,
    config_entry_options: MappingProxyType[str, Any],
    config_entry_setup: MockConfigEntry,
    client_payload: list[dict[str, Any]],
) -> None:
    """The sensor follows websocket updates and goes away with the option."""
    client = deepcopy(client_payload[0])
    client["signal"] = -48
    mock_websocket_message(message=MessageKey.CLIENT, data=client)
    await hass.async_block_till_done()
    assert hass.states.get(SIGNAL_ENTITY).state == "-48"

    # A new dict each time: the entry keeps a read-only view of the dict it was given,
    # so mutating that same dict would make the second update look like no change.
    options = dict(config_entry_options) | {CONF_ALLOW_SIGNAL_SENSORS: False}
    hass.config_entries.async_update_entry(config_entry_setup, options=options)
    await hass.async_block_till_done()
    assert hass.states.get(SIGNAL_ENTITY) is None

    options = dict(config_entry_options) | {CONF_ALLOW_SIGNAL_SENSORS: True}
    hass.config_entries.async_update_entry(config_entry_setup, options=options)
    await hass.async_block_till_done()
    assert hass.states.get(SIGNAL_ENTITY) is not None


@pytest.mark.parametrize("client_payload", [[WIRELESS_CLIENT]])
@pytest.mark.usefixtures("config_entry_setup")
async def test_signal_sensor_off_by_default(hass: HomeAssistant) -> None:
    """Without the option no signal sensor is created (core behaviour unchanged)."""
    assert hass.states.get(SIGNAL_ENTITY) is None


TRACKED_CLIENT = {
    "ap_mac": "00:00:00:00:02:01",
    "essid": "ssid",
    "hostname": "ws_client_1",
    "ip": "10.0.0.1",
    "is_wired": False,
    "last_seen": 1562600145,
    "mac": "00:00:00:00:00:01",
    "signal": -61,
}


@pytest.mark.parametrize("config_entry_options", [{CONF_TRACK_DEVICES: False}])
@pytest.mark.parametrize("client_payload", [[TRACKED_CLIENT]])
# Client trackers are disabled by default in the entity registry.
@pytest.mark.usefixtures("entity_registry_enabled_by_default", "config_entry_setup")
async def test_tracker_exposes_signal_attribute(
    hass: HomeAssistant, mock_websocket_message: WebsocketMessageMock
) -> None:
    """A connected client's device tracker carries the signal attribute."""
    client = TRACKED_CLIENT | {"last_seen": dt_util.as_timestamp(dt_util.utcnow())}
    mock_websocket_message(message=MessageKey.CLIENT, data=client)
    await hass.async_block_till_done()

    state = hass.states.get("device_tracker.ws_client_1")
    assert state is not None
    assert state.state == STATE_HOME
    assert state.attributes.get("signal") == -61
