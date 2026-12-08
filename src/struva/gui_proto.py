"""View: PySide6 + pyqtgraph, same layout pattern as PythonDAQ."""
import sys
import time
from pathlib import Path
import numpy as np
from PySide6 import QtWidgets, QtCore
import pyqtgraph as pg
from struva.arduino_device_proto import ArduinoSerialDevice
from struva.model_proto import PositionExperiment


class UserInterface(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('StrUvA - Position tracking')
        self.resize(1280, 400)
        self.device = None
        self.data = PositionExperiment()
        self.measuring = False
        self.identified = False
        self.last_rx = 0.0
        self.last_id = 0.0
        self.draw_count = 0

        widget = QtWidgets.QWidget()
        self.setCentralWidget(widget)
        layout = QtWidgets.QHBoxLayout(widget)
        self.curves = []
        self.axes = [(0, 1, 'x', 'y'), (2, 1, 'z', 'y'), (0, 2, 'x', 'z')]
        for _, _, x, y in self.axes:
            graph = pg.PlotWidget(title=f'{x.upper()}{y.upper()} plane')
            graph.setLabel('bottom', x, units='m')
            graph.setLabel('left', y, units='m')
            graph.setAspectLocked(True)
            graph.showGrid(x=True, y=True, alpha=0.25)
            graph.plot([0], [0], pen=None, symbol='o', symbolBrush='g')
            self.curves.append(graph.plot([0], [0], pen=pg.mkPen('c', width=2)))
            layout.addWidget(graph, 1)

        controls = QtWidgets.QVBoxLayout()
        layout.addLayout(controls)
        controls.addWidget(QtWidgets.QLabel('Select Arduino'))
        self.arduino = QtWidgets.QComboBox()
        controls.addWidget(self.arduino)
        self.refresh_button = QtWidgets.QPushButton('Refresh ports')
        controls.addWidget(self.refresh_button)
        self.id_string = QtWidgets.QLabel('ID: -')
        self.id_string.setWordWrap(True)
        controls.addWidget(self.id_string)
        self.clock = QtWidgets.QLabel('00:00.0')
        self.clock.setStyleSheet('font-size: 26px')
        controls.addWidget(self.clock)
        controls.addWidget(QtWidgets.QLabel("Measurement interval"))

        self.interval = QtWidgets.QSpinBox()
        self.interval.setRange(10, 100)
        self.interval.setValue(20)
        self.interval.setSingleStep(10)
        self.interval.setSuffix(" ms")

        controls.addWidget(self.interval)
        self.start_button = QtWidgets.QPushButton('Start measurement')
        self.stop_button = QtWidgets.QPushButton('Stop measurement')
        self.save_button = QtWidgets.QPushButton('Save CSV')
        for button in (self.start_button, self.stop_button, self.save_button):
            controls.addWidget(button)
        self.status = QtWidgets.QLabel('Select Arduino')
        self.status.setWordWrap(True)
        self.status.setMaximumWidth(220)
        controls.addWidget(self.status)
        controls.addStretch()
        self.refresh_button.clicked.connect(self.refresh)
        self.arduino.currentIndexChanged.connect(self.select_arduino)
        self.start_button.clicked.connect(self.start)
        self.stop_button.clicked.connect(lambda: self.stop())
        self.save_button.clicked.connect(self.save)
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.poll)
        self.timer.start(20)
        self.refresh()

    def buttons(self):
        self.interval.setEnabled(not self.measuring)
        self.start_button.setEnabled(self.identified and not self.measuring)
        self.stop_button.setEnabled(self.measuring)
        self.save_button.setEnabled(not self.measuring and bool(self.data.rows))
        self.arduino.setEnabled(not self.measuring)
        self.refresh_button.setEnabled(not self.measuring)

    def refresh(self):
        self.arduino.clear()
        self.arduino.addItem('Select Arduino', None)
        for port in ArduinoSerialDevice.list_resources():
            self.arduino.addItem(port, port)
        self.buttons()

    def select_arduino(self, index):
        if self.device:
            self.device.close()
        self.device = None
        self.identified = False
        self.id_string.setText('ID: -')
        port = self.arduino.currentData()
        if port:
            try:
                self.device = ArduinoSerialDevice(port)
                self.last_id = 0.0
                self.status.setText('Waiting for firmware ID...')
            except Exception as error:
                self.status.setText(str(error))
        else:
            self.status.setText('Select Arduino')
        self.buttons()

    def start(self):
        if not self.identified:
            self.status.setText('selecteer arduino')
            return
        self.data.reset()
        self.clock.setText('00:00.0')
        self.draw()
        try:
            self.device.start(self.interval.value())
        except Exception as error:
            self.status.setText(str(error))
            return
        self.measuring = True
        self.last_rx = time.monotonic()
        self.status.setText('Calibration: hold Arduino still for 2 seconds')
        self.buttons()

    def stop(self, message='Measurement stopped'):
        if self.measuring:
            try:
                self.device.stop()
            except Exception as error:
                message += f' ({error})'
        self.measuring = False
        self.status.setText(message)
        self.draw()
        self.buttons()

    def poll(self):
        if self.device is None:
            return
        try:
            now = time.monotonic()
            if not self.identified and now-self.last_id > 1:
                self.device.get_identification()
                self.last_id = now
            for line in self.device.read():
                if line.startswith('ID,'):
                    self.identified = True
                    self.id_string.setText('ID: ' + line[3:] + '\nUSB serial: ' + self.device.serial_number)
                    if not self.measuring:
                        self.status.setText('Ready')
                    self.buttons()
                elif self.measuring and line.startswith('ERR,'):
                    self.stop(line)
                    break
                elif self.measuring and line and not line.startswith('OK,'):
                    self.data.update(line)
                    self.last_rx = now
                    if self.data.ready:
                        self.status.setText('Measuring')
            if self.measuring:
                if now-self.last_rx > 2:
                    self.stop('No IMU data received; check firmware/USB')
                else:
                    self.draw_count += 1
                    if self.draw_count % 25 == 0:
                        self.draw()
        except Exception as error:
            self.stop(str(error))
            # Calibration/timing errors leave a usable connection; serial errors do not.
            if not isinstance(error, ValueError):
                self.device.close()
                self.device = None
                self.identified = False
                self.buttons()

    def draw(self):
        position = np.asarray(self.data.positions)
        for curve, (i, j, _, _) in zip(self.curves, self.axes):
            curve.setData(position[:, i], position[:, j])
        minutes, seconds = divmod(self.data.time, 60)
        self.clock.setText(f'{int(minutes):02d}:{seconds:04.1f}')

    def save(self):
        folder = Path(__file__).resolve().parents[2] / 'datafiles'
        folder.mkdir(exist_ok=True)
        filename, _ = QtWidgets.QFileDialog.getSaveFileName(
            self, 'Save measurement', str(folder/'measurement.csv'), 'CSV (*.csv)')
        if filename:
            if not filename.lower().endswith('.csv'):
                filename += '.csv'
            try:
                self.data.save(filename)
                self.status.setText('Saved: ' + Path(filename).name)
            except Exception as error:
                self.status.setText(str(error))

    def closeEvent(self, event):
        self.timer.stop()
        self.stop()
        if self.device:
            self.device.close()
        super().closeEvent(event)


def main():
    app = QtWidgets.QApplication(sys.argv)
    window = UserInterface()
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
