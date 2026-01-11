from __future__ import annotations
from datetime import timedelta
import logging
import random
import asyncio as  asyncio

import voluptuous as vol
import homeassistant.helpers.config_validation as cv
from homeassistant.helpers.update_coordinator import UpdateFailed

from homeassistant.components.sensor import (
    PLATFORM_SCHEMA as PARENT_PLATFORM_SCHEMA,
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.components.switch import SwitchEntity
from homeassistant.const import (
        UnitOfPower,
        UnitOfEnergy,
        PERCENTAGE,
        CONF_USERNAME,
        CONF_PASSWORD,
        CONF_ID,
        )

from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.typing import ConfigType, DiscoveryInfoType
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.httpx_client import create_async_httpx_client
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
)

_LOGGER = logging.getLogger(__name__)
DEFAULT_UPDATE_INTERVAL = 30

PLATFORM_SCHEMA = PARENT_PLATFORM_SCHEMA.extend(
        {
            }
        )



class FactoryHolder:
    client_factory = (lambda: httpx.Client(),)

    @classmethod
    def set_client_factory(cls, factory):
        cls.client_factory = (factory,)

    def get_client(self):
        return self.client_factory[0]()

class Client(FactoryHolder):
    def __init__(self):
        self.client = self.get_client()

    async def do_work(self):
        return await self.client.get("https://google.com")


async def async_setup_platform(
    hass: HomeAssistant,
    config: ConfigType,
    async_add_entities: AddEntitiesCallback,
    discovery_info: DiscoveryInfoType | None = None
) -> None:
    """Set up the sensor platform."""
    # Setup the client factory in franklinwh
    _LOGGER.warning("Starting up broken http2")
    FactoryHolder.set_client_factory(lambda: create_async_httpx_client(hass, http2=True))

    client = await hass.async_add_executor_job(Client)

    async def _update_data():
        data = await client.do_work()
        return data

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name="brokenhttp2",
        update_method=_update_data,
        update_interval=timedelta(seconds=DEFAULT_UPDATE_INTERVAL),
        always_update=False
    )

    async_add_entities([
        BadHttpSensor(coordinator),
        ])

class BadHttpSensor(CoordinatorEntity, SensorEntity):
    def __init__(self, coordinator):
        super().__init__(coordinator)
        self._attr_name = "Bad Http Dummy Sensor"

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and self.coordinator.data is not None
