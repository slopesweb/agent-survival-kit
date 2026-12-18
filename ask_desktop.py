"""Agent Survival Desktop. No network services or implicit project scanning."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from PySide6.QtCore import Qt, QTimer, QPoint
from PySide6.QtGui import QFontDatabase, QColor, QIcon, QPainter, QPixmap, QPolygon
from PySide6.QtWidgets import (
    QApplication, QDialog, QFileDialog, QHBoxLayout, QHeaderView, QInputDialog,
    QLabel, QLineEdit, QListWidget, QListWidgetItem, QMainWindow, QMenu, QMessageBox,
    QPlainTextEdit, QPushButton, QSplitter, QSystemTrayIcon, QTableWidget,
    QTableWidgetItem, QTextEdit, QVBoxLayout, QWidget,
)

import ask_workspace as ws
import survival as kit


STYLE = """
QWidget {background:#071521;color:#dcebf3;font-size:14px}
QLabel#brand {font-size:23px;font-weight:bold;color:#43efc4}
QLabel#metric {font-weight:bold;background:#102c3c;color:#bcf6e7;padding:15px;border-radius:9px}
QPushButton {background:#123246;border:1px solid #2c5367;padding:10px;border-radius:7px}
QPushButton:hover {border-color:#42eac0}
QPushButton#primary {background:#42eac0;color:#04201f;font-weight:bold}
QPushButton:disabled {color:#718998;background:#152332}
QListWidget,QTableWidget,QPlainTextEdit,QTextEdit,QLineEdit {
background:#0b2030;border:1px solid #214053;border-radius:7px;padding:6px;
selection-background-color:#206153;selection-color:white}
QTableWidget {alternate-background-color:#0f2737}
QHeaderView::section {background:#103041;color:#abcedb;padding:8px;border:none}
QListWidget::item {padding:8px}
QSplitter::handle {background:#123246}
QToolTip {color:white;background:#123246}
"""


def icon():
    image = QPixmap(64, 64)
    image.fill(QColor("#071521"))
    p = QPainter(image)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setPen(Qt.PenStyle.NoPen)
    for color, coords in [("#38efbc", [(3,56),(30,10),(34,10),(45,30),(39,39),(32,25),(14,56)]),
                          ("#fffaf4", [(12,56),(29,34),(35,40),(44,26),(61,56),(51,56),(44,42),(36,52),(29,46),(21,56)])]:
        p.setBrush(QColor(color))
        p.drawPolygon(QPolygon([QPoint(*pt) for pt in coords]))
    p.fillRect(29, 1, 6, 6, QColor("#ff7639"))
    p.end()
    return QIcon(image)


def button(layout, title, fn, primary=False):
    control = QPushButton(title)
    if primary:
        control.setObjectName("primary")
    control.clicked.connect(lambda: fn())
    layout.addWidget(control)
    return control


def label(text, style=""):
    field = QLabel(text)
    field.setObjectName(style)
    field.setTextFormat(Qt.TextFormat.PlainText)
    field.setWordWrap(True)
    return field


def select_list(names):
    box = QListWidget()
    for name in names:
        item = QListWidgetItem(name)
        item.setCheckState(Qt.CheckState.Unchecked)
        box.addItem(item)
    return box


def selected(box):
    return [box.item(i).text() for i in range(box.count())
            if box.item(i).checkState() == Qt.CheckState.Checked]


def ask_password(parent):
    return QInputDialog.getText(parent, "Encrypted archive", "Passphrase",
                                QLineEdit.EchoMode.Password)


class Recovery(QDialog):
    def __init__(self, parent, head, files):
        super().__init__(parent)
        self.setWindowTitle("Recovery wizard · Review before extracting")
        self.resize(890, 550)
        self.files = files
        layout = QVBoxLayout(self)
        layout.setSpacing(18)
        layout.setContentsMargins(22, 22, 22, 22)
        layout.addWidget(label("01   Select files     /     02   Compare     /     03   Extract a copy", "brand"))
        layout.addWidget(label("Archive commit " + head + " · Current files remain untouched."))
        split = QSplitter()
        self.list = select_list(files)
        self.preview = QTextEdit()
        self.preview.setReadOnly(True)
        self.preview.setFont(QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont))
        self.preview.setStyleSheet("font-family: monospace; font-size: 15px; padding: 12px")
        split.addWidget(self.list)
        split.addWidget(self.preview)
        split.setSizes([260, 600])
        layout.addWidget(split, 1)
        self.info = label("")
        layout.addWidget(self.info)
        button(layout, "Extract selected files to a new folder…", self.restore, True)
        self.list.currentTextChanged.connect(self.compare)
        self.list.setCurrentRow(0)

    def compare(self, name):
        data = self.files[name]
        self.info.setText(f"{len(data)} bytes  ·  SHA-256 {hashlib.sha256(data).hexdigest()}")
        self.preview.clear()
        try:
            lines = ws.diff_lines(name, data)
        except (ValueError, OSError):
            lines = ["Cannot compare this path."]
        for line in lines:
            self.preview.setTextColor(QColor({"+":"#45f1bf", "-":"#ff947b", "@":"#76baff"}.get(line[:1], "#c8dbe7")))
            self.preview.insertPlainText(line + "\n")
        self.preview.verticalScrollBar().setValue(0)

    def restore(self):
        names = selected(self.list)
        if not names:
            QMessageBox.information(self, "Selection", "Check at least one file first.")
            return
        parent = QFileDialog.getExistingDirectory(self, "Choose a trusted parent outside this project")
        if not parent:
            return
        target = Path(parent).resolve() / ("recovered-" + os.urandom(5).hex())
        if target.is_relative_to(Path.cwd().resolve()):
            QMessageBox.warning(self, "Recovery", "Choose a folder outside this worktree.")
            return
        if QMessageBox.question(self, "Confirm extraction", f"Write {len(names)} files to {target}?") != QMessageBox.StandardButton.Yes:
            return
        try:
            kit.extract(self.files, names, target)
        except (ValueError, OSError):
            QMessageBox.warning(self, "Recovery", "Extraction failed. Check the destination for partial output.")
            return
        QMessageBox.information(self, "Recovered", str(target))
        self.accept()


class Desktop(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Agent Survival Kit · Desktop 0.6.0")
        self.setWindowIcon(icon())
        self.resize(1140, 720)
        self.directory = self.vault = self.future = None
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.entries = []
        body = QWidget()
        self.setCentralWidget(body)
        outer = QVBoxLayout(body)
        outer.setContentsMargins(24, 22, 24, 20)
        outer.setSpacing(14)
        bar = QHBoxLayout()
        outer.addLayout(bar)
        symbol = QLabel()
        symbol.setPixmap(self.windowIcon().pixmap(44, 44))
        bar.addWidget(symbol)
        bar.addWidget(label("Agent Survival Kit", "brand"), 1)
        button(bar, "Discover projects", self.discover)
        button(bar, "Open project", self.choose, True)
        self.project = label("Open a trusted Git project to begin.")
        outer.addWidget(self.project)
        self.stats = label("Agent health   /   No project selected", "metric")
        outer.addWidget(self.stats)
        line = QHBoxLayout()
        outer.addLayout(line)
        self.controls = [button(line, name, fn) for name, fn in [
            ("Refresh", self.refresh), ("Capture now", lambda: self.refresh(True)),
            ("Auto Vault", self.configure), ("Recover files", self.recover)]]
        self.stop = button(line, "Stop vault", self.disarm)
        outer.addWidget(label("TIME MACHINE     /     Select a checkpoint to review the recorded plan"))
        split = QSplitter()
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Saved UTC", "Source", "Branch", "Paths"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().hide()
        self.table.setShowGrid(False)
        self.table.verticalHeader().setDefaultSectionSize(43)
        self.table.setAlternatingRowColors(True)
        self.table.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.currentCellChanged.connect(self.inspect)
        split.addWidget(self.table)
        self.detail = QPlainTextEdit()
        self.detail.setReadOnly(True)
        split.addWidget(self.detail)
        split.setSizes([650, 350])
        outer.addWidget(split, 1)
        self.notice = label("Local only   ·   Auto Vault off   ·   EXTUTIL")
        outer.addWidget(self.notice)
        self.tray = None
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray = QSystemTrayIcon(self.windowIcon(), self)
            self.menu = QMenu(self)
            self.menu.addAction("Show desktop", self.showNormal)
            self.menu.addAction("Stop Auto Vault", self.disarm)
            self.menu.addAction("Quit", self.close)
            self.tray.setContextMenu(self.menu)
            self.tray.setToolTip("Agent Survival Kit")
            self.tray.activated.connect(lambda *_: self.showNormal())
            self.tray.show()
            button(bar, "Hide to tray", self.hide)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.poll = QTimer(self)
        self.poll.timeout.connect(self.finish)
        self.enable()

    def enable(self):
        for control in self.controls:
            control.setEnabled(self.directory is not None)
        self.stop.setEnabled(self.vault is not None)
        self.controls[2].setEnabled(bool(self.directory) and not self.vault)

    def choose(self):
        if self.vault or self.future:
            self.notice.setText("Stop Auto Vault before changing projects.")
            return
        folder = QFileDialog.getExistingDirectory(self, "Open trusted Git worktree")
        if folder:
            self.open(folder)

    def discover(self):
        if self.vault or self.future:
            self.notice.setText("Stop Auto Vault before changing projects.")
            return
        folder = QFileDialog.getExistingDirectory(self, "Scan up to three levels below this folder")
        if not folder:
            return
        choices = [str(p) for p in ws.discover(folder)]
        if not choices:
            self.notice.setText("No Git projects found.")
            return
        value, ok = QInputDialog.getItem(self, "Projects", "Choose a trusted project", choices, 0, False)
        if ok:
            self.open(value)

    def open(self, folder):
        if self.vault or self.future:
            self.notice.setText("Stop the vault and wait for pending work before switching projects.")
            return
        try:
            directory = ws.open_project(folder)
        except (OSError, ValueError, subprocess.SubprocessError):
            self.notice.setText("Cannot open this repository. Check Git and the project root.")
            return
        self.directory = directory
        self.entries = []
        self.table.setRowCount(0)
        self.detail.clear()
        self.project.setText("WORKTREE    /    " + Path.cwd().name)
        self.project.setToolTip(str(Path.cwd()))
        self.stats.setText("Reading Git state…")
        self.enable()
        self.refresh()

    def refresh(self, capture=False):
        if self.future:
            return
        def read():
            result = kit.capture(self.directory) if capture else "Refreshed"
            return result, kit.snapshot(), ws.timeline(self.directory), kit.observer(self.directory)
        self.submit(read, self.render)

    def submit(self, work, done):
        self.centralWidget().setEnabled(False)
        self.future = self.pool.submit(work)
        self.done = done
        self.poll.start(80)

    def finish(self):
        if not self.future.done():
            return
        self.poll.stop()
        future, self.future = self.future, None
        self.centralWidget().setEnabled(True)
        try:
            value = future.result()
        except Exception as error:
            self.disarm()
            self.stats.setText("Review required · data may be stale")
            self.notice.setText(str(error) if type(error) is ValueError else "Operation failed. Check Git, permissions and available storage.")
            if self.tray:
                self.tray.showMessage("Agent Survival Kit", "Operation failed. Open Desktop to review.")
            return
        self.done(value)

    def render(self, payload):
        result, self.state, self.entries, watch = payload
        status = "No checkpoint"
        if self.entries:
            status = "MATCH" if self.entries[0][1]["state"] == self.state else "DRIFT"
        self.stats.setText(f"Agent health   /   {status}    ·    {self.state['branch']}    ·    {self.state['changes']} changed paths    ·    CLI monitor  {watch}    ·    Auto Vault  {'ON' if self.vault else 'OFF'}")
        self.table.setRowCount(0)
        self.detail.clear()
        for i, (source, row) in enumerate(self.entries):
            self.table.insertRow(i)
            for j, field in enumerate([row["saved"][:19].replace("T", " "), source, row["state"]["branch"], str(row["state"]["changes"])]):
                self.table.setItem(i, j, QTableWidgetItem(field))
        if self.entries:
            self.table.setCurrentCell(0, 0)
        self.notice.setText(result)

    def inspect(self, index, *_):
        if index < 0 or index >= len(self.entries):
            return
        row = self.entries[index][1]
        delta = [k for k in self.state if self.state[k] != row["state"][k]]
        self.detail.setPlainText("\n\n".join(["DRIFT · " + ", ".join(delta) if delta else "MATCH",
            "COMMIT   /   " + row["state"]["head"][:12], "NEXT STEP\n" + row["next"], *["DECISION\n" + item for item in row["decisions"]]]))

    def configure(self):
        try:
            names = ws.changed()
        except (OSError, subprocess.SubprocessError):
            self.notice.setText("Could not list Git changes.")
            return
        if not names:
            self.notice.setText("No eligible changed files. Save an edit first.")
            return
        dialog = QDialog(self)
        dialog.setWindowTitle("Auto Vault · Choose files")
        dialog.resize(510, 390)
        layout = QVBoxLayout(dialog)
        layout.addWidget(label("Only checked paths are eligible. Runs every 30 seconds until stopped. Archives accumulate."))
        box = select_list(names)
        layout.addWidget(box)
        button(layout, "Choose storage…", dialog.accept, True)
        if not dialog.exec() or not selected(box):
            return
        folder = QFileDialog.getExistingDirectory(self, "Private storage outside the repository")
        if not folder:
            return
        password, ok = ask_password(self)
        if not ok:
            return
        repeat, ok = QInputDialog.getText(self, "Auto Vault", "Repeat passphrase", QLineEdit.EchoMode.Password)
        if not ok or repeat != password:
            self.notice.setText("Cancelled or passphrases differ.")
            return
        try:
            self.vault = ws.Vault(selected(box), folder, password)
        except (OSError, ValueError, subprocess.SubprocessError):
            self.notice.setText("Use a named branch, an external folder and at least 16 characters.")
            return
        self.enable()
        self.timer.start(30000)
        self.tick()

    def tick(self):
        if not self.vault or self.future:
            return
        vault = self.vault
        def run():
            result = vault.tick()
            return result, kit.snapshot(), ws.timeline(self.directory), kit.observer(self.directory)
        self.submit(run, self.render)

    def disarm(self):
        self.timer.stop()
        self.vault = None
        self.enable()
        self.stats.setText(self.stats.text().replace("Vault  ON", "Vault  OFF"))
        self.notice.setText("Auto Vault off. A pending write may still finish.")

    def recover(self):
        if self.vault:
            self.notice.setText("Stop Auto Vault before opening a backup.")
            return
        path, _ = QFileDialog.getOpenFileName(self, "Choose archive", "", "Vault (*.ask)")
        if not path:
            return
        password, ok = ask_password(self)
        if ok:
            def show(result):
                wizard = Recovery(self, *result)
                wizard.exec()
                wizard.deleteLater()
            self.submit(lambda: kit.unpack(kit.crypt(kit.sealed(Path(path)), password, True)), show)

    def closeEvent(self, event):
        if self.future:
            self.showNormal()
            self.notice.setText("Wait for the current operation before quitting.")
            event.ignore()
            return
        self.disarm()
        self.pool.shutdown(wait=False)
        if self.tray:
            self.tray.hide()
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    window = Desktop()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
