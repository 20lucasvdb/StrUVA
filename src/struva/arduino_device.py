### StrUvA, a Strava alternative
### part of the ECPC assignment "eindfeest"
### Lucas van den Born & Noah Zeeman - Universiteit van Amsterdam
### 04 Dec. '26 / O4 Dec. '26 (latest change)

import serial
import time

device = serial.Serial("/dev/ttyACM0", 9600, timeout=3)

time.sleep(2)

device.write(b"*IDN?\n")

print("Response:", device.readline())

device.close()