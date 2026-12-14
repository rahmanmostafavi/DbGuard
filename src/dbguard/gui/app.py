"""PySide6 desktop interface for running and exporting audits."""
import os
import sys
from pathlib import Path

from PySide6.QtCore import QObject, QThread, Signal
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from dbguard.core.auditor import run_audit
from dbguard.database.connection import ENV_CONNECTION_STRING
from dbguard.database.sqlserver import fetch_server_and_database
from dbguard.reports.export import write_html_report, write_json_report


class AuditWorker(QObject):
    finished = Signal(object, str)

    def __init__(self, connection_string: str) -> None:
        super().__init__()
        self.connection_string = connection_string

    def run(self) -> None:
        previous = os.environ.get(ENV_CONNECTION_STRING)
        try:
            os.environ[ENV_CONNECTION_STRING] = self.connection_string
            server, database = fetch_server_and_database()
            report = run_audit(server, database)
            self.finished.emit(report, "")
        except Exception as exc:
            self.finished.emit(None, str(exc))
        finally:
            if previous is None:
                os.environ.pop(ENV_CONNECTION_STRING, None)
            else:
                os.environ[ENV_CONNECTION_STRING] = previous
            self.connection_string = ""


class DbGuardWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("DbGuard — SQL Server Health Auditor")
        self.resize(1100, 700)
        self.report = None
        self.thread: QThread | None = None

        root = QWidget()
        layout = QVBoxLayout(root)
        layout.addWidget(QLabel(
            "SQL Server connection string (kept in memory for this audit only):"
        ))

        self.connection_input = QLineEdit()
        self.connection_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.connection_input.setPlaceholderText(
            "DRIVER={ODBC Driver 18 for SQL Server};SERVER=...;DATABASE=...;..."
        )
        layout.addWidget(self.connection_input)

        actions = QHBoxLayout()
        self.audit_button = QPushButton("Run audit")
        self.audit_button.clicked.connect(self.start_audit)
        actions.addWidget(self.audit_button)
        self.json_button = QPushButton("Export JSON")
        self.json_button.setEnabled(False)
        self.json_button.clicked.connect(self.export_json)
        actions.addWidget(self.json_button)
        self.html_button = QPushButton("Export HTML")
        self.html_button.setEnabled(False)
        self.html_button.clicked.connect(self.export_html)
        actions.addWidget(self.html_button)
        layout.addLayout(actions)

        self.status_label = QLabel("Not connected")
        layout.addWidget(self.status_label)
        self.score_label = QLabel("Health score: —")
        self.score_label.setStyleSheet("font-size: 20px; font-weight: 600;")
        layout.addWidget(self.score_label)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["Severity", "Rule", "Object", "Finding", "Recommendation"]
        )
        self.table.horizontalHeader().setSectionResizeMode(
            4, QHeaderView.ResizeMode.Stretch
        )
        self.table.horizontalHeader().setSectionResizeMode(
            3, QHeaderView.ResizeMode.Stretch
        )
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)
        self.setCentralWidget(root)

    def start_audit(self) -> None:
        connection_string = self.connection_input.text().strip()
        if not connection_string:
            QMessageBox.warning(
                self, "Connection required", "Enter a SQL Server connection string."
            )
            return
        self.audit_button.setEnabled(False)
        self.json_button.setEnabled(False)
        self.html_button.setEnabled(False)
        self.status_label.setText("Running read-only audit…")
        self.thread = QThread(self)
        worker = AuditWorker(connection_string)
        worker.moveToThread(self.thread)
        self.thread.started.connect(worker.run)
        worker.finished.connect(self.on_audit_finished)
        worker.finished.connect(self.thread.quit)
        worker.finished.connect(worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.thread.start()
        self.connection_input.clear()

    def on_audit_finished(self, report: object, error: str) -> None:
        self.audit_button.setEnabled(True)
        if error:
            self.report = None
            self.status_label.setText("Audit failed")
            QMessageBox.critical(self, "Audit failed", error)
            return
        self.report = report
        self.status_label.setText(
            f"Server: {report.server_name}    Database: {report.database_name}    "
            f"Findings: {len(report.findings)}"
        )
        self.score_label.setText(f"Health score: {report.health_score}/100")
        self.table.setRowCount(len(report.findings))
        for row, finding in enumerate(report.findings):
            values = (
                finding.severity.value.upper(),
                finding.rule_id,
                finding.object_name or "—",
                finding.title + "\n" + finding.description,
                finding.recommendation or "—",
            )
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setToolTip(value)
                self.table.setItem(row, column, item)
        self.json_button.setEnabled(True)
        self.html_button.setEnabled(True)

    def export_json(self) -> None:
        self._export("json")

    def export_html(self) -> None:
        self._export("html")

    def _export(self, kind: str) -> None:
        if self.report is None:
            return
        extension = "json" if kind == "json" else "html"
        path, _ = QFileDialog.getSaveFileName(
            self, f"Save {kind.upper()} report",
            str(Path.home() / f"dbguard-report.{extension}"),
            f"{kind.upper()} files (*.{extension})",
        )
        if not path:
            return
        try:
            exporter = write_json_report if kind == "json" else write_html_report
            exporter(self.report, path)
            self.status_label.setText(f"{kind.upper()} report saved: {path}")
        except OSError as exc:
            QMessageBox.critical(self, "Export failed", str(exc))


def main() -> None:
    app = QApplication(sys.argv)
    window = DbGuardWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
