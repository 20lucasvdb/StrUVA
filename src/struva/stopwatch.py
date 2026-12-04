import sys
from PySide6 import QtWidgets
from PySide6.QtWidgets import QLabel
from time import monotonic


class Stopwatch(QtWidgets.QMainWindow):
    def __init__(self):

        # initialise the parent class 
        super().__init__()

        # initialize the setWidget
        self.setWidget()
        return

    # sets up the stopwatch widget
    def setWidget(self):
        self.time_label = QLabel("00:00:00.000")
        return