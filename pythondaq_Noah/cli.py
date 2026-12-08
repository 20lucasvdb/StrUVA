## NOAH ZEEMAN - 15494365 - Universiteit van Amsterdam
## NSP2 - ECPC - Command-line interface "Pythondaq: veni vidi vici"
## 23 Nov '26 / 03 Dec. '26 (latest change)

"""A model viewer for the command-line interface of the PythonDAQ application.
Provides methods for listing available devices, connecting to a device,
and performing diode experiments.
"""

## had problems with "WebAgg" backend on my home MacMini, so choose which one to use depending on the system.
import matplotlib

# matplotlib.use("MacOSX")
matplotlib.use("WebAgg")


import click
from pythondaq.diode_experiment import DiodeExperiment, list_resources
import csv
from pathlib import Path
import matplotlib.pyplot as plt


## hash this when not using the WebAgg backend.
# plt.rcParams["webagg.address"] = "0.0.0.0"
# plt.rcParams["webagg.port"] = 8988
# plt.rcParams["webagg.open_in_browser"] = Fals


@click.group()
def cmd_group():
    """Command-line interface for the PythonDAQ application."""
    
    pass


@cmd_group.command()
def list():
    """List available devices."""
    
    return print(list_resources())


@cmd_group.command()
@click.argument("port", type=str, help="VISA-port of the Arduino device to connect to.")
def info(port):
    """Get the identifaction string of the connected Arduino.

    Args:
        port: VISA-port of the specified Arduino.
    """
    
    return print(DiodeExperiment(port).device.get_identification())


@cmd_group.command()
@click.option(
    "-r",
    "--range",
    type=(
        click.FloatRange(0.0, 3.3),
        click.FloatRange(0.0, 3.3),
        click.IntRange(min=1),
    ),
    default=(0.0, 3.3, 1),
    show_default=True,
    help="Scan LED with specified voltage range and repeat measurements. (minimum: 0 V, maximum: 3.3 V)",
)
@click.option(
    "-o",
    "--output",
    type=str | None,
    default=None,
    help="Output the measurement results to a specified CSV file in the data-files directory. If not specified, the results will only be printed to the console.",
)
@click.option(
    "-s",
    "--stepsize",
    type=click.FloatRange(min=0.0, min_open=True),
    default=0.01,
    show_default=True,
    help="Step size (in Volt) for scanning the LED voltage range.",
)
@click.option(
    "-g/-ng",
    "--graph/--no-graph",
    default=False,
    show_default=True,
    help="Plot the measurement results in a graph.",
)
@click.argument("port", type=str, help="VISA-port of the Arduino device to connect to.")
def scan(range:tuple[float, float, int], output:str, stepsize:float, graph:bool, port:str) -> None:
    """Set parameters to perform scan
    
    Args:
        range (tuple([float, float, int]): Scan LED with specified voltage range (start - stop) and repeat measurements. (minimum: 0 V, maximum: 3.3 V)
        output (str): Output the measurement results to a specified CSV file in the data-files directory.
        stepsize (float): Step size (in Volt) for scanning the LED voltage range.
        graph (bool): Plot the measurement results in a graph.
        port (str): VISA-port of the specified Arduino.
    """
    if range[0] < 0 or range[0] > 3.3 or range[1] < 0 or range[1] > 3.3:
        return print("Voltage range must be between 0 and 3.3 V.")

    if range[0] >= range[1]:
        return print("Start voltage must be smaller than stop voltage.")
    
    device = DiodeExperiment(port)
    u_avg, u_err, I_avg, I_err = device.scan(
        start=range[0],
        stop=range[1],
        stepsize=stepsize,
        repeats=range[2]
    )

    rows = [*zip(u_avg, u_err, I_avg, I_err)]
    
    print("Voltage (V)          Current (mA)")
    for voltage, voltage_err, current, current_err in rows:
        print(f"{voltage:.4f} ± {voltage_err:.4f}     {current:.4f} ± {current_err:.4f}")

    if output is not None:
        folder = Path(__file__).resolve().parents[2] / "data-files"
        filename = folder / output
        if filename.suffix.lower() != ".csv":
            filename = filename.with_suffix(".csv")

        filename.parent.mkdir(parents=True, exist_ok=True)
        with filename.open("w", newline="") as datafile:
            writer = csv.writer(datafile)
            writer.writerow(["u_avg (V)", "u_err (V)", "I_avg (mA)", "I_err (mA)"])
            writer.writerows(rows)

        print(f"Measurement saved to {filename}")

    if graph:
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
    cmd_group()
