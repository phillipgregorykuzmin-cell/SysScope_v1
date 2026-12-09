import os
import sys

import psutil
from PySide6.QtCore import QSettings, QTimer
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QProgressBar,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


class SysScope(QWidget):
    def __init__(self):
        super().__init__()

        self.settings = QSettings("SysScope", "SysScope")

        self.setWindowTitle("SysScope System Analyzer")
        self.resize(600, 450)
        self.setMinimumSize(400, 300)

        geometry = self.settings.value("geometry")
        if geometry:
            self.restoreGeometry(geometry)

        self.setStyleSheet("""
            QWidget {
                background-color: #1e1e2e;
                color: white;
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

        self.title_label = QLabel("SysScope")
        layout.addWidget(self.title_label)

        self.cpu_label = QLabel("CPU Usage")
        layout.addWidget(self.cpu_label)

        self.cpu_bar = QProgressBar()
        self.cpu_bar.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )
        layout.addWidget(self.cpu_bar, 1)

        self.ram_label = QLabel("RAM Usage")
        layout.addWidget(self.ram_label)

        self.ram_bar = QProgressBar()
        self.ram_bar.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )
        layout.addWidget(self.ram_bar, 1)

        self.storage_label = QLabel("Storage")
        layout.addWidget(self.storage_label)

        self.storage_bar = QProgressBar()
        self.storage_bar.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )
        layout.addWidget(self.storage_bar, 1)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_stats)
        self.timer.start(1000)

        self.update_stats()
        self.update_text_sizes()

        if self.settings.value("maximized", False, type=bool):
            self.showMaximized()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_text_sizes()

    def update_text_sizes(self):
        scale = max(0.75, min(self.width() / 600, 1.5))

        labels = (
            (self.title_label, 28, True),
            (self.cpu_label, 16, False),
            (self.ram_label, 16, False),
            (self.storage_label, 16, False),
        )

        for label, base_size, bold in labels:
            font = label.font()
            font.setPixelSize(round(base_size * scale))
            font.setBold(bold)
            label.setFont(font)

    def closeEvent(self, event):
        self.settings.setValue("geometry", self.saveGeometry())
        self.settings.setValue("maximized", self.isMaximized())
        event.accept()

    def update_stats(self):
        cpu = psutil.cpu_percent()
        memory = psutil.virtual_memory()
        storage = psutil.disk_usage(os.path.abspath(os.sep))

        ram_percent = round(memory.percent)
        ram_used_gb = memory.used / (1024 ** 3)
        ram_total_gb = memory.total / (1024 ** 3)

        self.cpu_bar.setValue(round(cpu))
        self.ram_bar.setValue(ram_percent)
        self.storage_bar.setValue(storage_percent := round(storage.percent))

        self.cpu_label.setText(f"CPU Usage: {cpu:.1f}%")
        self.ram_label.setText(
            f"RAM Usage: {ram_used_gb:.1f} GB / {ram_total_gb:.1f} GB "
            f"({ram_percent}%)"
        )
        self.storage_label.setText(f"Storage Used: {storage.percent:.1f}%")


def main():
    app = QApplication(sys.argv)
    window = SysScope()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
