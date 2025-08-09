"""LDATAUpdateCoordinator class to handle fetching new data about the LDATA module."""

import asyncio
from datetime import timedelta
import logging

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DOMAIN, LOGGER_NAME, THREE_PHASE, THREE_PHASE_DEFAULT
from aioldata import LDATAConnector

_LOGGER = logging.getLogger(LOGGER_NAME)


class LDATAUpdateCoordinator(DataUpdateCoordinator):
    """LDATAUpdateCoordinator to handle fetching new data about the LDATA module."""

    def __init__(
        self, hass: HomeAssistant, user, password, update_interval, entry
    ) -> None:
        """Initialize the coordinator and set up the Controller object."""
        self._hass = hass
        self.user = user
        three_phase = entry.options.get(
            THREE_PHASE, entry.data.get(THREE_PHASE, THREE_PHASE_DEFAULT)
        )
        self._service = LDATAConnector(user, password, three_phase=three_phase)
        self._available = True

        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=update_interval),
        )

    async def _async_update_data(self):
        """Fetch data from LDATA Controller."""
        returnData = None
        try:
            async with asyncio.timeout(30):
                returnData = await self._service.status()
        except Exception as ex:
            self._available = False  # Mark as unavailable
            _LOGGER.warning(
                "Error communicating with LDATA for %s: %s", self.user, str(ex)
            )
            raise UpdateFailed(
                f"Error communicating with LDATA for {self.user}"
            ) from ex
        return returnData

    @property
    def service(self) -> LDATAConnector:
        """Return the LDATA service."""
        return self._service
