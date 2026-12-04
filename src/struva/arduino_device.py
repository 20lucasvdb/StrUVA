# Auteur: Lucas van den Born
# UvA studentnummer: 15713784

# CONTROLLER

import pyvisa

# Requests port information
def list_resources():
        """Requests port information
        """
        rm = pyvisa.ResourceManager("@py")
        ports = rm.list_resources()
        return ports

class ArduinoVISADevice:
    """Controls the Arduino device
    """

    # Initialises the device with the corresponding port
    def __init__(self, port):
        """Initialises the device with the corresponding port

        Args:
            port = The port that is used to communicate with the controller
        """
        self.port = port
        rm = pyvisa.ResourceManager("@py")
        device = rm.open_resource(
            self.port,
            read_termination="\r\n",
            write_termination="\n"
        )

        # identification
        identification = device.query("*IDN?")
        self.identification = identification
        self.device = device

        # constants
        self.bit_to_volt = float(3.3/1023)
        self.volt_to_bit = float(1023/3.3)

    # Identifies the Arduino
    def get_identification(self):
        """Identifies the Arduino

        Returns:
            self.identification = the Arduino's identification
        """
        return self.identification

# STRUVA PROJECT CODE:

# function for requesting location
    def gyroscope(self):
        """Requests the
        """
        axis1 = self.device.query(f"yo can i have the axis1 coordinate pls")
        axis2 = self.device.query(f"yo can i have the axis2 coordinate pls")
        axis3 = self.device.query(f"yo can i have the axis3 coordinate pls")
        return axis1, axis2, axis3











# ALL OF THE CODE ON THE BOTTOM IS NOT APPLICABLE WITHIN OUR STRUVA PROJECT

    # Sends a voltage value to the Arduino to channel 0, in discrete bits from 0 to 1023
    def set_output_value(self, bitvalue):
        """Sends a voltage value to the Arduino to channel 0, in discrete bits from 0 to 1023

        Args:
            bitvalue = the sent bitvalue from 0 to 1023
        """
        self.device.query(f"OUT:CH0 {bitvalue}")

    # Sends a voltage value to channel 0, in voltage from 0 to 3.3 volt
    def set_output_voltage(self, voltage):
        """Sends a voltage value to channel 0, in voltage from 0 to 3.3 volt

        Args:
            voltage = the sent voltage, from 0 to 3.3 volt
        """

        # voltage is a value in volt, which will be translated to a discrete value from 0 to 1023
        bitvalue = int(voltage * 1023/3.3)
        self.device.query(f"OUT:CH0 {bitvalue}")

    # Requests the bitvalue of a chosen channel
    def get_input_value(self, channel):
        """Requests the bitvalue of a chosen channel

        Args:
            channel = the channel from which the bitvalue is requested

        Returns:
            bitvalue_channel = the voltage in bitvalue that is read off of the channel
        """
        bitvalue_channel = float(self.device.query(f"MEAS:CH{channel}?"))
        return bitvalue_channel

    # Requests the voltage of a chosen channel
    def get_input_voltage(self, channel):
        """Requests the voltage of a chosen channel

        Args:
            channel = the channel from which the bitvalue is requested

        Returns:
            voltage_channel = the voltage in volt that is read off of the channel
        """
        voltage_channel = float(self.device.query(f"MEAS:CH{channel}?")) * self.bit_to_volt
        return voltage_channel

    # Requests the voltage of output channel 0
    def get_output_voltage(self):
        """Requests the voltage of output channel 0

        Returns:
            voltage_channel0 = the voltage in volt that is read off of channel 0
        """
        voltage_channel0 = float(self.device.query(f"OUT:CH0?")) * self.bit_to_volt
        return voltage_channel0