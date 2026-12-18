"""Build the public demo from fixed examples only. No Git or local record access."""
from pathlib import Path
from survival import dashboard


def render():
    state = dict(branch="main", head="3a90b21c8dde" + "0"*28, changes=2,
                 fingerprint="42bd3196dfee" + "1"*52)
    rows = []
    for minute, note, changes in [
        (48, "Verify rounding on the final invoice.", {}),
        (36, "Compare line totals with the original invoice.", dict(fingerprint="a7e3"*16)),
        (14, "Review the tax branch before continuing.", dict(branch="feature/tax", changes=0,
                                                               head="f58d"*10, fingerprint="bc92"*16))
    ]:
        rows.append(dict(saved=f"2026-12-18T09:{minute}:00+00:00", state={**state, **changes},
                         next=note, decisions=["Keep amounts in integer cents."]))
    return dashboard(state, rows, selected=1, demo=True)


if __name__ == "__main__":
    Path(__file__).with_name("docs").joinpath("recovery.html").write_text(render(), encoding="utf8")
