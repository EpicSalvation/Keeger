"""
Keeger graphical interface — presentation layer only.

This module owns the window layout, event loop, and display logic.
It contains zero business logic. Every event handler does exactly three things:
  1. Read widget values from the window.
  2. Call an engine function with those values.
  3. Update the layout with the result.

If an event handler ever branches on material type, checks a threshold, or
modifies a value before displaying it, that logic belongs in engine/route.py.

Requires FreeSimpleGUI:
    pip install FreeSimpleGUI
"""

import FreeSimpleGUI as sg

from data.materials import MATERIALS
from data.ships import SHIPS
from engine.refinery import method_display_names
from engine.route import recommend, Recommendation


# ---------------------------------------------------------------------------
# Layout helpers — build column contents separately for readability.
# These are plain data structures; nothing here computes a result.
# ---------------------------------------------------------------------------

def _make_left_column() -> list:
    """Return the input controls that make up the left column."""
    ship_names = sorted(SHIPS.keys())
    material_names = sorted(MATERIALS.keys())
    method_names = method_display_names()

    return [
        [sg.Text("Keeger — Mining Run Planner", font=("Any", 14, "bold"))],
        [sg.HorizontalSeparator()],
        [sg.Text("Ship", size=(18, 1)),
         sg.Combo(ship_names, default_value=ship_names[0],
                  key="-SHIP-", readonly=True, size=(22, 1))],
        [sg.Text("Material", size=(18, 1)),
         sg.Combo(material_names, default_value=material_names[0],
                  key="-MATERIAL-", readonly=True, size=(22, 1))],
        [sg.Text("Quality score (0–1000)", size=(18, 1)),
         sg.Input(default_text="750", key="-QUALITY-", size=(24, 1))],
        [sg.Text("Refinery method", size=(18, 1)),
         sg.Combo(method_names, default_value="Farron Exchange",
                  key="-METHOD-", readonly=True, size=(22, 1))],
        [sg.VPush()],
        [sg.Button("Calculate", key="-CALC-", size=(14, 1)),
         sg.Button("Quit", key="-QUIT-", size=(10, 1))],
    ]


def _make_right_column() -> list:
    """Return the output display elements that make up the right column."""
    placeholder = "—"
    label_w = 24
    value_w = 28

    return [
        [sg.Text("Results", font=("Any", 14, "bold"))],
        [sg.HorizontalSeparator()],
        [sg.Text("Cargo capacity (SCU):", size=(label_w, 1)),
         sg.Text(placeholder, key="-OUT-CARGO-", size=(value_w, 1))],
        [sg.Text("Est. refined yield (SCU):", size=(label_w, 1)),
         sg.Text(placeholder, key="-OUT-YIELD-", size=(value_w, 1))],
        [sg.Text("Est. sale value (aUEC):", size=(label_w, 1)),
         sg.Text(placeholder, key="-OUT-VALUE-", size=(value_w, 1))],
        [sg.HorizontalSeparator()],
        [sg.Text("Recommendation:", size=(label_w, 1)),
         sg.Text(placeholder, key="-OUT-ACTION-", size=(value_w, 1),
                 font=("Any", 11, "bold"))],
        [sg.Text("Rationale:", size=(label_w, 1))],
        [sg.Multiline(placeholder, key="-OUT-RATIONALE-",
                      size=(52, 4), disabled=True, no_scrollbar=True)],
    ]


# ---------------------------------------------------------------------------
# Display update — the only place formatted strings are built.
# Formatting is presentation; it does not belong in the engine.
# ---------------------------------------------------------------------------

def _update_results(window: sg.Window, rec: Recommendation) -> None:
    """Push a completed Recommendation into the result widgets."""
    window["-OUT-CARGO-"].update(f"{rec.cargo_scu} SCU")
    window["-OUT-YIELD-"].update(f"{rec.yield_scu:.1f} SCU")
    window["-OUT-VALUE-"].update(f"{rec.sale_value:,.0f} aUEC")
    window["-OUT-ACTION-"].update(rec.action)
    window["-OUT-RATIONALE-"].update(rec.rationale)


def _show_error(window: sg.Window, message: str) -> None:
    """Display an error state in the results panel without crashing the loop."""
    window["-OUT-CARGO-"].update("—")
    window["-OUT-YIELD-"].update("—")
    window["-OUT-VALUE-"].update("—")
    window["-OUT-ACTION-"].update("Input error")
    window["-OUT-RATIONALE-"].update(message)


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def main() -> None:
    """Open the Keeger window and run the event loop until the user quits."""
    sg.theme("DarkGrey13")

    layout = [
        [
            sg.Column(_make_left_column(), vertical_alignment="top",
                      pad=((10, 20), 10)),
            sg.VSeparator(),
            sg.Column(_make_right_column(), vertical_alignment="top",
                      pad=((20, 10), 10)),
        ]
    ]

    window = sg.Window(
        "Keeger — Star Citizen Mining Planner",
        layout,
        resizable=False,
        finalize=True,
    )

    while True:
        event, values = window.read()

        if event in (sg.WIN_CLOSED, "-QUIT-"):
            break

        if event == "-CALC-":
            # Parse and validate the quality input before calling the engine.
            # Everything else (ship, material, method) comes from locked dropdowns
            # and is guaranteed to be a valid key.
            raw_quality = values["-QUALITY-"].strip()
            try:
                quality = int(raw_quality)
            except ValueError:
                _show_error(window, f"Quality must be an integer 0–1000, got: {raw_quality!r}")
                continue

            if not (0 <= quality <= 1000):
                _show_error(window, f"Quality {quality} is out of range (0–1000).")
                continue

            # Hand off to the engine — no logic here, just a function call.
            rec = recommend(
                ship_name=values["-SHIP-"],
                material_name=values["-MATERIAL-"],
                quality=quality,
                method_name=values["-METHOD-"],
            )
            _update_results(window, rec)

    window.close()


if __name__ == "__main__":
    main()
