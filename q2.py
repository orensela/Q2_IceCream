import sys
import os
import numpy as np
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLineEdit, QLabel, QFileDialog, QMessageBox
)
from PySide6.QtGui import QDoubleValidator
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
from matplotlib.figure import Figure


class IceCreamApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Ice Cream Revenue Analysis")
        self.resize(800, 640)

        self.temperatures = []
        self.revenues = []
        self.slope = None
        self.intercept = None
        self.predicted_point = None

        self.init_ui()
        self.load_stylesheet()
        self.plot_data()

    def init_ui(self):
        layout = QVBoxLayout()

        top_bar = QHBoxLayout()
        self.load_btn = QPushButton("Load Data File")
        self.load_btn.clicked.connect(self.load_file)

        self.about_btn = QPushButton("About")
        self.about_btn.clicked.connect(self.show_about)

        top_bar.addWidget(self.load_btn)
        top_bar.addStretch()
        top_bar.addWidget(self.about_btn)
        layout.addLayout(top_bar)

        self.figure = Figure()
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.toolbar = NavigationToolbar2QT(self.canvas, self)

        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas)

        bottom_bar = QHBoxLayout()
        temp_label = QLabel("Predict Revenue for Temp (°C):")
        self.temp_input = QLineEdit()
        self.temp_input.setValidator(QDoubleValidator(-50.0, 60.0, 2))
        self.temp_input.setPlaceholderText("e.g. 25.5")
        self.temp_input.setEnabled(False)
        self.temp_input.returnPressed.connect(self.predict_revenue)

        self.predict_btn = QPushButton("Predict")
        self.predict_btn.setEnabled(False)
        self.predict_btn.clicked.connect(self.predict_revenue)

        self.prediction_label = QLabel("Predicted Revenue: -")

        bottom_bar.addWidget(temp_label)
        bottom_bar.addWidget(self.temp_input)
        bottom_bar.addWidget(self.predict_btn)
        bottom_bar.addWidget(self.prediction_label)
        layout.addLayout(bottom_bar)

        self.setLayout(layout)

    def load_stylesheet(self):
        qss_path = os.path.join(os.path.dirname(__file__), "style.qss")
        if os.path.exists(qss_path):
            with open(qss_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())

    def show_about(self):
        QMessageBox.about(
            self,
            "About",
            "Ice Cream Revenue Analysis Tool\n"
            "Created by: Oren Sela\n"
            "GitHub: https://github.com/orensela/Q2_IceCream"
        )

    def load_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Ice Cream Data File", "", "CSV Files (*.csv)"
        )
        if not file_path:
            return

        self.temperatures = []
        self.revenues = []
        self.predicted_point = None
        self.prediction_label.setText("Predicted Revenue: -")

        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        for line in lines[1:]:
            line = line.strip()
            if line:
                parts = line.split(",")
                temp = float(parts[0].strip())
                rev = float(parts[1].strip())
                self.temperatures.append(temp)
                self.revenues.append(rev)

        self.temp_input.setEnabled(True)
        self.predict_btn.setEnabled(True)
        self.plot_data()

    def predict_revenue(self):
        text = self.temp_input.text().strip()
        if not text or self.slope is None:
            return

        try:
            temp = float(text)
        except ValueError:
            return

        pred_rev = self.slope * temp + self.intercept
        self.predicted_point = (temp, pred_rev)
        self.prediction_label.setText(f"Predicted Revenue: ${pred_rev:.2f}")
        self.plot_data()

    def plot_data(self):
        self.figure.clear()
        ax = self.figure.add_subplot(111)

        if self.temperatures and self.revenues:
            ax.scatter(self.temperatures, self.revenues, s=1)

            self.slope, self.intercept = np.polyfit(self.temperatures, self.revenues, 1)
            x_line = np.array([min(self.temperatures), max(self.temperatures)])
            y_line = self.slope * x_line + self.intercept
            ax.plot(x_line, y_line, color="red", linewidth=1.5)

            sign = "+" if self.intercept >= 0 else "-"
            eq_text = f"y = {self.slope:.2f}x {sign} {abs(self.intercept):.2f}"
            ax.text(
                0.05, 0.92, eq_text,
                transform=ax.transAxes,
                fontsize=11,
                color="red",
                bbox=dict(facecolor="white", alpha=0.8, edgecolor="red")
            )

            if self.predicted_point is not None:
                px, py = self.predicted_point
                ax.scatter([px], [py], color="green", s=80, marker="*", zorder=5)

        ax.set_title("Ice Cream Revenue vs. Temperature")
        ax.set_xlabel("Temperature (°C)")
        ax.set_ylabel("Revenue ($)")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        self.canvas.draw()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = IceCreamApp()
    window.show()
    sys.exit(app.exec())