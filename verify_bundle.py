"""Exercise real desktop widgets using only a temporary, synthetic Git project."""
import os
from pathlib import Path
import subprocess
import tempfile
import time

from ask_desktop import QApplication, Desktop, Recovery, STYLE, ws, kit


def verify(output):
    output.mkdir(exist_ok=False)
    app = QApplication([])
    from PySide6.QtGui import QFontMetrics
    if not all(QFontMetrics(app.font()).inFont(ch) for ch in "Agent Survival Kit 0123456789"):
        raise RuntimeError("Desktop font unavailable")
    app.setStyleSheet(STYLE)
    window = Desktop()
    window.show()

    def idle():
        deadline = time.monotonic() + 45
        while window.future:
            app.processEvents()
            if time.monotonic() > deadline:
                raise TimeoutError("Desktop worker")
            time.sleep(0.01)
        app.processEvents()

    def capture(widget, name):
        app.processEvents()
        if not widget.grab().save(str(output / name)):
            raise RuntimeError("Could not save screenshot")

    start = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp).resolve()
        project = base / "harbor-invoices"
        project.mkdir()
        for args in [["init", "-q", "-b", "invoice-rounding"],
                     ["-c", "user.name=Demo", "-c", "user.email=demo@example.org",
                      "commit", "--allow-empty", "-qm", "Initial invoice model"]]:
            subprocess.run(["git", *args], cwd=project, check=True, capture_output=True)
        window.open(project)
        idle()
        if "No checkpoint" not in window.stats.text():
            raise RuntimeError("Could not open Git worktree")
        Path("src").mkdir()
        invoice = Path("src/invoice.py")
        sample = ("from decimal import Decimal, ROUND_HALF_UP\n\n\n"
                  "def invoice_total(items):\n"
                  '    subtotal = sum(items, Decimal("0"))\n'
                  '    tax = subtotal * Decimal("0.08")\n'
                  "    total = subtotal + tax\n"
                  "    return total.quantize(\n"
                  '        Decimal("0.01"), rounding=ROUND_HALF_UP\n'
                  "    )\n")
        invoice.write_text(sample)
        paths = ["src/invoice.py", "src/tax.py", "test_invoice.py", "fixtures.csv",
                 "src/currency.py", "test_rounding.py", "README.md", "review.md"]
        for index, path in enumerate(paths):
            if index:
                Path(path).write_text("Sample fixture " + str(index))
            if index in (0, 3, 7):
                kit.save(window.directory, dict(version=2,
                    saved=f"2026-12-18T09:{10+index*5:02}:00+00:00",
                    state=kit.snapshot(), next="Review the rounding rule and run the invoice tests.",
                    decisions=["Keep decimal precision through tax calculation.",
                               "Round once, when the final invoice total is calculated."]))
            else:
                kit.capture(window.directory)
                rows, _ = kit.journal(window.directory)
                rows[0]["saved"] = f"2026-12-18T09:{10+index*5:02}:00+00:00"
                kit.atomic_write(window.directory / "auto.json", rows)
        window.refresh()
        idle()
        if window.table.rowCount() < 6 or "MATCH" not in window.stats.text():
            raise RuntimeError("Checkpoint comparison failed")
        password = "synthetic-test-only-passphrase"
        window.vault = ws.Vault(paths[:5], base, password)
        window.enable()
        window.tick()
        idle()
        if "Saved 5/5" not in window.notice.text():
            raise RuntimeError("Backup failed")
        invoice.write_text(sample.split("    return total.quantize")[0]+"    return int(total)\n")
        window.refresh()
        idle()
        if "DRIFT" not in window.stats.text():
            raise RuntimeError("Drift detection failed")
        # Choose a manual entry so that its human-readable decisions are visible.
        row = next(i for i, item in enumerate(window.entries) if item[0] == "Manual" and item[1]["state"]["changes"] == 8)
        window.table.setCurrentCell(row, 0)
        capture(window, "timeline.png")
        window.disarm()
        archive, = base.glob("*.ask")
        head, files = kit.unpack(kit.crypt(archive.read_bytes(), password, True))
        wizard = Recovery(window, head, files)
        wizard.resize(1010, 610)
        wizard.show()
        wizard.list.item(0).setCheckState(kit_check())
        app.processEvents()
        if "+    return total.quantize" not in wizard.preview.toPlainText():
            raise RuntimeError("Diff failed")
        capture(wizard, "recovery.png")
        kit.extract(files, ["src/invoice.py"], base / "restored")
        if (base / "restored" / invoice).read_text() != sample or "int(total)" not in invoice.read_text():
            raise RuntimeError("Selective recovery failed")
        wizard.reject()
        window.close()
        os.chdir(start)
    (output / "verified.txt").write_text("PASS: Git, timeline, vault, drift, diff, recovery")
    return 0


def kit_check():
    from PySide6.QtCore import Qt
    return Qt.CheckState.Checked
