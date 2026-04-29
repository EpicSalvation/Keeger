"""
Run route recommendation engine for Keeger.

This module synthesises quality assessment, refinery yield, and crafting
blueprint data into a single recommendation that tells the player what to do
with their haul: sell refined ore, hold it for crafting, or skip refining
entirely because the quality is too low to be economical.

The recommendation logic lives entirely here so that neither the GUI nor the
CLI needs to make any decisions — both interfaces receive a fully-formed
Recommendation object and display it verbatim.
"""

from dataclasses import dataclass

from data.materials import MATERIALS
from data.ships import SHIPS
from engine.quality import (
    QUALITY_CRAFT_THRESHOLD,
    QUALITY_REFINE_MINIMUM,
    assess_quality,
    is_craft_grade,
    is_worth_refining,
)
from engine.refinery import compute_yield, compute_sale_value


@dataclass
class Recommendation:
    """
    Complete output of a single planning query.

    All fields are plain Python scalars so that the GUI and CLI can format them
    without importing any engine or data modules beyond this one.
    """
    action: str          # "SELL", "REFINE + CRAFT", or "HOLD — QUALITY TOO LOW"
    rationale: str       # one-sentence explanation for display
    cargo_scu: int       # ship cargo capacity used as input
    yield_scu: float     # estimated refined yield in SCU
    sale_value: float    # estimated sale value in aUEC if sold as refined ore
    quality_tier: str    # "premium", "high", "mid", or "low"


def recommend(
    ship_name: str,
    material_name: str,
    quality: int,
    method_name: str,
) -> Recommendation:
    """
    Produce a complete mining run recommendation.

    The function checks quality thresholds in order from worst to best:
    sub-minimum → hold, then craft-grade + crafting-relevant → craft, then sell.
    This ordering means the hold path is the fastest exit — if the ore is not
    worth processing at all, no yield or value calculations are performed.

    Args:
        ship_name:     must match a key in data.ships.SHIPS.
        material_name: must match a key in data.materials.MATERIALS.
        quality:       ore quality integer 0–1000.
        method_name:   must match a key in data.refineries.REFINERY_METHODS.

    Returns:
        A Recommendation dataclass with all fields populated.
    """
    ship = SHIPS[ship_name]
    material = MATERIALS[material_name]
    cargo_scu = ship["cargo_scu"]
    quality_tier = assess_quality(quality)

    # Quality is below the economic floor for refining. Return early with zeros
    # to make clear that no yield figures are meaningful for this load.
    if not is_worth_refining(quality):
        return Recommendation(
            action="HOLD — QUALITY TOO LOW",
            rationale=(
                f"Quality {quality} is below the {QUALITY_REFINE_MINIMUM} minimum. "
                "Refinery fees would exceed recovered value. Wait for a better vein."
            ),
            cargo_scu=cargo_scu,
            yield_scu=0.0,
            sale_value=0.0,
            quality_tier=quality_tier,
        )

    # Compute yield and sale value regardless of final action — both are shown
    # in the results panel so the player can evaluate the trade-off themselves.
    yield_scu = compute_yield(cargo_scu, quality, method_name)
    sale_value = compute_sale_value(yield_scu, material_name)

    # Crafting is recommended when the material appears in known blueprints AND
    # the quality score is high enough to produce a meaningful stat roll.
    # Selling is always the fallback for non-crafting materials or mid-quality ore.
    if is_craft_grade(quality) and material["crafting_relevant"]:
        tier_label = quality_tier  # "high" or "premium"
        return Recommendation(
            action="REFINE + CRAFT",
            rationale=(
                f"Quality {quality} ({tier_label}) clears the {QUALITY_CRAFT_THRESHOLD} "
                f"craft threshold. {material_name} is blueprint-relevant — craft output "
                "value should exceed raw ore sale value at this purity."
            ),
            cargo_scu=cargo_scu,
            yield_scu=yield_scu,
            sale_value=sale_value,
            quality_tier=quality_tier,
        )

    # Mid-quality refineable ore or non-blueprint material: sell as refined product.
    reason_parts: list[str] = []
    if not material["crafting_relevant"]:
        reason_parts.append(f"{material_name} has no current blueprint use")
    else:
        reason_parts.append(
            f"Quality {quality} is below the {QUALITY_CRAFT_THRESHOLD} craft threshold"
        )
    reason_parts.append("sell refined ore at the best available commodity terminal")

    return Recommendation(
        action="SELL",
        rationale=f"{reason_parts[0]}; {reason_parts[1]}.",
        cargo_scu=cargo_scu,
        yield_scu=yield_scu,
        sale_value=sale_value,
        quality_tier=quality_tier,
    )
