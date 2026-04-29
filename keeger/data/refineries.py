"""
Refinery processing method data for Star Citizen Alpha 4.7.

Each method modifies three dimensions of the refining job relative to a notional
baseline (Gaskin Process, which is treated as the 1.0 reference point):

  yield_multiplier — fraction of raw ore mass recovered as refined product.
                     Values > 1.0 mean more refined material per SCU hauled.
  cost_multiplier  — relative credit cost to run the job at the station.
                     Values > 1.0 mean higher fees.
  time_multiplier  — relative wall-clock time for the job to complete.
                     Values > 1.0 mean longer waits before you can collect.

All multipliers are community-consensus estimates for Alpha 4.7. The refinery
UI shows absolute values; these relative multipliers are reverse-engineered from
player data on https://robertsspaceindustries.com/spectrum and community wikis.
Mark all values as approximate until verified against current patch notes.

Note on "Farron Exchange": community shorthand for what the in-game UI labels
"Ferron Exchange". The community spelling is used in engine code for consistency
with external guides and Discord tooling; the official spelling is noted below.
"""

from typing import TypedDict


class RefineryMethod(TypedDict):
    yield_multiplier: float   # fraction of raw SCU recovered; > 1.0 is better
    cost_multiplier: float    # relative job cost at the station; > 1.0 is costlier
    time_multiplier: float    # relative job duration; > 1.0 takes longer


# Keyed by the community name for each method. Where the in-game label differs
# it is noted in the inline comment.
REFINERY_METHODS: dict[str, RefineryMethod] = {
    "Dinyx Solventation": {
        # Strong yield improvement at moderate cost increase. Popular for
        # mid-value ores where recovery rate dominates the profit equation.
        "yield_multiplier": 1.18,   # approximate
        "cost_multiplier": 1.25,    # approximate
        "time_multiplier": 1.30,    # approximate
    },
    "Electrostarolysis": {
        # Highest raw yield in the game; also the most expensive and slowest.
        # Best reserved for Quantainium runs where every recovered SCU matters.
        "yield_multiplier": 1.25,   # approximate
        "cost_multiplier": 1.40,    # approximate
        "time_multiplier": 1.50,    # approximate
    },
    "Farron Exchange": {
        # In-game label: "Ferron Exchange" — community consistently uses "Farron".
        # The community favourite for general-purpose runs: good yield with
        # manageable cost and time penalties. See engine/refinery.py for the
        # quality-sensitive yield adjustment unique to this method.
        "yield_multiplier": 1.20,   # approximate
        "cost_multiplier": 1.15,    # approximate
        "time_multiplier": 1.10,    # approximate
    },
    "Cendre-Grava": {
        # Lowest cost and fastest turnaround. Yield takes a meaningful hit, so
        # this only makes sense when station fees are a bottleneck or time is
        # the primary constraint (e.g., org events with a tight schedule).
        "yield_multiplier": 1.05,   # approximate
        "cost_multiplier": 0.85,    # approximate
        "time_multiplier": 0.75,    # approximate
    },
    "Pyrometric Decrystallization": {
        # Mid-table across all three dimensions. A safe default when Farron
        # Exchange queues are full at a busy station.
        "yield_multiplier": 1.12,   # approximate
        "cost_multiplier": 1.10,    # approximate
        "time_multiplier": 1.15,    # approximate
    },
    "Gaskin Process": {
        # Baseline method. No yield bonus; slightly discounted fees and a fast
        # turnaround. Used as the 1.0 reference for all other multipliers here.
        "yield_multiplier": 1.00,   # approximate — reference baseline
        "cost_multiplier": 0.90,    # approximate
        "time_multiplier": 0.80,    # approximate
    },
    # TODO: Add Therion processing method (yield/cost/time data needed)
}
