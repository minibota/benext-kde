# BeNext Pulse

Pulse lives on the desktop and in the [bottom panel](PANELS.md). The compact view shows CPU and RAM use. An amber **!** appears when any monitored volume has less than 10% free. Hover to see the volume with the lowest free percentage. Click or press Space or Enter to open the full view over other windows.

## Reading the meters

| Metric | What it shows |
| --- | --- |
| CPU | Overall utilization, peak current CPU temperature and up to 24 bars. On larger machines each bar averages a group of logical CPUs. |
| RAM | Used and total physical memory in binary units such as GiB. |
| Disk space | Available, used and total space per volume in decimal units such as GB. Scroll to see additional volumes. |
| Disk read and write | Combined storage throughput in bytes per second. |
| Download and upload | Aggregate network traffic reported by KSystemStats in bytes per second. |

Line charts show up to 60 seconds of readings in memory. CPU and RAM use a 0–100% scale. Each transfer chart scales to its own peak. Missing readings leave gaps. An unavailable value appears as **N/A**. The disk list skips volumes without valid capacity and free space measurements.

- Select **Top CPU** to replace the CPU bars with up to three busy processes. A process using a full logical CPU shows 100% and a multithreaded process can exceed 100%. Select it again to return to the bars and stop collecting process names.
- Select **Monitor ↗** to open Plasma System Monitor through KDE's registered application shortcut. This requires Plasma System Monitor and the global shortcut service.
- To move or resize the desktop view, enter Plasma's **Edit Mode**.

## Requirements

Run `python3 BeNext.pyz` to install or update, then sign out and back in. Pulse uses Kirigami, Plasma's workspace D-Bus module, the KSysGuard sensors QML module and KSystemStats. **Top CPU** also needs the KSysGuard process QML module. On Debian 13, install `qml6-module-org-kde-ksysguard`, `ksystemstats` and `plasma-systemmonitor`. See the [installation guide](INSTALL.md) for other dependencies.

## Tests

With Qt 6's `qmltestrunner` on your path, run the following from the repository root.

```sh
sh tests/pulse/run.sh
sh tests/pulse/run.sh --sensors
```

The first command tests history, readings and Light and Dark rendering with sample data. The second also loads the sensor and process modules and accepts a session without live readings. To verify integration, open **Monitor ↗**, compare the readings and check that connecting and safely unmounting a removable drive updates the volume list.
