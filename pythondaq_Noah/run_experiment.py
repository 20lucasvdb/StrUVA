## NOAH ZEEMAN - 15494365 - Universiteit van Amsterdam
## NSP2 - ECPC - Pythonprojecten met uv "Pythondaq: veni vidi vici"
## 13 Nov '26 / 03 Dec. '26 (latest change)

"""Run the LED experiment and display the measurement results.

Uses DiodeExperiment to measure LED voltage and current, saves
the results to a CSV file, and plots the current-voltage characteristic
with error bars.
"""

from pythondaq.diode_experiment import DiodeExperiment, list_resources
import csv
from pathlib import Path

# choose the backend for matplotlib depending on the system
import matplotlib

matplotlib.use("WebAgg")
# matplotlib.use("MacOSX")

# don't hash this line
import matplotlib.pyplot as plt

# set webserver for rendering
# plt.rcParams["webagg.address"] = "0.0.0.0"
# plt.rcParams["webagg.port"] = 8988
# plt.rcParams["webagg.open_in_browser"] = False

def main() -> None:
    """Run an LED voltage scan with default values and get the measurement results."""
    
    run("ASRL/dev/ttyACM0::INSTR", 0.0, 3.3, 0.1, 10)

def run(port: str, start: float, stop: float, stepsize: float, repeats: int) -> None:
    """Run an LED voltage scan and process the measurement results.

    Connects to the Arduino, performs repeated measurements, saves
    the results to a CSV file - without overriding previous measurements-,
    and plots the LED current-voltage with error bars.

    Args:
        port: VISA-port of the Arduino device to connect to.
        start: Starting output voltage in volts.
        stop: Stopping output voltage in volts.
        repeats: Number of repeated measurements.
        stepsize: Size of the voltage steps in volts.
    """

    print(list_resources())

    device = DiodeExperiment(port)
    u_avg, u_err, I_avg, I_err = device.scan(
        start=start,
        stop=stop,
        stepsize=stepsize,
        repeats=repeats,
    )   

    rows = [*zip(u_avg, u_err, I_avg, I_err)]

    print("Voltage (V)          Current (mA)")
    for voltage, voltage_err, current, current_err in rows:
        print(f"{voltage:.4f} ± {voltage_err:.4f}     {current:.4f} ± {current_err:.4f}")

    folder = Path(__file__).resolve().parents[2] / "data-files"
    folder.mkdir(parents=True, exist_ok=True)

    n = 1
    while (folder / f"data-{n}.csv").exists():
        n += 1
    filename = folder / f"data-{n}.csv"

    with filename.open("w", newline="") as datafile:
        writer = csv.writer(datafile)
        writer.writerow(["u_avg (V)", "u_err (V)", "I_avg (mA)", "I_err (mA)"])
        writer.writerows(rows)

    plt.errorbar(
        u_avg,
        I_avg,
        xerr=u_err,
        yerr=I_err,
        fmt=".",
        capsize=2,
    )

    plt.xlabel("LED voltage (V)")
    plt.ylabel("LED stroomsterkte (mA)")
    plt.title("I tegen U uitgezet")

    plt.grid()
    plt.show()


if __name__ == "__main__": 
    main()
