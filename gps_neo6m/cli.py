"""Command line interface: print fixes as they arrive."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from collections.abc import Sequence

from gps_neo6m.reader import DEFAULT_BAUDRATE, DEFAULT_PORT, Fix, GpsReader


def format_fix(fix: Fix) -> str:
    """Human-readable, single-line representation of a fix (times are UTC)."""
    when = fix.timestamp.strftime("%H:%M:%S") if fix.timestamp else "--:--:--"
    if not fix.has_position:
        return f"{when} waiting for fix ({fix.satellites} satellites in view)"
    altitude = f"{fix.altitude}{fix.altitude_units}" if fix.altitude is not None else "n/a"
    return (
        f"{when} lat={fix.latitude:.6f} lon={fix.longitude:.6f} "
        f"alt={altitude} sats={fix.satellites} quality={fix.quality}"
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--port", default=DEFAULT_PORT, help=f"serial port (default: {DEFAULT_PORT})"
    )
    parser.add_argument(
        "--baudrate", type=int, default=DEFAULT_BAUDRATE, help="baud rate (default: %(default)s)"
    )
    parser.add_argument("--json", action="store_true", help="print one JSON object per fix")
    parser.add_argument("-v", "--verbose", action="store_true", help="log discarded sentences")
    return parser


def main(argv: Sequence[str] | None = None, reader: GpsReader | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.WARNING)

    try:
        reader = reader or GpsReader.open(args.port, args.baudrate)
    except OSError as error:
        print(f"Cannot open {args.port}: {error}", file=sys.stderr)
        return 1

    try:
        for fix in reader.fixes():
            print(json.dumps(fix.to_dict()) if args.json else format_fix(fix), flush=True)
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
