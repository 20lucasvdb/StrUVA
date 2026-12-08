import sys
from PySide6 import QtWidgets, QtCore
from PySide6.QtCore import Slot
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtGui import QFont
from pathlib import Path
from textwrap import wrap
import numpy as np
import pyqtgraph as pg
from pyvisa.errors import VisaIOError
from struva.run_struva import Struva, list_resources
from struva.stopwatch import Stopwatch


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
        self.record_button = QtWidgets.QPushButton("Record")
        hbox.addWidget(self.record_button)
        self.pause_button = QtWidgets.QPushButton("Pause")
        self.pause_button.setEnabled(False)  # nothing to pause yet
        hbox.addWidget(self.pause_button)
        save_button = QtWidgets.QPushButton("Save")
        hbox.addWidget(save_button)


        # create horizontal layout
        # add horizontal layout to vertical layout
        # Here, the last widget is displayed: the stopwatch
        timebox = QtWidgets.QHBoxLayout()
        self.vbox.addLayout(timebox)

        # stopwatch in timebox
        self.stopwatch = Stopwatch()
        timebox.addWidget(self.stopwatch)

        # keeps track of whether a recording is active (also while paused)
        self.is_recording = False

        # automatically look for ports
        self.add_resources()

        # initialize the information box
        self.infolist = None

        # slots and signals
        refresh_button.clicked.connect(self.add_resources)
        self.record_button.clicked.connect(self.record)
        self.pause_button.clicked.connect(self.pause)

    # calls the resources and adds them to the port_combobox
    @Slot()
    def add_resources(self):
        """Requests resources from the model and adds them to the port widget
        """
        self.port_combobox.clear()
        resources = list_resources()
        for i in resources:
            self.port_combobox.addItem(i)

    # WRITTEN BY CLAUDE
    # starts or resets the recording
    @Slot()
    def record(self):
        """Starts a recording, or resets it if one is active
        """
        if self.is_recording:
            self.stopwatch.reset()
            self.is_recording = False
            self.record_button.setText("Record")
            self.pause_button.setEnabled(False)
        else:
            self.stopwatch.start()
            self.is_recording = True
            self.record_button.setText("Reset")
            self.pause_button.setEnabled(True)
        self.pause_button.setText("Pause")

    # WRITTEN BY CLAUDE
    # pauses or resumes the recording
    @Slot()
    def pause(self):
        """Pauses the recording, or resumes it if it is paused
        """
        if self.stopwatch.is_running():
            self.stopwatch.pause()
            self.pause_button.setText("Play")
        else:
            self.stopwatch.start()
            self.pause_button.setText("Pause")


def main():
    app = QtWidgets.QApplication(sys.argv)
    ui = UserInterface()
    ui.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()