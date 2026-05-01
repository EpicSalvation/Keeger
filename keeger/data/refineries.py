"""
Refinery processing method data for Star Citizen Alpha 4.7.

Each method modifies three dimensions of the refining job:

  yield_multiplier — fraction of raw ore mass recovered as refined product.
                     Values > 1.0 mean more refined material per SCU hauled.
  cost_multiplier  — relative credit cost to run the job at the station.
                     Values > 1.0 mean higher fees.
  time_multiplier  — relative wall-clock time for the job to complete.
                     Values > 1.0 mean longer waits before you can collect.

The exact in-game numbers are not published by CIG. The values below are coarse
approximations derived from UEX's qualitative Low/Moderate/High ratings for
yield, cost, and speed (see https://uexcorp.space/mining/methods), mapped onto
a numeric scale:

  yield: Low=1.05, Moderate=1.15, High=1.25
  cost:  Low=0.85, Moderate=1.10, High=1.40
  time:  Fast=0.80, Moderate=1.10, Slow=1.40

Every entry is therefore an approximation — the relative ordering between
methods on each axis should be trustworthy, but absolute magnitudes are not.
Verify against current community sources before committing to a large run.

Note on "Farron Exchange": community shorthand for what the in-game UI labels
"Ferron Exchange". The community spelling is used in engine code for consistency
with existing tooling; the official spelling is noted below.
"""

from typing import TypedDict


class RefineryMethod(TypedDict):
    yield_multiplier: float   # fraction of raw SCU recovered; > 1.0 is better
    cost_multiplier: float    # relative job cost at the station; > 1.0 is costlier
    time_multiplier: float    # relative job duration; > 1.0 takes longer


REFINERY_METHODS: dict[str, RefineryMethod] = {
    "Cormack Method": {
        # Low yield, moderate cost, fast turnaround. Useful when speed
        # dominates and the ore being run is not particularly valuable.
        "yield_multiplier": 1.05,   # approximate
        "cost_multiplier": 1.10,    # approximate
        "time_multiplier": 0.80,    # approximate
    },
    "Dinyx Solventation": {
        # High yield at low cost, paid for with the longest queue times in
        # the game. The pick when you can afford to leave the run overnight.
        "yield_multiplier": 1.25,   # approximate
        "cost_multiplier": 0.85,    # approximate
        "time_multiplier": 1.40,    # approximate
    },
    "Electrostarolysis": {
        # Middle of the road across all three dimensions — no standout
        # advantage but no severe penalty either.
        "yield_multiplier": 1.15,   # approximate
        "cost_multiplier": 1.10,    # approximate
        "time_multiplier": 1.10,    # approximate
    },
    "Farron Exchange": {
        # In-game label: "Ferron Exchange". High yield with moderate fees and
        # a slow queue. See engine/refinery.py for the quality-sensitive yield
        # adjustment unique to this method.
        "yield_multiplier": 1.25,   # approximate
        "cost_multiplier": 1.10,    # approximate
        "time_multiplier": 1.40,    # approximate
    },
    "Gaskin Process": {
        # Moderate yield at high cost, fast turnaround. Pays for speed when
        # other fast methods (Cormack, XCR) can't deliver enough yield.
        "yield_multiplier": 1.15,   # approximate
        "cost_multiplier": 1.40,    # approximate
        "time_multiplier": 0.80,    # approximate
    },
    "Kazen Winnowing": {
        # Low yield with moderate cost and queue time. Rarely the best pick;
        # included for completeness and edge cases (specific material biases
        # not modelled here).
        "yield_multiplier": 1.05,   # approximate
        "cost_multiplier": 1.10,    # approximate
        "time_multiplier": 1.10,    # approximate
    },
    "Pyrometric Chromalysis": {
        # High yield, but pays for it with high fees AND a slow queue. Only
        # makes sense for premium ores where the extra recovered SCU justifies
        # both penalties.
        "yield_multiplier": 1.25,   # approximate
        "cost_multiplier": 1.40,    # approximate
        "time_multiplier": 1.40,    # approximate
    },
    "Thermonatic Deposition": {
        # Moderate yield and cost with a slow queue. A reasonable fallback
        # when faster moderate-yield methods are tied up at a busy station.
        "yield_multiplier": 1.15,   # approximate
        "cost_multiplier": 1.10,    # approximate
        "time_multiplier": 1.40,    # approximate
    },
    "XCR Reaction": {
        # Low yield, high cost, fast turnaround. Niche pick when wall-clock
        # time matters more than profit margin (e.g., contract deadlines).
        "yield_multiplier": 1.05,   # approximate
        "cost_multiplier": 1.40,    # approximate
        "time_multiplier": 0.80,    # approximate
    },
}
