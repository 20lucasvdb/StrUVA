### StrUvA, a Strava alternative
### part of the ECPC assignment "eindfeest"
### Lucas van den Born & Noah Zeeman - Universiteit van Amsterdam

# MODEL

import statistics as stats
from textwrap import wrap
from struva.arduino_device import ArduinoSerialDevice, list_resources####
import numpy as np

class Struva:
    """MODEL: Connects to the controller
    """
    # initializes by connecting to the controller and providing constants
    def __init__(self, port):
        """Initializes the experiment by communicating with the controller and making constants

        Args:
            channel = the channel from which to request the voltage
        """
        self.device = ArduinoSerialDevice(port)

        # constants
        self.bits = 1023
        self.R_in_ohm = 220

    def get_identification(self):
        """Requests port identification

        Args:
            port: The port that is used to communicate with the controller

        Returns:
            identification: the controller's identification
        """
        identification = self.device.get_identification()
        return identification













# ALL OF THE CODE ON THE BOTTOM IS NOT APPLICABLE WITHIN OUR STRUVA PROJECT

    # runs the experiment using the given amount of repetitions, initial voltage, final voltage and stepsize
    # def scan(self, reps, start_bitvalue, end_bitvalue, stepsize):
    #     """
    #     Carries out the experiment

    #     Args:
    #         reps = the amount of repetitions per measurement. Increasing the amount of repetitions usually increases accuracy.
    #         start_bitvalue = the bitvalue to start the experiment with
    #         end_bitvalue = the bitvalue to end the experiment with
    #         stepsize = the stepsize with which the experiment is carried out
        
    #     Returns: 
    #         bitlist = a list of values from 0 to 1023, each of which represents a bit
    #         AVG_volt = the voltage of the Arduino's LED, obtained by applying a controlled voltage value on channel 0. This voltage is the average of a repeated number of measurements, a number governed by the argument "reps"
    #         ERR_volt = the margin of error of "AVG_volt"
    #         AVG_I = the current of the Arduino's LED, obtained by applying a controlled voltage value on channel 0. This value is the average of a repeated number of measurements, a number governed by the argument "reps"
    #         ERR_I = the margin of error of "AVG_I"
    #     """
    #     # lists
    #     LED_volt = []
    #     LED_I = []
    #     AVG_volt = []
    #     AVG_I = []
    #     ERR_volt = []
    #     ERR_I = []
    #     bitlist = []

    #     # amount of reps per measurement
    #     for i in range(start_bitvalue, end_bitvalue, stepsize):
            
    #         # put a voltage on the LED
    #         self.device.set_output_value(i)

    #         for rep in range(0, reps):
    #             # LED_volt/I are lists that contain repetitions of the same measurement, for accuracy

    #             # measures raw values of voltages
    #             U1_volt = self.device.get_input_voltage(1)
    #             U2_volt = self.device.get_input_voltage(2)

    #             # voltage on the LED is U1 - U2
    #             LED_volt.append(U1_volt - U2_volt)
    #             # 1000 is the conversion factor from A to mA
    #             LED_I.append(1000 * (U2_volt/self.R_in_ohm))

    #         # pak de metingen van de stap
    #         U_stap = LED_volt[-reps:]
    #         I_stap = LED_I[-reps:]

    #         # mean values
    #         AVG_volt.append(stats.mean(U_stap))
    #         ERR_volt.append(stats.stdev(U_stap) / (reps)**0.5)

    #         # uncertainty values
    #         AVG_I.append(stats.mean(I_stap))
    #         ERR_I.append(stats.stdev(I_stap) / (reps)**0.5)

    #         bitlist.append(i)

    #     # turn the controller off
    #     self.device.set_output_voltage(0)

    #     # make all lists numpy arrays
    #     bitlist     = np.asarray(bitlist)
    #     AVG_volt    = np.asarray(AVG_volt)
    #     ERR_volt    = np.asarray(ERR_volt)
    #     AVG_I       = np.asarray(AVG_I)
    #     ERR_I       = np.asarray(ERR_I)

    #     return bitlist, AVG_volt, ERR_volt, AVG_I, ERR_I