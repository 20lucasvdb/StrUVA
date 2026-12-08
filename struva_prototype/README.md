# StrUvA — USB prototype

Copy `arduino/firmware/firmware.ino` and the three Python files into your existing repository (make a backup/commit first). Do not replace pyproject.toml or existing __init__.py. This assumes Nano 33 IoT, not Nano 33 BLE. Arduino IDE: SAMD 1.8.12 (already installed), Arduino_LSM6DS3 (latest compatible), select Nano 33 IoT and port, Verify then Upload only with permission to overwrite original firmware. Close Serial Monitor before running Python.

From repository root:

```bash
uv add pyserial numpy PySide6 pyqtgraph
DISPLAY=:2 PYTHONPATH=src uv run python -m struva.gui
```

If display :2 is stale: `tigervncserver -list -cleanstale`, `tigervncserver :2 -geometry 1920x1080 -depth 24`. If needed start noVNC proxy as in existing setup. If PySide6 is already installed in PythonDAQ but unavailable for StrUvA's Python 3.14/ARM64, inspect PythonDAQ's `uv run python --version` and use same Python version (`uv python pin 3.13` only if that is the working version, then `uv sync`).

Select port, wait for ID, Start, keep board motionless until Measuring, then move. Stop and save CSV. A USB cable limits the motion. Timer excludes two-second calibration. Use a fresh measurement after any interruption; no pause. Model performs gyro-only attitude propagation after stationary initialization, gravity subtraction, trapezoidal integrations. No absolute heading, no GPS, no drift correction after calibration. Data gap >0.2 s stops measurement rather than silently integrating. The ID identifies the firmware; the USB serial number is shown separately if available. Raw calibration and measurement samples are saved. The two sensors are read close together, not hardware-synchronized. Test stationary first, then a short known displacement and return-to-origin. Do not expect accurate long-duration tracking.

Protocol: *IDN?, START, STOP, each terminated by newline. Samples are `micros,ax,ay,az,wx,wy,wz` (g, deg/s). Firmware and GUI hardware execution not verified here.
