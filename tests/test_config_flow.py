"""Tests for the config and options forms."""

from __future__ import annotations

from custom_components.relative_light_group.const import DOMAIN
from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from .conftest import FakeLight, SetupGroup


async def test_form_errors_name_the_entity(
    hass: HomeAssistant, lights: list[FakeLight], setup_group: SetupGroup
) -> None:
    """The forms fill in the entity that a validation error is about."""
    entry = await setup_group(lights)

    flow = await hass.config_entries.options.async_init(entry.entry_id)
    assert flow["description_placeholders"] == {}
    flow = await hass.config_entries.options.async_configure(
        flow["flow_id"], {"entities": ["light.a", "light.missing"]}
    )
    assert flow["errors"] == {"base": "unknown_entity"}
    assert flow["description_placeholders"] == {"entity_id": "light.missing"}

    # Fixing the input clears the error and its placeholders.
    flow = await hass.config_entries.options.async_configure(
        flow["flow_id"], {"entities": ["light.a", "light.b"]}
    )
    assert flow["type"] is FlowResultType.CREATE_ENTRY

    flow = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    flow = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"name": "other", "entities": ["light.nowhere"]}
    )
    assert flow["errors"] == {"base": "unknown_entity"}
    assert flow["description_placeholders"] == {"entity_id": "light.nowhere"}
