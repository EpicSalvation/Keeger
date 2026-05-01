"""
Keeger command-line interface — thin wrapper around the engine.

Accepts the same four inputs the GUI accepts, calls the identical engine
functions, and prints a plain-text summary. No logic lives here beyond argument
parsing and output formatting.

Usage:
    python cli.py --ship prospector --material quantainium --quality 750 --method farron

Method names are matched case-insensitively and may be partial (e.g. "farron"
matches "Farron Exchange"). If multiple methods match the prefix the first
alphabetical match is used and a warning is printed.
"""

import argparse
import sys

from data.materials import MATERIALS
from data.ships import SHIPS
from engine.quality import Quality
from engine.refinery import method_display_names
from engine.route import recommend


# ---------------------------------------------------------------------------
# Input resolution — fuzzy matching so the CLI is pleasant to type in.
# ---------------------------------------------------------------------------

def _resolve_name(raw: str, valid: list[str], label: str) -> str:
    """
    Case-insensitively find the best match for `raw` in `valid`.

    Tries exact match first, then prefix match, then substring match.
    Prints a warning when a non-exact match is used.

    Args:
        raw:   the user-supplied string.
        valid: list of canonical names to match against.
        label: human-readable label for error messages (e.g. "ship").

    Returns:
        The matched canonical name.

    Raises:
        SystemExit if no match is found.
    """
    lower = raw.lower()
    # Exact match (case-insensitive).
    for name in valid:
        if name.lower() == lower:
            return name
    # Prefix match — "farron" → "Farron Exchange".
    matches = [n for n in valid if n.lower().startswith(lower)]
    if len(matches) == 1:
        print(f"[info] Resolved {label} {raw!r} → {matches[0]!r}")
        return matches[0]
    if len(matches) > 1:
        chosen = sorted(matches)[0]
        print(
            f"[warn] Ambiguous {label} {raw!r} matches {matches}; using {chosen!r}"
        )
        return chosen
    # Substring match as a last resort.
    matches = [n for n in valid if lower in n.lower()]
    if matches:
        chosen = sorted(matches)[0]
        print(f"[info] Resolved {label} {raw!r} → {chosen!r} (substring match)")
        return chosen
    print(
        f"[error] Unknown {label}: {raw!r}\n"
        f"        Valid options: {', '.join(sorted(valid))}",
        file=sys.stderr,
    )
    sys.exit(1)


# ---------------------------------------------------------------------------
# Output formatting — converts the Recommendation dataclass to plain text.
# ---------------------------------------------------------------------------

def _format_output(rec, ship_name: str, material_name: str, method_name: str) -> str:
    """Return a multi-line plain-text summary of a Recommendation."""
    lines = [
        "─" * 60,
        "  KEEGER Mining Run Summary",
        "─" * 60,
        f"  Ship        : {ship_name}",
        f"  Material    : {material_name}",
        f"  Method      : {method_name}",
        f"  Quality tier: {rec.quality_tier}",
        "─" * 60,
        f"  Cargo cap.  : {rec.cargo_scu} SCU",
        f"  Refined yld : {rec.yield_scu:.1f} SCU",
        f"  Sale value  : {rec.sale_value:,.0f} aUEC",
        "─" * 60,
        f"  ACTION      : {rec.action}",
        "",
        f"  Rationale   : {rec.rationale}",
        "─" * 60,
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def main() -> None:
    """Parse arguments, call the engine, and print results."""
    parser = argparse.ArgumentParser(
        prog="keeger",
        description="Star Citizen Alpha 4.7 mining run planner",
    )
    parser.add_argument(
        "--ship", required=True,
        help="Ship name (e.g. prospector, mole)",
    )
    parser.add_argument(
        "--material", required=True,
        help="Ore name (e.g. quantainium, laranite)",
    )
    parser.add_argument(
        "--quality", required=True, type=int,
        help="Quality score 0–1000",
    )
    parser.add_argument(
        "--method", required=True,
        help="Refinery method (e.g. farron, electrostarolysis)",
    )

    args = parser.parse_args()

    try:
        quality = Quality(args.quality)
    except ValueError as exc:
        parser.error(str(exc))

    ship_name = _resolve_name(args.ship, list(SHIPS.keys()), "ship")
    material_name = _resolve_name(args.material, list(MATERIALS.keys()), "material")
    method_name = _resolve_name(args.method, method_display_names(), "method")

    rec = recommend(
        ship_name=ship_name,
        material_name=material_name,
        quality=quality,
        method_name=method_name,
    )

    print(_format_output(rec, ship_name, material_name, method_name))


if __name__ == "__main__":
    main()
