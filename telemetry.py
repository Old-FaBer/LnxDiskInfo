"""Read Linux system counters with the desktop user's permissions."""
from pathlib import Path


def read_text(path):
    try:
        return path.read_text(errors="replace").strip()
    except OSError:
        return ""


def cpu_sample(proc):
    # guest and guest_nice are already included in user and nice.
    fields = read_text(proc / "stat").split("\n", 1)[0].split()
    if len(fields) < 5 or fields[0] != "cpu":
        return None
    try:
        counters = list(map(int, fields[1:9]))
    except ValueError:
        return None
    return sum(counters), sum(counters[3:5])


def utilization(previous, current):
    if previous and current:
        elapsed = current[0] - previous[0]
        idle = current[1] - previous[1]
        if elapsed > 0 and 0 <= idle <= elapsed:
            return round(100 * (elapsed - idle) / elapsed)
    return None


def memory(proc):
    values = {}
    for line in read_text(proc / "meminfo").splitlines():
        fields = line.split()
        if len(fields) >= 2 and fields[1].isdigit():
            values[fields[0]] = int(fields[1])
    total = values.get("MemTotal:", 0)
    available = values.get("MemAvailable:", -1)
    if total > 0 and 0 <= available <= total:
        return round(100 * (total - available) / total)
    return None


def fans(hwmon):
    readings = []
    for path in sorted(hwmon.glob("hwmon*/fan[0-9]*_input")):
        rpm = read_text(path)
        key = path.name.removesuffix("_input")
        if not rpm.isdecimal() or read_text(path.parent / (key + "_fault")) == "1":
            continue
        chip = read_text(path.parent / "name") or path.parent.name
        name = read_text(path.parent / (key + "_label")) or key
        readings.append((f"{chip} · {name}", int(rpm)))
    return readings


class SystemMonitor:
    def __init__(self):
        self.previous = None

    def sample(self):
        proc = Path("/proc")
        cpu = cpu_sample(proc)
        result = utilization(self.previous, cpu), memory(proc), fans(Path("/sys/class/hwmon"))
        self.previous = cpu
        return result
