"""Display model for smartctl JSON reports."""

from html import escape
import json

SMART_ERRORS = 0b00111000
SMART_HISTORY = 0b11000000


def disk_name(report):
    return (
        report.get("model_name")
        or report.get("scsi_model_name")
        or report.get("sysfs", {}).get("model")
        or report.get("product")
        or report["path"]
    )


def health(report):
    smartctl = report.get("smartctl", {})
    status = smartctl.get("exit_status", 0)
    nvme = report.get("nvme_smart_health_information_log", {})
    passed = report.get("smart_status", {}).get("passed")
    if status == 3:
        return "In standby", ""
    if passed is False or nvme.get("critical_warning") or status & SMART_ERRORS:
        return "Attenzione", "warning"
    if passed is True and status & SMART_HISTORY:
        return "Errori registrati", "warning"
    if passed is True and not status & 0b11:
        return "SMART superato", "success"
    return "SMART non disponibile", ""


def units(value, suffix=""):
    if value is None:
        return "—"
    return f"{value:,}".replace(",", ".") + suffix


def byte_size(value):
    if value is None:
        return "—"
    for unit in ("B", "kB", "MB", "GB", "TB", "PB", "EB", "ZB"):
        if value < 1000:
            return f"{value:.0f} B" if unit == "B" else f"{value:.1f} {unit}".replace(".", ",")
        value /= 1000
    return f"{value:.1f} YB".replace(".", ",")


def ata_statistic(report, name):
    for page in report.get("ata_device_statistics", {}).get("pages", []):
        for entry in page.get("table", []):
            flags = entry.get("flags", {})
            if entry.get("name") == name and flags.get("valid"):
                return entry.get("value")
    return None


def temperature_celsius(report):
    nvme = report.get("nvme_smart_health_information_log", {})
    sct = report.get("ata_sct_status", {})
    for reading in (
        report.get("temperature", {}).get("current"),
        nvme.get("temperature"),
        sct.get("temperature", {}).get("current"),
        ata_statistic(report, "Current Temperature"),
    ):
        if isinstance(reading, int) and -40 <= reading <= 125:
            # With the fallback SCSI report, smartctl can report a placeholder zero.
            if reading == 0 and report.get("smart_status", {}).get("passed") is None and not nvme:
                continue
            return reading
    for attr in report.get("ata_smart_attributes", {}).get("table", []):
        if attr.get("name") in {"Temperature_Celsius", "Airflow_Temperature_Cel"}:
            parts = attr.get("raw", {}).get("string", "").split()
            if parts and parts[0].lstrip("-").isdigit():
                reading = int(parts[0])
                if -40 <= reading <= 125:
                    return reading
    return None


def temperature(report):
    return units(temperature_celsius(report), " °C")


def transfer_size(report, nvme, operation, nvme_key):
    counter = report.get(f"host_{operation}", {})
    value = counter.get("bytes")
    if value is None and "units" in counter and "bytes_per_unit" in counter:
        value = counter["units"] * counter["bytes_per_unit"]
    if value is None and nvme_key in nvme:
        value = nvme[nvme_key] * 512_000
    if value is None:
        stat = "Logical Sectors Written" if operation == "writes" else "Logical Sectors Read"
        sectors = ata_statistic(report, stat)
        sector_size = report.get("logical_block_size")
        if sectors is not None and sector_size:
            value = sectors * sector_size
    return byte_size(value)


def summary(report):
    nvme = report.get("nvme_smart_health_information_log", {})
    used = nvme.get("percentage_used")
    if used is None:
        used = ata_statistic(report, "Percentage Used Endurance Indicator")
    return [
        ("Ore di accensione", units(report.get("power_on_time", {}).get("hours", nvme.get("power_on_hours")), " h")),
        ("Cicli di accensione", units(report.get("power_cycle_count", nvme.get("power_cycles")))),
        ("Capacità", byte_size(report.get("user_capacity", {}).get("bytes"))),
        ("Usura stimata", units(used, "%")),
        ("Dati letti", transfer_size(report, nvme, "reads", "data_units_read")),
        ("Dati scritti", transfer_size(report, nvme, "writes", "data_units_written")),
    ]


def details(report):
    sata = report.get("sata_version", {}).get("string")
    speed = report.get("interface_speed", {})
    speed_text = " / ".join(speed[key]["string"] for key in ("current", "max") if speed.get(key, {}).get("string"))
    rotation = report.get("rotation_rate")
    for label, value in (
        ("Dispositivo", report.get("path")),
        ("Protocollo", report.get("device", {}).get("protocol")),
        ("Tipo smartctl", report.get("device_type")),
        ("Firmware", report.get("firmware_version") or report.get("revision") or report.get("sysfs", {}).get("firmware")),
        ("Famiglia", report.get("model_family")),
        ("Interfaccia", sata),
        ("Velocità attuale / massima", speed_text or None),
        ("Standard ATA", report.get("ata_version", {}).get("string")),
        ("Rotazione", "SSD" if rotation == 0 else units(rotation, " rpm") if rotation is not None else None),
        ("Formato", report.get("form_factor", {}).get("name")),
        ("Numero di serie", report.get("serial_number")),
    ):
        if value is not None:
            yield label, str(value)

    nvme = report.get("nvme_smart_health_information_log", {})
    for key, label in (
        ("available_spare", "Riserva disponibile"),
        ("available_spare_threshold", "Soglia della riserva"),
        ("media_errors", "Errori di integrità"),
        ("num_err_log_entries", "Voci nel registro errori"),
        ("unsafe_shutdowns", "Spegnimenti imprevisti"),
        ("critical_warning", "Avvisi critici NVMe"),
    ):
        if key in nvme:
            yield label, units(nvme[key], "%" if key.startswith("available_spare") else "")

    if "probe_error" in report:
        yield "Diagnostica", report["probe_error"]
    for message in report.get("smartctl", {}).get("messages", []):
        if message.get("string"):
            yield "smartctl", message["string"]


def attributes(report):
    for attr in report.get("ata_smart_attributes", {}).get("table", []):
        yield (
            str(attr["id"]), attr["name"].replace("_", " "),
            str(attr.get("value", "—")), str(attr.get("worst", "—")),
            str(attr.get("thresh", "—")), str(attr.get("raw", {}).get("string", "—")),
        )


def markdown_value(value):
    text = escape(str(value), quote=False)
    for character in ("\\", "|", "`", "*", "_", "[", "]"):
        text = text.replace(character, "\\" + character)
    return text.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "<br>")


def markdown_table(headers, rows):
    yield "| " + " | ".join(map(markdown_value, headers)) + " |"
    yield "| " + " | ".join("---" for _ in headers) + " |"
    for row in rows:
        yield "| " + " | ".join(map(markdown_value, row)) + " |"


def render_markdown(report, scanned_at, *, demo=False):
    lines = ["# Rapporto SMART", "", f"**Disco:** {markdown_value(disk_name(report))}"]
    lines.extend((f"**Lettura:** {markdown_value(scanned_at)}", ""))
    if demo:
        lines.extend(("> **Dati dimostrativi**", ""))
    lines.extend(("## Panoramica", ""))
    metrics = [("Dispositivo", report["path"]), ("Stato SMART", health(report)[0]), ("Temperatura", temperature(report))]
    lines.extend(markdown_table(("Voce", "Valore"), [*metrics, *summary(report)]))

    fields = list(details(report))
    if fields:
        lines.extend(("", "## Dettagli del disco", ""))
        lines.extend(markdown_table(("Voce", "Valore"), fields))

    rows = list(attributes(report))
    if rows:
        lines.extend(("", "## Attributi SMART ATA", ""))
        lines.extend(markdown_table(("ID", "Attributo", "Valore", "Peggiore", "Soglia", "Grezzo"), rows))

    lines.extend((
        "", "## Dati completi della lettura", "", "```json",
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True),
        "```", "",
    ))
    return "\n".join(lines)


DEMO_DISKS = [
    {
        "path": "/dev/nvme0n1", "device_type": "nvme", "device": {"protocol": "NVMe"},
        "model_name": "SSD NVMe dimostrativo", "firmware_version": "1.0",
        "user_capacity": {"bytes": 1_000_000_000_000}, "smart_status": {"passed": True},
        "nvme_smart_health_information_log": {
            "temperature": 34, "power_on_hours": 1512, "percentage_used": 4,
            "data_units_read": 11_200_000, "data_units_written": 5_370_000,
            "available_spare": 100, "media_errors": 0,
        },
    },
    {
        "path": "/dev/sda", "device_type": "sat", "device": {"protocol": "ATA"},
        "model_name": "HDD SATA dimostrativo", "user_capacity": {"bytes": 2_000_000_000_000},
        "temperature": {"current": 30}, "power_on_time": {"hours": 9782},
        "smart_status": {"passed": False}, "smartctl": {"exit_status": 8},
        "ata_smart_attributes": {"table": [
            {"id": 5, "name": "Reallocated_Sector_Ct", "value": 100, "worst": 100,
             "thresh": 10, "raw": {"string": "8"}},
            {"id": 197, "name": "Current_Pending_Sector", "value": 100, "worst": 100,
             "thresh": 0, "raw": {"string": "16"}},
        ]},
    },
]


def render_text(disks, scanned_at, *, demo=False):
    lines = ["LnxDiskInfo", f"Lettura: {scanned_at}"]
    if demo:
        lines.append("DATI DIMOSTRATIVI")
    for number, disk in enumerate(disks, 1):
        lines.extend(("", "=" * 72, f"{number}. {disk_name(disk)}  ({disk['path']})", "=" * 72))
        lines.append(f"Stato SMART: {health(disk)[0]}")
        lines.append(f"Temperatura: {temperature(disk)}")
        for heading, value in [*summary(disk), *details(disk)]:
            if value != "—":
                lines.append(f"{heading}: {value}")
        rows = list(attributes(disk))
        if rows:
            lines.extend(("", "Attributi SMART ATA"))
            headings = ("ID", "Attributo", "Valore", "Peggiore", "Soglia", "Grezzo")
            widths = [max(len(value) for value in column) for column in zip(headings, *rows)]
            for row in [headings, *rows]:
                lines.append("  ".join(value.ljust(width) for value, width in zip(row, widths)).rstrip())
        lines.extend(("", "Dati completi della lettura", json.dumps(disk, ensure_ascii=False, indent=2)))
    return "\n".join(lines) + "\n"
