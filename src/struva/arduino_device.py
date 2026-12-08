### StrUvA, a Strava alternative
### part of the ECPC assignment "eindfeest"
### Lucas van den Born & Noah Zeeman - Universiteit van Amsterdam

"""Controller: serial transport only; no physics or GUI code."""
import serial
import pyvisa
from serial.tools import list_ports

# Requests port information
def list_resources():
        """Requests port information
        """
        rm = pyvisa.ResourceManager("@py")
        ports = rm.list_resources()
        return ports

class ArduinoSerialDevice:
    def __init__(self, port):
        self.port = port
        rm = pyvisa.ResourceManager("@py")
        self.device = rm.open_resource(
            self.port,
            read_termination="\r\n",
            write_termination="\n"
        )

    def command(self, value):
        self.device.write((value + '\n').encode('ascii'))

    def get_identification(self):
        self.command('*IDN?')

    def start(self, interval=20):
        self.device.reset_input_buffer()
        self.buffer.clear()

        self.command(f"INTERVAL {interval}")
        self.command("START")

    def stop(self):
        self.command('STOP')

    def read(self):
        """Read available complete lines without blocking; retain partial lines."""
        self.buffer.extend(self.device.read_all())
        lines = []
        while b'\n' in self.buffer:
            line, _, self.buffer = self.buffer.partition(b'\n')
            lines.append(line.decode('ascii', errors='replace').strip())
        return lines

    def close(self):
        self.device.close()
