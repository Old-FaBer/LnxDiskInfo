"""Store temperature samples locally, indexed by a stable drive identifier."""

from contextlib import closing
import hashlib
from pathlib import Path
import sqlite3

from disk_report import temperature_celsius

RETENTION = 90 * 86400


def drive_key(report):
    serial = str(report.get("serial_number") or "").strip()
    if not serial or serial.lower() in {"unknown", "none", "n/a"} or not serial.strip("0"):
        return None
    model = report.get("model_name") or report.get("product") or ""
    return hashlib.sha256(f"{model}\0{serial}".encode()).hexdigest()


def record_scan(directory, disks, timestamp):
    samples = {}
    for disk in disks:
        key = drive_key(disk)
        reading = temperature_celsius(disk)
        if key and reading is not None and disk.get("smartctl", {}).get("exit_status") != 3:
            samples[key] = reading

    folder = Path(directory) / "lnxdiskinfo"
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    with closing(sqlite3.connect(folder / "temperatures.sqlite3", timeout=1)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS temperatures (
            drive TEXT NOT NULL, stamp INTEGER NOT NULL, celsius INTEGER NOT NULL,
            PRIMARY KEY (drive, stamp)
        )""")
        db.execute("DELETE FROM temperatures WHERE stamp < ?", (timestamp - RETENTION,))
        db.executemany(
            "INSERT OR REPLACE INTO temperatures VALUES (?, ?, ?)",
            [(key, timestamp, value) for key, value in samples.items()],
        )
        return {
            key: db.execute(
                "SELECT stamp, celsius FROM temperatures WHERE drive = ? ORDER BY stamp", (key,)
            ).fetchall()
            for key in {drive_key(disk) for disk in disks} if key
        }
