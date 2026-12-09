import sys
import psutil

from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout,
    QLabel, QProgressBar
)
from PySide6.QtCore import QTimer, QSettings


class SysScope(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("SysScope System Analyzer")
        self.settings = QSettings("SysScope", "SysScope")

        self.resize(600, 450)
        self.setMinimumSize(400, 300)

        geometry = self.settings.value("geometry")
        if geometry:
            self.restoreGeometry(geometry)

        if self.settings.value("maximized", False, type=bool):
            self.showMaximized()

        self.setStyleSheet("""
            QWidget {
                background-color: #1e1e2e;
                color: white;
                font-size: 16px;
            }
            QProgressBar {
                border: none;
                background: #313244;
                height: 18px;
                border-radius: 5px;
            }
            QProgressBar::chunk {
                background: #89b4fa;
                border-radius: 5px;
            }
        """)

        layout = QVBoxLayout(self)

        title = QLabel("SysScope")
        title.setStyleSheet("font-size: 28px; font-weight: bold;")
        layout.addWidget(title)

        self.cpu_label = QLabel("CPU Usage")
        layout.addWidget(self.cpu_label)

        self.cpu_bar = QProgressBar()
        layout.addWidget(self.cpu_bar)

        self.ram_label = QLabel("RAM Usage")
        layout.addWidget(self.ram_label)

        self.ram_bar = QProgressBar()
        layout.addWidget(self.ram_bar)

        self.storage_label = QLabel("Storage")
        layout.addWidget(self.storage_label)

        self.storage_bar = QProgressBar()
        layout.addWidget(self.storage_bar)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_stats)
        self.timer.start(1000)

        self.update_stats()

    def closeEvent(self, event):
        self.settings.setValue("geometry", self.saveGeometry())
        self.settings.setValue("maximized", self.isMaximized())
        event.accept()

    def update_stats(self):
        cpu = psutil.cpu_percent(interval=None)
        ram = psutil.virtual_memory().percent
        storage = psutil.disk_usage("/")

        cpu_value = round(cpu)
        ram_value = round(ram)
        storage_value = round(storage.percent)

        self.cpu_bar.setValue(cpu_value)
        self.ram_bar.setValue(ram_value)
        self.storage_bar.setValue(storage_value)

        self.cpu_label.setText(f"CPU Usage: {cpu}%")
        self.ram_label.setText(f"RAM Usage: {ram}%")
        self.storage_label.setText(f"Storage Used: {storage.percent}%")

        self.cpu_bar.setFormat(f"{cpu_value}%")
        self.ram_bar.setFormat(f"{ram_value}%")
        self.storage_bar.setFormat(f"{storage_value}%")



def main():
    app = QApplication(sys.argv)
    window = SysScope()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
