# LnxDiskInfo

LnxDiskInfo is a Linux desktop app for checking the health and temperature of hard drives and SSDs. See the status of every drive in the sidebar, then select one to inspect its capacity, firmware, power-on hours, wear and transfer counters. For ATA drives, the **SMART Attributes** tab shows the values, thresholds and raw readings reported by the drive.

LnxDiskInfo is free software under the [MIT license](LICENSE).

![Drive health and SMART attributes in demo mode](docs/smart-dashboard.png)

## Analog dashboard

[Preview Noce](docs/Noce.png) · [Preview Hi-Fi](docs/Hi-Fi.png) · [Preview Avio](docs/smart-dashboard.png)

Use **Skin** in the title bar to switch between **Noce** (walnut and brass), **Avio** (blue and mint) and **Hi-Fi** (brushed metal). Your choice is saved in `$XDG_CONFIG_HOME/lnxdiskinfo/skin` or `~/.config/lnxdiskinfo/skin`. Demo mode leaves this preference untouched.

The first dial follows the selected drive's SMART temperature. Green indicates a passed SMART check, amber indicates recorded errors, red indicates a warning and grey indicates standby or unavailable data. The other three gauges sample the whole system about once per second, independently of SMART authorization.

- CPU shows aggregate busy time between samples from `/proc/stat`, excluding idle and I/O wait.
- RAM shows the fraction of total memory in use based on `MemAvailable` in `/proc/meminfo`. The dial highlights 60–80% in yellow and 80–100% in red as visual guides.
- The fan dial shows the highest readable RPM. Hover over the panel for individual readings. A dash means no valid reading is available. Zero means the sensor reported zero. The app reads Linux hwmon fan inputs and never changes fan speeds.

## Install

Download the appropriate package from [GitHub Releases](https://github.com/Old-FaBer/LnxDiskInfo/releases). Open a terminal in the folder containing the downloaded file, or replace `./filename` with its full path. The examples below use version 0.1.6.

| Distribution | Package | Installation test |
| --- | --- | --- |
| Fedora 45 Workstation or KDE | RPM | Tested on Fedora 45 |
| Debian 13 | DEB | Tested |
| Ubuntu 24.04 LTS | DEB | Tested |
| Linux Mint 22.x | DEB | Based on Ubuntu 24.04. Mint itself has not been tested. |

### Fedora 45

```bash
sudo dnf install ./lnxdiskinfo-0.1.6-2.fc45.noarch.rpm
```

The downloadable RPM targets Fedora 45. On another Fedora release, you can [build an RPM from source](#build-the-packages).

### Debian, Ubuntu and Linux Mint

```bash
sudo apt install ./lnxdiskinfo_0.1.6-2_all.deb
```

APT installs the required dependencies from your distribution's repositories. To update, download the newer package and run the same command with the new filename.

### Arch Linux, Manjaro and openSUSE

Native packages for these distributions are not currently available. You can [preview the interface from source](#preview-the-interface-from-source) with Python 3, PyGObject, Pycairo, the GI Cairo bindings and GTK 4.10 or later. Reading physical drives requires the system helper and Polkit action installed by the RPM or DEB.

## First run

1. Open **LnxDiskInfo** from your application menu.
2. Approve the Polkit prompt at startup. The read-only helper scans immediately and waits 10 seconds between scans until the window closes. If you cancel, choose **Riprova** to try again.
3. Select a drive. For ATA drives, open **SMART Attributes** (**Attributi SMART**) to see individual attributes and thresholds.

Drive access is read-only. The app skips SMART checks when a drive reports that it is in standby. USB enclosures and adapters vary in which SMART data they pass through. A dash marks an unavailable reading. The bottom of the sidebar shows when the drives were last read.

Run `lnxdiskinfo --demo` to explore the interface with sample data. The **Dati dimostrativi** banner identifies demo mode.

### Temperature history

Open **Temperature** to plot readings over 24 hours, 7, 30 or 90 days. About once a minute, the app records one valid temperature per identified drive. Long charts retain the minimum and maximum of each group of readings. Hover over a point for the time and temperature. Standby drives and drives without a serial number are skipped. Demo mode uses simulated data and never writes to the history.

The local SQLite database lives in `$XDG_DATA_HOME/lnxdiskinfo/temperatures.sqlite3` (normally `~/.local/share/lnxdiskinfo/temperatures.sqlite3`). It stores a hash of the model and serial number, the time and the temperature. Each successful scan removes samples older than 90 days.

### File menu

| Command | Shortcut | Result |
| --- | --- | --- |
| Salva testo… | Ctrl+S | A UTF-8 text report for all drives from the last scan |
| Salva immagine… | Ctrl+Shift+S | A PNG of the current application window, including the visible tab |
| Esporta… | Ctrl+E | A Markdown report for the selected drive |
| Esci | Ctrl+Q | Close the application window |

### Export a SMART report

Select a drive, then choose **File → Export…** (**File → Esporta…**) or press **Ctrl+E**. Choose where to save the Markdown (`.md`) file. It contains a readable summary and the full data from the selected drive's last scan, including available SMART attributes, error logs and the drive serial number. The export uses the data already displayed by the app. For a drive in standby, it includes the data available from that scan.

### Uninstall

On Fedora, run `sudo dnf remove lnxdiskinfo`. On Debian, Ubuntu or Linux Mint, run `sudo apt remove lnxdiskinfo`.

## Build from source

```bash
git clone https://github.com/Old-FaBer/LnxDiskInfo.git
cd LnxDiskInfo
```

### Preview the interface from source

Install Python 3, PyGObject, Pycairo, the GI Cairo bindings and GTK 4.10 or later with your distribution's package manager, then run:

```bash
/usr/bin/python3 ./lnxdiskinfo --demo
```

### Build the packages

On Fedora, run these commands from a clean Git checkout. The archive directory and filename must match the version in `lnxdiskinfo.spec`.

```bash
sudo dnf install rpm-build desktop-file-utils
mkdir -p build/SOURCES
git archive --format=tar.gz --prefix=lnxdiskinfo-0.1.6/ \
  --output=build/SOURCES/lnxdiskinfo-0.1.6.tar.gz HEAD
rpmbuild --define "_topdir $PWD/build" -ba lnxdiskinfo.spec
```

The RPM is written to `build/RPMS/`.

On Debian or Ubuntu, run:

```bash
./packaging/build-deb build
```

The DEB is written to `build/`. The script uses `dpkg-deb` and runs without administrator privileges.

## Credits and acknowledgments

LnxDiskInfo was conceived and is maintained by [Old-FaBer (Fabio)](https://github.com/Old-FaBer), with development assistance from OpenAI Codex.

Thanks to **Noriyuki Miyazaki (hiyohiyo)** and the **CrystalDiskInfo contributors**. Their app inspired the idea of seeing drive health, temperature and SMART attributes at a glance. LnxDiskInfo implements that idea independently in Python and GTK. Its Linux code, interface and assets were created for this project. [CrystalDiskInfo source](https://github.com/hiyohiyo/CrystalDiskInfo)

Thanks also to the maintainers and contributors of these projects:

- **smartmontools** supplies `smartctl`, which reads the drives and returns the SMART data that LnxDiskInfo displays. [smartmontools](https://www.smartmontools.org/)
- **GTK 4 and PyGObject** provide the desktop interface and Python bindings. The app also uses GDK, GLib, GIO, GObject, GObject Introspection and Pango. [GTK](https://www.gtk.org/) · [PyGObject](https://pygobject.gnome.org/)
- **Cairo and Pycairo** draw the gauges and panel finishes. [Cairo](https://www.cairographics.org/) · [Pycairo](https://pycairo.readthedocs.io/)
- **Polkit** supplies `pkexec`, which requests administrator authorization for the read-only helper. [Polkit](https://github.com/polkit-org/polkit)
- **Python** supplies the language and standard library. [Python](https://www.python.org/)

The RPM and DEB use these components through system packages. In the app, **Info** opens the project and dependency credits.

## Report a problem

Open a [GitHub issue](https://github.com/Old-FaBer/LnxDiskInfo/issues) with your distribution, LnxDiskInfo version, drive model and connection type. If you attach a screenshot, hide the drive serial number.
