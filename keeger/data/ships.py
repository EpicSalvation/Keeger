"""
Static ship data for Star Citizen Alpha 4.7 mining vessels.

Cargo capacity determines how much raw ore can be hauled from a rock field to a
refinery station. Laser slots determine how many simultaneous fracture beams a
ship can run — this affects field efficiency but not the per-SCU yield math, so
it's stored here for display and future route-time estimates.

All values are from the in-game ship stats screen and RSI official spec sheets.
These do not change frequently between patches.
"""

from typing import TypedDict


class Ship(TypedDict):
    crew: int          # minimum crew count for normal operation
    cargo_scu: int     # ore cargo capacity in standard cargo units (SCU)
    laser_slots: int   # number of mining laser hardpoints


# Keyed by the in-game ship name. Only dedicated mining vessels are listed;
# multi-role ships with mining modules (e.g. Vulture) are excluded because their
# cargo economics differ enough to warrant a separate data set.
SHIPS: dict[str, Ship] = {
    "Prospector": {
        # Solo miner. Low cargo makes it ideal for high-value, low-volume ores
        # like Quantainium where quick trips reduce loss-of-cargo risk.
        "crew": 1,
        "cargo_scu": 32,
        "laser_slots": 1,
    },
    "MOLE": {
        # Crew miner. Three laser arms let a full crew crack large rocks fast.
        # Roughly 3× the Prospector's cargo; best for mid-value bulk ore runs.
        "crew": 3,
        "cargo_scu": 96,
        "laser_slots": 3,
    },
}
