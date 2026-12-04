import sys
from PySide6 import QtWidgets
from PySide6.QtCore import Slot
from PySide6.QtWidgets import QWidget, QVBoxLayout
import csv
from pathlib import Path
from textwrap import wrap
import numpy as np
import pyqtgraph as pg
from pyvisa.errors import VisaIOError


class UserInterface(QtWidgets.QMainWindow):
    """VIEW: Can be used as an interface to handle experiments"""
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
        # within the databox: on the left is the variablebox, where certain variables can be selected and modified. On the right is the plotbox, where the plot is displayed
        # add horizontal layout to vertical layout
        databox = QtWidgets.QHBoxLayout()
        self.vbox.addLayout(databox)

        # add variablebox to the databox
        variablebox = QtWidgets.QVBoxLayout()
        databox.addLayout(variablebox)

        # add variables to the variablebox and give them conditions
        # amount of repetitions:
        self.reps_button     = QtWidgets.QSpinBox()
        self.reps_button.setMinimum(2)
        reps_label      = QtWidgets.QLabel("Repetitions:")
        variablebox.addWidget(reps_label)
        variablebox.addWidget(self.reps_button)
        self.reps_button.setValue(3)

        # minimal voltage value:
        self.min_button = QtWidgets.QDoubleSpinBox()
        self.min_button.setMaximum(3.30)
        min_label       = QtWidgets.QLabel("Minimal voltage value:")
        variablebox.addWidget(min_label)
        variablebox.addWidget(self.min_button)
        self.min_button.setSingleStep(0.10)
        self.min_button.setValue(0.00)

        # maximal voltage value:
        self.max_button = QtWidgets.QDoubleSpinBox()
        self.max_button.setMaximum(3.30)
        max_label       = QtWidgets.QLabel("Maximal voltage value:")
        variablebox.addWidget(max_label)
        variablebox.addWidget(self.max_button)
        self.max_button.setSingleStep(0.10)
        self.max_button.setValue(3.30)

        # save as csv:
        csv_button        = QtWidgets.QPushButton("Save as csv")
        variablebox.addWidget(csv_button)

        # list resources:
        list_button     = QtWidgets.QPushButton("List")
        variablebox.addWidget(list_button)

        # push all buttons up
        variablebox.addStretch()

        # add plotbox to the databox
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.getPlotItem()
        databox.addWidget(self.plot_widget)

        # create horizontal layout
        # add horizontal layout to vertical layout
        hbox = QtWidgets.QHBoxLayout()
        self.vbox.addLayout(hbox)

        # create widgets
        # add widgets to horizontal layout
        self.port_combobox = QtWidgets.QComboBox()
        self.port_combobox.setPlaceholderText("Choose port")
        hbox.addWidget(self.port_combobox)
        scan_button = QtWidgets.QPushButton("Scan")
        hbox.addWidget(scan_button)
        info_button = QtWidgets.QPushButton("Info")
        hbox.addWidget(info_button)

        # automatically look for ports
        self.add_resources()

        # initialize the information box
        self.infolist = None

        # slots and signals
        info_button.clicked.connect(self.add_info)
        list_button.clicked.connect(self.add_resources)
        scan_button.clicked.connect(self.scan)
        csv_button.clicked.connect(self.save_csv)
        return

# # calls the resources and adds them to the port_combobox
#     @Slot()
#     def add_resources(self):
#         """Requests resources from the model and adds them to the port widget
#         """
#         self.port_combobox.clear()
#         resources = list_resources()
#         for i in resources:
#             self.port_combobox.addItem(i)

# chooses the port from the QComboBox and may return an error message if no port has been chosen
    @Slot()
    def add_info(self):
        """Requests port identification and adds it to the information bar
        """
        self.set_info_list("Identification in progress...")
        port = str(self.port_combobox.currentText())
        if port == "":
            self.set_info_list("Please select a port before requesting port identification")
        else:
            self.get_identification(port)

# adds text to the information bar, and adds the information bar if it's not there already
    @Slot()
    def set_info_list(self, text):
        """Puts any text into the information bar

        Args:
            text: The text that is added to the information bar
        """
        if self.infolist is None:
            self.infolist = QtWidgets.QLineEdit(text)
            self.vbox.addWidget(self.infolist)
            self.infolist.setReadOnly(True)
        else:
            self.infolist.clear()
            self.infolist.setText(text)

# # requests port identification and adds it to the information bar
#     def get_identification(self, port):
#         """Requests port identification and adds it to the information bar

#         Args:
#             port: The port that is used to communicate with the controller
#         """
#             # catch errors
#         try:
#             # start the experiment
#             device = DiodeExperiment(port)

#         except (VisaIOError, ValueError):
#             self.set_info_list("Please select a valid port before requesting port identification")
#             return
        
#         information = str(device.get_identification())
#         self.set_info_list(information)
#         return


# requests the variables and starts the experiment
    @Slot()
    def scan(self):
        """Requests the variables and starts the experiment
        """
        self.plot_widget.clear()
        port = str(self.port_combobox.currentText())
        reps = int(self.reps_button.text())
        start_voltage = float(self.min_button.text())
        end_voltage = float(self.max_button.text())

        if start_voltage >= end_voltage:
            self.set_info_list("Please set your initial voltage lower than your final voltage")
            return

        self.args_experiment(port, reps, start_voltage, end_voltage)
        return

# performs the experiment after having scanned
    def args_experiment(self, port, reps, start_voltage, end_voltage):
        """Performs the experiment after having scanned and adds the data to a plot

        Args:
            port: The port that is used to communicate with the controller
            reps: The amount of repetitions 
            start_voltage = the voltage value to start the experiment with
            end_voltage = the voltage value to end the experiment with
        """

        # constants
        start_bitvalue = int(start_voltage * 1023/3.3)
        end_bitvalue = int(end_voltage * 1023/3.3)

        # stepsize in bits
        stepsize = 1

        # # run the experiment, but first catch any errors
        # try:
        #     Experiment = DiodeExperiment(port)

        # except (VisaIOError, ValueError):
        #     self.set_info_list("Please select a valid port before scanning")
        #     return

        # perform the scan by calling the model
        # self.bitlist, self.AVG_volt, self.ERR_volt, self.AVG_I, self.ERR_I = Experiment.scan(reps, start_bitvalue, end_bitvalue, stepsize)

        # design the plot
        self.plot_widget.plot(self.AVG_volt, 
                            self.AVG_I, 
                            symbol="o", 
                            symbolSize=5, 
                            pen=None)
        error_bars = pg.ErrorBarItem(x=self.AVG_volt, 
                                    y=self.AVG_I, 
                                    width=2 * self.ERR_volt, 
                                    height=2 * self.ERR_I)

        # add the data to a plot
        self.plot_widget.addItem(error_bars)

    def save_csv(self):
        """Saves the CSV file if there is data in the plot
        """
        if self.plot_widget.getPlotItem().dataItems:

            # Get the filename selected by the user
            csv_file, _ = QtWidgets.QFileDialog.getSaveFileName(filter="CSV files (*.csv)")

            # write the csv
            with open(csv_file, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f, delimiter=";")
                writer.writerow(["Raw Value", "Average voltage", "Error voltage", "Average current", "Error current"])
                writer.writerows(zip(self.bitlist, self.AVG_volt, self.ERR_volt, self.AVG_I, self.ERR_I))
            return
        else:
            self.set_info_list("Please save as csv after having completed a scan")


def main():
    app = QtWidgets.QApplication(sys.argv)
    ui = UserInterface()
    ui.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()