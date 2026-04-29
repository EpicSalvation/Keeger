"""
FPS weapon and armor blueprint data for Star Citizen Alpha 4.7.

Each blueprint entry records what raw refined materials are required to attempt
a craft, and what the resulting item is worth at three quality tiers — mid, high,
and premium. Quality tier of the craft output correlates with the quality score
of the input ores, which is why the mining run planner needs this data.

Projected crafted item values represent the aUEC a player could expect on the
player market or from NPC buy orders at major stations. These are highly
approximate; the 4.7 player economy is dynamic and values shift weekly.

Structure:
  required_materials — list of (material_name, quantity_in_SCU) pairs.
                        Quantities are approximate; exact recipes may vary by
                        station or patch. Verify before committing to a run.
  crafted_values     — dict mapping quality tier label to projected item aUEC.
                        Tiers: "mid" (quality 500–699), "high" (700–899),
                               "premium" (900+).
"""

from typing import TypedDict


class BlueprintMaterials(TypedDict):
    material: str    # must match a key in data.materials.MATERIALS
    quantity: int    # SCU of refined ore required


class CraftedValues(TypedDict):
    mid: int         # aUEC at mid-quality craft output (quality 500–699)
    high: int        # aUEC at high-quality craft output (quality 700–899)
    premium: int     # aUEC at premium-quality craft output (quality 900+)


class Blueprint(TypedDict):
    required_materials: list[BlueprintMaterials]
    crafted_values: CraftedValues


# Each blueprint is keyed by the item's in-game name. Any lookup by the engine
# retrieves exactly one entry by name — the full dict is never iterated at query
# time. This keeps individual blueprint queries O(1) and avoids coupling the
# engine to the full catalogue.
BLUEPRINTS: dict[str, Blueprint] = {
    "Gallant Laser Rifle": {
        # Energy rifle; high Laranite demand makes it a natural target for
        # mid-quality Laranite runs. Premium output commands a significant
        # premium over raw material value.
        "required_materials": [
            {"material": "Laranite", "quantity": 4},    # approximate
            {"material": "Titanium", "quantity": 2},    # approximate
            {"material": "Copper",   "quantity": 1},    # approximate
        ],
        "crafted_values": {
            "mid":     320_000,   # approximate
            "high":    580_000,   # approximate
            "premium": 950_000,   # approximate
        },
    },
    "P8-SC SMG": {
        # Compact ballistic SMG. Agricium-heavy recipe; pairs well with a
        # Prospector run targeting Agricium deposits near Lyria or Wala.
        "required_materials": [
            {"material": "Agricium", "quantity": 3},    # approximate
            {"material": "Copper",   "quantity": 2},    # approximate
        ],
        "crafted_values": {
            "mid":     210_000,   # approximate
            "high":    390_000,   # approximate
            "premium": 680_000,   # approximate
        },
    },
    "Novikov Helmet (Light)": {
        # Light EVA/FPS helmet. Borase is the primary structural material;
        # Titanium provides the visor framing. Fastest blueprint to craft
        # and a solid entry point for players new to ore-to-craft runs.
        "required_materials": [
            {"material": "Borase",   "quantity": 3},    # approximate
            {"material": "Titanium", "quantity": 2},    # approximate
        ],
        "crafted_values": {
            "mid":     180_000,   # approximate
            "high":    310_000,   # approximate
            "premium": 520_000,   # approximate
        },
    },
    "Devastator Shotgun": {
        # Heavy ballistic shotgun. Taranite and Bexalite recipe makes it
        # the highest material-cost blueprint in this list, but premium
        # outputs are among the most sought-after player-market weapons.
        "required_materials": [
            {"material": "Taranite",  "quantity": 3},   # approximate
            {"material": "Bexalite",  "quantity": 2},   # approximate
            {"material": "Agricium",  "quantity": 1},   # approximate
        ],
        "crafted_values": {
            "mid":     450_000,   # approximate
            "high":    820_000,   # approximate
            "premium": 1_400_000, # approximate
        },
    },
}
