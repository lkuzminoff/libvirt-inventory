"""Convert trusted virsh dumpxml exports to a CSV inventory."""
import argparse
import csv
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

UNITS = {"b": 1, "bytes": 1, "kib": 1024, "mib": 1024**2,
         "gib": 1024**3, "tib": 1024**4, "kb": 1000, "mb": 1000**2,
         "gb": 1000**3, "tb": 1000**4}


def parse(path):
    domain = ET.parse(path).getroot()
    name = (domain.findtext("name") or "").strip()
    memory = domain.find("memory")
    if domain.tag != "domain" or not name or memory is None:
        raise ValueError("expected a domain with a name and memory")
    unit = memory.get("unit", "KiB").lower()
    if unit not in UNITS:
        raise ValueError(f"unknown unit {unit}")
    size = int(memory.text or "0")
    count = int(domain.findtext("vcpu") or "0")
    if min(size, count) < 1:
        raise ValueError("invalid memory or vCPU count")
    disks = sum(d.get("device", "disk") == "disk"
                for d in domain.findall("devices/disk"))
    return name, count, round(size * UNITS[unit] / 1024**2, 2), disks, len(domain.findall("devices/interface"))


def main(paths):
    rows = []
    for path in paths:
        try:
            rows.append(parse(path))
        except (OSError, ValueError, ET.ParseError) as exc:
            print(f"{path}: {exc}", file=sys.stderr)
            return 2
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["domain", "max_vcpus", "memory_mib", "disks", "interfaces"])
    for name, *values in sorted(rows):
        if name.startswith(("=", "+", "-", "@")):
            name = "'" + name
        writer.writerow([name, *values])
    return 0


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("xml", nargs="+", type=Path)
    sys.exit(main(cli.parse_args().xml))
