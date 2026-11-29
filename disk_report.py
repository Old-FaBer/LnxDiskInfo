"""Display model for smartctl JSON reports."""

SMART_ERRORS = 0b00111000
SMART_HISTORY = 0b11000000


def disk_name(report):
    return (
        report.get("model_name")
        or report.get("scsi_model_name")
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
    if passed is True and not status & 0b111:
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


def transfer_size(report, nvme, key, nvme_key):
    value = report.get(key, {}).get("bytes")
    if value is None and nvme_key in nvme:
        value = nvme[nvme_key] * 512_000
    return byte_size(value)


def summary(report):
    nvme = report.get("nvme_smart_health_information_log", {})
    return [
        ("Temperatura", units(report.get("temperature", {}).get("current", nvme.get("temperature")), " °C")),
        ("Ore di accensione", units(report.get("power_on_time", {}).get("hours", nvme.get("power_on_hours")), " h")),
        ("Capacità", byte_size(report.get("user_capacity", {}).get("bytes"))),
        ("Usura NVMe", units(nvme.get("percentage_used"), "%")),
        ("Dati letti", transfer_size(report, nvme, "host_reads", "data_units_read")),
        ("Dati scritti", transfer_size(report, nvme, "host_writes", "data_units_written")),
    ]


def details(report):
    for label, value in (
        ("Modello", disk_name(report)),
        ("Dispositivo", report.get("path")),
        ("Protocollo", report.get("device", {}).get("protocol")),
        ("Tipo smartctl", report.get("device_type")),
        ("Firmware", report.get("firmware_version") or report.get("revision")),
        ("Numero di serie", report.get("serial_number")),
    ):
        if value is not None:
            yield label, str(value)

    if "power_cycle_count" in report:
        yield "Cicli di accensione", units(report["power_cycle_count"])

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
