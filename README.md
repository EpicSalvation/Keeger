# Keeger

Star Citizen Alpha 4.7 mining run planner — helps you decide whether to refine
and sell ore, or refine and craft with it, based on material quality, ship
loadout, and refinery method.

---

## Install

```
pip install FreeSimpleGUI
```

No other external dependencies. Python 3.10+ required.

---

## Run the GUI

```
python keeger/gui.py
```

Select your ship, material, quality score, and refinery method, then click
**Calculate**. The right panel shows estimated refined yield, sale value, and
a recommendation (SELL / REFINE + CRAFT / HOLD — QUALITY TOO LOW) with a
one-line rationale.

---

## Run the CLI

```
python keeger/cli.py --ship prospector --material quantainium --quality 750 --method farron
```

Ship, material, and method names are matched case-insensitively and support
partial input (e.g. `farron` resolves to `Farron Exchange`). Prints a plain-text
summary matching the GUI output fields.

---

## Run the tests

```
python -m pytest keeger/tests/
```

---

## Data accuracy

All game data is based on Star Citizen Alpha 4.7. Values marked `# approximate`
in the source files are community-consensus estimates reverse-engineered from
player data — they should be verified against current community sources (e.g.
sc-trade.tools, the Star Citizen wiki, or RSI Spectrum) before committing to a
large mining run, as commodity prices and refinery parameters shift between
patches.

The Therion refinery processing method is absent from `data/refineries.py`
pending reliable yield/cost/time data.
