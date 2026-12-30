# BeNext Pulse

Pulse shows CPU load, memory use and free disk space at the right end of the [top panel](PANELS.md). Click the widget or focus it and press Space or Enter to open the detail view. Colors follow the Plasma theme.

## Reading the meters

| Metric | What it shows |
| --- | --- |
| CPU | Overall utilization and up to eight bars in the panel or 24 in the detail view. On machines with more logical CPUs, each bar averages a group. |
| Temperature | The highest current CPU temperature reported by the system, when available. |
| Memory | Used physical memory in binary units such as GiB. The detail view also shows total capacity. |
| Disk space | Available space on the volume with the **lowest percentage free**. A yellow warning appears below 10% free. |
| Read and write | Combined storage throughput in decimal bytes per second. |

Open Pulse to compare used, free and total capacity across volumes. Disk capacities use decimal units such as GB and TB. Scroll the list to see more than two volumes. A larger drive can have more gigabytes left but a lower percentage free, so it can still take priority on the panel.

## Requirements

Install the [panel layout](PANELS.md#install) or add **BeNext Pulse** in Plasma's **Add Widgets** menu after installing the theme. The widget needs Plasma 6, Kirigami, the `org.kde.ksysguard.sensors` QML module and the local `ksystemstats` service. On Debian 13 the sensor packages are `qml6-module-org-kde-ksysguard` and `ksystemstats`. See the [Fedora package list](INSTALL.md#fedora-kde) for Fedora KDE.

Pulse subscribes to KDE sensors, keeps readings in memory and refreshes the list when drives appear or disappear. An unavailable reading appears as `N/A`. Pulse omits volumes with missing or invalid space measurements. KSystemStats may supply a label or identifier without a mount point, so Pulse does not guess which volume contains the OS or whether the drive is an SSD.

## Tests

With Qt 6's `qmltestrunner` on your path, run the following from the repository root.

```sh
sh tests/pulse/run.sh
sh tests/pulse/run.sh --sensors
```

The first command renders Light and Dark offscreen with sample CPU, memory and disk data. The second also loads the installed sensor module and accepts a session with no readings. To check live values, compare Pulse with Plasma System Monitor, then connect and safely unmount a removable drive.
