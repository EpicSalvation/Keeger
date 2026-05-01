"""
Tests for yield computation and recommendation logic.

Coverage focus: the core happy paths that the planner promises to get right.
Edge cases at extreme quality values (particularly Farron Exchange behaviour
below quality 200) are intentionally excluded — those scenarios are a separate
diagnostic task and are noted below.
"""

import sys
import os

# Allow running from the repo root without installing the package.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from keeger.engine.refinery import compute_yield
from keeger.engine.route import recommend
from keeger.engine.quality import QUALITY_REFINE_MINIMUM, QUALITY_CRAFT_THRESHOLD, Quality


# ---------------------------------------------------------------------------
# Yield computation
# ---------------------------------------------------------------------------

def test_farron_exchange_high_quality_yield_is_positive() -> None:
    """
    Farron Exchange with quality 750 must return a positive refined yield.

    This is the baseline sanity check for the most commonly recommended method.
    If this fails, the refinery module has a fundamental arithmetic error.

    NOTE: Farron Exchange behaviour at quality < 200 is NOT tested here.
    Low-quality Farron Exchange inputs exhibit unexpected results that are
    outside the scope of this test suite — that path should be diagnosed and
    addressed separately.
    """
    cargo_scu = 32  # Prospector capacity
    quality = Quality(750)
    yield_scu = compute_yield(cargo_scu, quality, "Farron Exchange")
    assert yield_scu > 0.0, (
        f"Expected positive yield for quality=750 / Farron Exchange, got {yield_scu}"
    )


def test_standard_method_yield_is_positive_at_mid_quality() -> None:
    """
    Non-Farron methods must return a positive yield for quality at the craft threshold.

    Electrostarolysis is the highest-yield method and should always produce
    a substantial positive figure for refineable ore quality.
    """
    cargo_scu = 96  # MOLE capacity
    quality = Quality(QUALITY_CRAFT_THRESHOLD)  # 700
    yield_scu = compute_yield(cargo_scu, quality, "Electrostarolysis")
    assert yield_scu > 0.0, (
        f"Expected positive yield for quality={quality} / Electrostarolysis, "
        f"got {yield_scu}"
    )


# ---------------------------------------------------------------------------
# Recommendation logic
# ---------------------------------------------------------------------------

def test_sub_minimum_quality_returns_hold() -> None:
    """
    Quality below QUALITY_REFINE_MINIMUM must produce a HOLD recommendation.

    Refining ore at this purity level costs more in fees than the recovered
    value is worth. The planner must never recommend SELL or CRAFT for it.
    """
    rec = recommend(
        ship_name="Prospector",
        material_name="Laranite",
        quality=Quality(QUALITY_REFINE_MINIMUM - 1),  # 499 — just under the floor
        method_name="Farron Exchange",
    )
    assert rec.action == "HOLD — QUALITY TOO LOW", (
        f"Expected HOLD for quality {QUALITY_REFINE_MINIMUM - 1}, got: {rec.action!r}"
    )
    # Yield and value should be zero — meaningless to display for unrefined ore.
    assert rec.yield_scu == 0.0
    assert rec.sale_value == 0.0


def test_craft_threshold_quality_with_relevant_material_returns_craft() -> None:
    """
    Quality at or above QUALITY_CRAFT_THRESHOLD with a crafting-relevant material
    must produce a REFINE + CRAFT recommendation.

    This is the core value proposition of the planner: identifying when the
    crafting route beats the sell route. Laranite is blueprint-relevant so it
    must trigger CRAFT at quality 750.
    """
    rec = recommend(
        ship_name="Prospector",
        material_name="Laranite",
        quality=Quality(750),
        method_name="Farron Exchange",
    )
    assert rec.action == "REFINE + CRAFT", (
        f"Expected REFINE + CRAFT for quality=750 / Laranite, got: {rec.action!r}"
    )


def test_non_crafting_material_returns_sell_regardless_of_quality() -> None:
    """
    Materials with crafting_relevant=False must always recommend SELL, even
    if quality exceeds the craft threshold.

    Copper has no current blueprint use in 4.7. High quality Copper is still
    refined and sold — it should never be recommended for crafting.
    """
    rec = recommend(
        ship_name="MOLE",
        material_name="Copper",
        quality=Quality(950),  # well above premium threshold
        method_name="Gaskin Process",
    )
    assert rec.action == "SELL", (
        f"Expected SELL for non-crafting Copper at quality=950, got: {rec.action!r}"
    )


def test_premium_quality_crafting_material_returns_craft() -> None:
    """
    Premium quality (>= 900) with a crafting-relevant material must recommend CRAFT.

    Quantainium at premium quality is the best-case scenario for a mining run.
    The planner should recommend holding it for a crafting run, not selling raw.
    """
    rec = recommend(
        ship_name="Prospector",
        material_name="Quantainium",
        quality=Quality(950),
        method_name="Farron Exchange",
    )
    assert rec.action == "REFINE + CRAFT", (
        f"Expected REFINE + CRAFT for premium Quantainium, got: {rec.action!r}"
    )
    assert rec.quality_tier == "High"
