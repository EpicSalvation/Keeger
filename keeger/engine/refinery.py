"""
Refinery yield and sale value calculations for Keeger.

This module is the numerical core of the planner. It takes raw inputs (cargo
volume, ore quality, method name) and returns processed yield figures that the
route module and interfaces consume directly.

On the Farron Exchange quality adjustment
-----------------------------------------
Farron Exchange (in-game label: "Ferron Exchange") applies a quality-sensitive
multiplier that other methods do not. Community data shows the method rewards
high-purity stock disproportionately, making it the top pick for premium ore
runs. The adjustment is additive on top of the base yield multiplier and scales
with how far quality deviates from the mid-point of the range (500).
"""

from data.refineries import REFINERY_METHODS
from data.materials import MATERIALS
from engine.quality import Quality


def compute_yield(cargo_scu: int, quality: Quality, method_name: str) -> float:
    """
    Compute estimated refined yield in SCU.

    The base yield is cargo_scu multiplied by the method's yield multiplier.
    Farron Exchange applies an additional quality-based adjustment on top of
    that base; all other methods apply a small flat quality bonus.

    Args:
        cargo_scu:   ship cargo capacity in SCU (raw ore volume).
        quality:     ore quality as a Quality instance.
        method_name: must match a key in data.refineries.REFINERY_METHODS.

    Returns:
        Estimated refined yield in SCU as a float. May be negative for
        Farron Exchange inputs with very low quality scores — callers that
        display or accumulate yields should guard against this where needed.
    """
    method = REFINERY_METHODS[method_name]
    base_yield = cargo_scu * method["yield_multiplier"]

    if method_name == "Farron Exchange":
        # apply quality-based yield adjustment
        # Farron Exchange is uniquely sensitive to ore purity: quality above the
        # midpoint amplifies yield; quality below it reduces yield. The adjustment
        # is normalised so that quality = 500 produces no change from base.
        quality_adjustment = (quality.value - 500) / 300.0
        return base_yield * (1.0 + quality_adjustment)

    # Standard methods receive a modest quality bonus — higher-purity ore
    # loses less mass during processing regardless of which method is used.
    quality_bonus = (quality.value / 1000.0) * 0.10
    return base_yield * (1.0 + quality_bonus)


def compute_sale_value(yield_scu: float, material_name: str) -> float:
    """
    Compute estimated sale value in aUEC for a given refined yield.

    Multiplies refined SCU by the material's per-SCU base value. This is a
    spot-price estimate; actual sale value depends on station inventory and
    player market conditions at the time of sale.

    Args:
        yield_scu:     refined ore volume in SCU (from compute_yield).
        material_name: must match a key in data.materials.MATERIALS.

    Returns:
        Estimated total sale value in aUEC as a float.
    """
    return yield_scu * MATERIALS[material_name]["base_value"]


def method_display_names() -> list[str]:
    """
    Return a sorted list of all available refinery method names.

    Used by the GUI and CLI to populate dropdowns and help text without
    importing data.refineries directly from presentation code.
    """
    return sorted(REFINERY_METHODS.keys())
