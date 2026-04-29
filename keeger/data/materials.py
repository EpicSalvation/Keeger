"""
Static material data for Star Citizen Alpha 4.7.

Each entry encodes the material's market value and whether it is useful for
crafting FPS weapons/armor via blueprints. The crafting_relevant flag drives
the engine's SELL vs. CRAFT recommendation — materials that can't be used in
blueprints are always better sold regardless of quality.

Values are aUEC per SCU of refined ore. Commodity prices shift between patches
and with supply/demand; treat every value here as an approximation and verify
against current community price trackers (e.g. sc-trade.tools) before a run.
"""

from typing import TypedDict


class Material(TypedDict):
    base_value: int           # aUEC per SCU of refined ore; approximate
    crafting_relevant: bool   # True if this material appears in known FPS blueprints


# Each entry keyed by the in-game material name exactly as it appears in the
# refinery UI. Prices are community-consensus mid-market estimates for Alpha 4.7.
MATERIALS: dict[str, Material] = {
    "Quantainium": {
        # Highest-value minable; extreme volatility makes price estimates unreliable.
        # Highly unstable — ships carrying it should fly directly to processing.
        "base_value": 150_000,  # approximate — can swing ±50% across sessions
        "crafting_relevant": True,
    },
    "Bexalite": {
        # Second tier by value; relatively stable compared to Quantainium.
        "base_value": 85_000,   # approximate
        "crafting_relevant": True,
    },
    "Laranite": {
        # Mid-tier ore. Solid crafting demand for energy weapon components.
        "base_value": 55_000,   # approximate
        "crafting_relevant": True,
    },
    "Agricium": {
        # Mid-tier. Used extensively in ballistic weapon blueprints.
        "base_value": 50_000,   # approximate
        "crafting_relevant": True,
    },
    "Taranite": {
        # Mid-tier. Common blueprint ingredient; steady demand.
        "base_value": 48_000,   # approximate
        "crafting_relevant": True,
    },
    "Borase": {
        # Mid-tier. Used in armor and structural components.
        "base_value": 40_000,   # approximate
        "crafting_relevant": True,
    },
    "Titanium": {
        # Low-value but widely used in armor fabrication.
        "base_value": 15_000,   # approximate
        "crafting_relevant": True,
    },
    "Copper": {
        # Low-value industrial ore. No current FPS blueprint usage in 4.7.
        "base_value": 8_000,    # approximate
        "crafting_relevant": False,
    },
}
