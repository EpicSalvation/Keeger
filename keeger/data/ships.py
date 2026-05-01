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
#
# TODO: Add salvage support — salvage ships (Vulture, MISC Fortune, Reclaimer)
# don't fit the mining yield model since they recover RMC/CM from hulls rather
# than refining raw ore. Likely wants a separate SALVAGE_SHIPS dict, a parallel
# salvage engine module, and a second GUI tab so the two flows stay isolated.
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
    "Golem": {
        # Drake's entry-level solo miner. Same cargo footprint as the
        # Prospector (32 SCU, split across two 16 SCU containers) and a
        # single retractable mining arm. Smaller hull lets it work cave
        # systems the Prospector can't reach.
        "crew": 1,
        "cargo_scu": 32,
        "laser_slots": 1,
    },
}
