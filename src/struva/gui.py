import sys
from PySide6 import QtWidgets
from PySide6.QtCore import Slot, QTimer
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from pathlib import Path
from textwrap import wrap
import numpy as np
import pyqtgraph as pg
from pyvisa.errors import VisaIOError
from struva.run_struva import Struva, list_resources
import struva.stopwatch as Stopwatch
import time


class UserInterface(QtWidgets.QMainWindow):
    """VIEW: Can be used as an interface to handle the StrUvA application"""
    def __init__(self):
        """Initializes the graphical user interface
        """

        # initialise the parent class 
        super().__init__()

        # create central widget
        # set central widget
        central_widget = QtWidgets.QWidget()
        self.setCentralWidget(central_widget)

        # create vertical layout
        # set layout of central widget as vertical layout
        self.vbox = QtWidgets.QVBoxLayout()
        central_widget.setLayout(self.vbox)

        # create databox
        # within the databox: on the left is the gyrobox, where the gyroscope is displayed. On the right is the variablebox, where certain variables can be selected and modified. 
        databox = QtWidgets.QHBoxLayout()
        self.vbox.addLayout(databox)


        # TEMPORARY PLOTBOX TO REPLACE THE GYROBOX
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.getPlotItem()
        databox.addWidget(self.plot_widget)

        # ADD THE GYRO WIDGET HERE


        # add variablebox to the databox
        variablebox = QtWidgets.QVBoxLayout()
        databox.addLayout(variablebox)

        # add variables to the variablebox and give them conditions
        # arduino name and refresh button:
        refresh_button = QtWidgets.QPushButton("Refresh ports")
        variablebox.addWidget(refresh_button)

        # port select:
        self.port_combobox = QtWidgets.QComboBox()
        self.port_combobox.setPlaceholderText("Choose port")
        variablebox.addWidget(self.port_combobox)

        # push all buttons up
        variablebox.addStretch()


        # create horizontal layout
        # add horizontal layout to vertical layout
        hbox = QtWidgets.QHBoxLayout()
        self.vbox.addLayout(hbox)

        # create widgets
        # add widgets to horizontal layout
        record_button = QtWidgets.QPushButton("Record")
        hbox.addWidget(record_button)
        pause_button = QtWidgets.QPushButton("Pause")
        hbox.addWidget(pause_button)
        save_button = QtWidgets.QPushButton("Save")
        hbox.addWidget(save_button)


        # create horizontal layout
        # add horizontal layout to vertical layout
        # Here, the last widget is displayed: the stopwatch
        timebox = QtWidgets.QHBoxLayout()
        self.vbox.addLayout(timebox)

        # stopwatch in timebox
        self.stopwatch = QtWidgets.QLabel("0")
        timebox.addWidget(self.stopwatch)

        # automatically look for ports
        self.add_resources()

        # initialize the information box
        self.infolist = None

        # slots and signals
        refresh_button.clicked.connect(self.add_resources)
        record_button.clicked.connect(self.record)
        return

# calls the resources and adds them to the port_combobox
    @Slot()
    def add_resources(self):
        """Requests resources from the model and adds them to the port widget
        """
        self.port_combobox.clear()
        resources = list_resources()
        for i in resources:
            self.port_combobox.addItem(i)

    def record(self):
        t_start = time.monotonic()
        time.sleep(1.6)
        t_end = time.monotonic()
        dt = t_end - t_start
        self.stopwatch = QtWidgets.QLabel(f"time past: {dt}")
        return

def main():
    app = QtWidgets.QApplication(sys.argv)
    ui = UserInterface()
    ui.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()