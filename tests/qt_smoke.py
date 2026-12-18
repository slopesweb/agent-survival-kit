"""Exercise the installed application with a real Qt event loop."""
import os
import subprocess
import tempfile
import time
from pathlib import Path

os.environ["QT_QPA_PLATFORM"] = "offscreen"
from ask_desktop import QApplication, Desktop, Recovery, STYLE, ws, kit

app = QApplication([])
app.setStyleSheet(STYLE)
window = Desktop()
window.show()


def idle():
    deadline = time.monotonic() + 25
    while window.future or time.monotonic() < deadline - 24.9:
        app.processEvents()
        time.sleep(0.01)
        if time.monotonic() > deadline:
            raise TimeoutError("Desktop worker")


start = os.getcwd()
with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp).resolve()
    project = base / "demo"
    project.mkdir()
    subprocess.run(["git", "init", "-q", str(project)], check=True)
    subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                    "commit", "--allow-empty", "-qm", "initial"], cwd=project, check=True)
    window.open(project)
    idle()
    assert "No checkpoint" in window.stats.text(), window.notice.text()
    Path("invoice").write_bytes(b"draft")
    window.controls[1].click()
    idle()
    assert window.table.rowCount() == 1 and "MATCH" in window.stats.text()
    password = "test-archive-only"
    window.vault = ws.Vault(["invoice"], base, password)
    window.tick()
    idle()
    assert "Saved 1/1" in window.notice.text(), window.notice.text()
    window.disarm()
    Path("invoice").write_bytes(b"changed")
    window.refresh()
    idle()
    assert "DRIFT" in window.stats.text()
    archive, = base.glob("*.ask")
    wizard = Recovery(window, *kit.unpack(kit.crypt(archive.read_bytes(), password, True)))
    wizard.show()
    app.processEvents()
    assert "+draft" in wizard.preview.toPlainText()
    wizard.reject()
    window.close()
    os.chdir(start)
print("Qt desktop verified: launch, capture, timeline, vault, drift and recovery diff")
