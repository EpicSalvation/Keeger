"""
Quality score thresholds and assessment helpers for Keeger.

Quality in Star Citizen is an integer 0–1000 representing ore purity at the
point of extraction. Higher purity means more refined product per unit of raw
ore and, for crafting, better stat rolls on the finished item.

These thresholds are the decision points that route.py uses when deciding what
to recommend. Keeping them here, named and centralised, means every engine
module references the same definitions — changing a threshold is a one-line edit.
"""

from dataclasses import dataclass


# Below this quality score, the refinery overhead (fees + time) exceeds the
# expected value of the recovered product for most ore types. Don't bother
# refining; either discard the load or hold it if market conditions change.
QUALITY_REFINE_MINIMUM: int = 500

# At or above this threshold, ore quality is high enough that the crafted item
# stat roll is meaningfully better than a mid-quality craft. Worth holding the
# ore for a crafting run rather than selling refined product on the open market.
QUALITY_CRAFT_THRESHOLD: int = 700

# Premium ore: top-tier stat rolls on crafted items. Represents the best
# possible input stock for high-demand blueprint runs.
QUALITY_PREMIUM: int = 900


@dataclass
class Quality:
    """Ore quality score in the range 0–1000, with tier classification."""

    value: int

    def __post_init__(self) -> None:
        if not (0 <= self.value <= 1000):
            raise ValueError(f"Quality must be 0–1000, got {self.value}")

    def tier(self) -> str:
        """Return the three-band tier label: 'High', 'Mid', or 'Low'."""
        if self.value >= QUALITY_CRAFT_THRESHOLD:
            return "High"
        if self.value >= QUALITY_REFINE_MINIMUM:
            return "Mid"
        return "Low"


def assess_quality(quality: Quality) -> str:
    """
    Return a human-readable quality tier label for a quality score.

    Labels map directly to the crafted_values tiers in data.blueprints so that
    the engine can look up projected item value without any additional branching.

    Args:
        quality: a Quality instance.

    Returns:
        One of "premium", "high", "mid", or "low". "low" means below the
        refine minimum — the ore should not be processed.
    """
    if quality.value >= QUALITY_PREMIUM:
        return "premium"
    if quality.value >= QUALITY_CRAFT_THRESHOLD:
        return "high"
    if quality.value >= QUALITY_REFINE_MINIMUM:
        return "mid"
    return "low"


def is_worth_refining(quality: Quality) -> bool:
    """
    Return True if the quality score clears the minimum refinement threshold.

    This is a convenience predicate so callers don't import the constant
    directly; it keeps the threshold logic in one place.

    Args:
        quality: a Quality instance.
    """
    return quality.value >= QUALITY_REFINE_MINIMUM


def is_craft_grade(quality: Quality) -> bool:
    """
    Return True if the quality score meets or exceeds the crafting threshold.

    Args:
        quality: a Quality instance.
    """
    return quality.value >= QUALITY_CRAFT_THRESHOLD
