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

if __name__ == "__main__":
    from survival import fleet_page
    examples = [
        ("Harbor", dict(branch="main", changes=0, status="MATCH", watch="Active or locked")),
        ("Field Notes", dict(branch="fix/tax", changes=4, status="DRIFT", watch="Interrupted")),
        ("Orchard", dict(branch="main", changes=2, status="No capture", watch="Stopped")),
        ("Ledger", dict(branch="release", changes=3, status="MATCH", watch="Stopped")),
        ("Beacon", dict(branch="fix/rounding", changes=1, status="DRIFT", watch="Stopped")),
        ("Northwind", dict(branch="main", changes=0, status="MATCH", watch="Stopped")),
    ]
    Path(__file__).with_name("docs").joinpath("portfolio.html").write_text(
        fleet_page(examples, sample=True), encoding="utf8")
