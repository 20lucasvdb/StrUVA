## NOAH ZEEMAN - 15494365 - Universiteit van Amsterdam
## NSP2 - ECPC - Graphical user interfaces "Pythondaq: check, dubbelcheck"
## 27 Nov '26 / 03 Dec. '26 (latest change))

"""Graphical user interface for the diode experiment.

Provides graphical widgets for selecting an Arduino, setting measurement
parameters, plotting results and saving measurement data using functions
from diode_experiment.py and arduino_device.py.
"""

import sys
import csv
from pathlib import Path

import numpy as np
import pyqtgraph as pg

from PySide6 import QtWidgets
from PySide6.QtCore import Slot
from PySide6.QtWidgets import QLabel, QComboBox, QPlainTextEdit

from pythondaq.diode_experiment import DiodeExperiment
from pythondaq.arduino_device import ArduinoVISADevice, list_resources


class UserInterface(QtWidgets.QMainWindow):
    """Graphical user interface for the diode experiment."""

    def __init__(self) -> None:
        """ Initialise the graphical interface, draws the widgets to default values """
        
        super().__init__()


        self.setWindowTitle("PythonDAQ - Diode Experiment")
        self.resize(1000, 500)


        central_widget = QtWidgets.QWidget()
        self.setCentralWidget(central_widget)


        main_layout = QtWidgets.QHBoxLayout()
        central_widget.setLayout(main_layout)


        left_layout = QtWidgets.QVBoxLayout()
        right_layout = QtWidgets.QVBoxLayout()

        main_layout.addLayout(left_layout, stretch=3)
        main_layout.addLayout(right_layout, stretch=2)


        right_layout.addWidget(QLabel("Arduino"))

        arduino_layout = QtWidgets.QHBoxLayout()
        right_layout.addLayout(arduino_layout)

        self.combo = QComboBox()
        self.refresh_button = QtWidgets.QPushButton("Refresh")

        arduino_layout.addWidget(self.combo, stretch=1)
        arduino_layout.addWidget(self.refresh_button)


        layout_line_1 = QtWidgets.QHBoxLayout()
        right_layout.addLayout(layout_line_1)

        label_1 = QLabel("Start waarde (V)")

        self.start_spinbox = QtWidgets.QDoubleSpinBox()
        self.start_spinbox.setRange(0.0, 3.3)
        self.start_spinbox.setSingleStep(0.01)
        self.start_spinbox.setValue(0.0)

        layout_line_1.addWidget(label_1)
        layout_line_1.addWidget(self.start_spinbox)


        layout_line_2 = QtWidgets.QHBoxLayout()
        right_layout.addLayout(layout_line_2)

        label_2 = QLabel("Stop waarde (V)")

        self.stop_spinbox = QtWidgets.QDoubleSpinBox()
        self.stop_spinbox.setRange(0.0, 3.3)
        self.stop_spinbox.setSingleStep(0.01)
        self.stop_spinbox.setValue(3.3)

        layout_line_2.addWidget(label_2)
        layout_line_2.addWidget(self.stop_spinbox)


        layout_line_3 = QtWidgets.QHBoxLayout()
        right_layout.addLayout(layout_line_3)

        label_3 = QLabel("Stapgrootte (V)")

        self.step_spinbox = QtWidgets.QDoubleSpinBox()
        self.step_spinbox.setRange(0.01, 1.0)
        self.step_spinbox.setSingleStep(0.01)
        self.step_spinbox.setValue(0.01)

        layout_line_3.addWidget(label_3)
        layout_line_3.addWidget(self.step_spinbox)


        layout_line_4 = QtWidgets.QHBoxLayout()
        right_layout.addLayout(layout_line_4)

        label_4 = QLabel("Herhaalmetingen")

        self.repeats_spinbox = QtWidgets.QSpinBox()
        self.repeats_spinbox.setRange(1, 100)
        self.repeats_spinbox.setValue(5)

        layout_line_4.addWidget(label_4)
        layout_line_4.addWidget(self.repeats_spinbox)


        layout_line_5 = QtWidgets.QHBoxLayout()
        right_layout.addLayout(layout_line_5)

        self.log_box = QtWidgets.QPlainTextEdit()
        self.log_box.setReadOnly(True)

        layout_line_5.addWidget(self.log_box)


        self.scan_button = QtWidgets.QPushButton("Scan")
        self.scan_button.setEnabled(False)

        right_layout.addWidget(self.scan_button)
        right_layout.addStretch()


        self.graph = pg.PlotWidget()

        self.graph.setTitle("I - V plot")
        self.graph.setLabel("left", "Current", units="mA")
        self.graph.setLabel("bottom", "Voltage", units="V")
        self.graph.showGrid(x=True, y=True)

        left_layout.addWidget(self.graph)


        bottom_layout = QtWidgets.QHBoxLayout()
        left_layout.addLayout(bottom_layout)

        self.id_label = QLabel("Arduino ID: Not connected")

        self.save_button = QtWidgets.QPushButton("Save")
        self.save_button.setEnabled(False)

        bottom_layout.addWidget(self.id_label)
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.save_button)

        self.refresh_button.clicked.connect(self.refresh_ports)
        self.combo.textActivated.connect(self.id_string)
        self.scan_button.clicked.connect(self.start_scan)
        self.save_button.clicked.connect(self.save_data)

        self.refresh_ports()

    @Slot()
    def refresh_ports(self) -> None:
        """Refresh the list of available Arduino ports."""

        self.scan_button.setEnabled(False)
        self.combo.clear()
        self.log_box.appendPlainText("Searching for Arduino's...")
        self.combo.addItems(list_resources())
        self.combo.setCurrentIndex(-1)
        self.combo.setPlaceholderText("Select Arduino")
        self.id_label.setText("Arduino ID: Not connected")
        self.log_box.appendPlainText("Refresh completed!")

    @Slot(str)
    def id_string(self, port: str) -> None:
        """Display the identification string of the selected Arduino,
        enables scan button when connected.
        
        Args:
            port (str): port where Arduino is connected on
        """

        self.scan_button.setEnabled(False)
        
        if not port:
            return self.log_box.appendPlainText("Select an Arduino")

        device = ArduinoVISADevice(port)
        identification = device.get_identification()
        self.id_label.setText(identification)
        self.scan_button.setEnabled(True)
        self.log_box.appendPlainText(f"Connected to {port}, ID: {identification}")

    @Slot()
    def start_scan(self) -> None:
        """Perform scan and plot measurement to the graph
        
        Takes arguments from spinboxes to scan the selected Arduino, 
        plots graph and saves rows for saving to .csv file (optional)"""

        port = self.combo.currentText()
        start, stop = self.start_spinbox.value(), self.stop_spinbox.value()
        repeats, stepsize = self.repeats_spinbox.value(), self.step_spinbox.value()

        if not port:
            return self.log_box.appendPlainText("Select an Arduino")

        if start >= stop:
            return self.log_box.appendPlainText(
                "Start voltage must be smaller than stop voltage."
            )

        self.save_button.setEnabled(False)

        self.log_box.appendPlainText(
            f"Scanning with parameters: ({start}, {stop}, {stepsize}, {repeats})"
        )
        device = DiodeExperiment(port)

        u_avg, u_err, I_avg, I_err = device.scan(
            start=start,
            stop=stop,
            stepsize=stepsize,
            repeats=repeats,
        )        
        u_avg, u_err = np.array(u_avg), np.array(u_err)
        I_avg, I_err = np.array(I_avg), np.array(I_err)

        self.save_rows = list(zip(u_avg, u_err, I_avg, I_err))
        
        self.graph.clear()
        self.graph.plot(u_avg, I_avg, pen=None, symbol="o", symbolSize=5)

        error_bars = pg.ErrorBarItem(
            x=u_avg, y=I_avg, width=2 * u_err, height=2 * I_err, beam=0.01
        )

        self.graph.addItem(error_bars)

        self.save_button.setEnabled(True)
        self.log_box.appendPlainText("Scan completed!")

    @Slot()
    def save_data(self) -> None:
        """Save the measurement results to a CSV file.
        
        Gives default filename, appends .csv suffix if not added to filename"""

        folder, n = Path(__file__).resolve().parents[2] / "data-files", 1
        folder.mkdir(parents=True, exist_ok=True)

        while (folder / f"data-{n}.csv").exists():
            n += 1

        filename, _ = QtWidgets.QFileDialog.getSaveFileName(
            self, "Save measurement", str(folder / f"data-{n}.csv"), "CSV files (*.csv)"
        )

        if not filename:
            return self.log_box.appendPlainText("Save cancelled.")

        if not filename.lower().endswith(".csv"):
            filename += ".csv"

        with open(filename, "w", newline="") as datafile:
            writer = csv.writer(datafile)
            writer.writerow(["u_avg (V)", "u_err (V)", "I_avg (mA)", "I_err (mA)"])
            writer.writerows(self.save_rows)

            self.log_box.appendPlainText(f"Measurement saved to {filename}")


def main() -> None:
    """Run the graphical user interface for the diode experiment."""

    app = QtWidgets.QApplication(sys.argv)
    ui = UserInterface()
    ui.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
