"""Controller: serial transport only; no physics or GUI code."""
import serial
from serial.tools import list_ports


class ArduinoSerialDevice:
    def __init__(self, port):
        self.device = serial.Serial(port, 115200, timeout=0, write_timeout=1)
        self.buffer = bytearray()
        self.serial_number = next((p.serial_number for p in list_ports.comports()
                                   if p.device == port and p.serial_number), 'unknown')

    @staticmethod
    def list_resources():
        """List USB serial devices, not Bluetooth or simulated devices."""
        return [p.device for p in list_ports.comports()
                if p.vid is not None or p.device.startswith('/dev/ttyACM')]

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
