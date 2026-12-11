"""The "Ugeplan data" sensor (fork addition, Perrep/aula).

A separate entity per child with the weekplan as a list of entries, so the
existing sensor and its "ugeplan" HTML attributes stay exactly as they were.
State: number of entries this week. Attributes: week, this_week, next_week.
"""

from homeassistant.helpers.entity import Entity


class AulaUgeplanDataSensor(Entity):
    """Structured weekplan (this and next week) for one child."""

    # Lists can be long; keep them out of the recorder database.
    _unrecorded_attributes = frozenset({"this_week", "next_week"})

    def __init__(self, hass, coordinator, child):
        self._hass = hass
        self._coordinator = coordinator
        self._child = child
        self._client = hass.data["aula"]["client"]
        self._first_name = child["name"].split()[0]

    @property
    def name(self):
        return "Ugeplan data " + self._first_name

    @property
    def unique_id(self):
        return "aula_ugeplan_data_" + str(self._child["id"])

    @property
    def icon(self):
        return "mdi:notebook-outline"

    @property
    def state(self):
        return len(self._client.ugep_data_attr.get(self._first_name, []))

    @property
    def extra_state_attributes(self):
        return {
            "week": self._client.ugep_data_week.get("this"),
            "next_week_number": self._client.ugep_data_week.get("next"),
            "this_week": self._client.ugep_data_attr.get(self._first_name, []),
            "next_week": self._client.ugepnext_data_attr.get(self._first_name, []),
        }

    @property
    def should_poll(self):
        return False

    @property
    def available(self):
        return self._coordinator.last_update_success

    async def async_update(self):
        await self._coordinator.async_request_refresh()

    async def async_added_to_hass(self):
        self.async_on_remove(
            self._coordinator.async_add_listener(self.async_write_ha_state)
        )
