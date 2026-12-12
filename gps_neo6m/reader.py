"""NMEA parsing and serial reading.

The NEO-6M streams NMEA 0183 sentences at 9600 baud. Position fixes are taken
from the GGA sentence ("Global Positioning System Fix Data"), which carries
time, coordinates, fix quality, number of satellites and altitude.
"""

from __future__ import annotations

import logging
from collections.abc import Iterator
from dataclasses import asdict, dataclass
from datetime import time
from typing import Protocol

import pynmea2

logger = logging.getLogger(__name__)

DEFAULT_PORT = "/dev/serial0"
DEFAULT_BAUDRATE = 9600


@dataclass(frozen=True)
class Fix:
    """A single position fix.

    Coordinates are signed decimal degrees (south and west are negative).
    """

    timestamp: time | None
    latitude: float
    longitude: float
    altitude: float | None
    altitude_units: str
    satellites: int
    quality: int

    @property
    def has_position(self) -> bool:
        """``False`` when the receiver has not acquired a fix yet (quality 0)."""
        return self.quality > 0

    def to_dict(self) -> dict:
        data = asdict(self)
        data["timestamp"] = self.timestamp.isoformat() if self.timestamp else None
        return data


def parse_fix(sentence: str) -> Fix | None:
    """Parse one NMEA line; return a :class:`Fix` for GGA sentences, ``None`` otherwise.

    Sentences from any talker are accepted (``$GPGGA`` from GPS-only receivers,
    ``$GNGGA`` from multi-constellation ones). Malformed lines and lines with a
    wrong checksum are ignored.
    """
    sentence = sentence.strip()
    if not sentence.startswith("$") or sentence[3:6] != "GGA":
        return None
    try:
        message = pynmea2.parse(sentence, check=True)
    except pynmea2.ParseError as error:
        logger.debug("Discarding malformed sentence %r: %s", sentence, error)
        return None

    return Fix(
        timestamp=message.timestamp,
        latitude=message.latitude,
        longitude=message.longitude,
        altitude=message.altitude,
        altitude_units=message.altitude_units or "",
        satellites=int(message.num_sats or 0),
        quality=int(message.gps_qual or 0),
    )


class LineSource(Protocol):
    """Anything with a ``readline`` returning bytes, such as ``serial.Serial``."""

    def readline(self) -> bytes: ...


class GpsReader:
    """Yield fixes from a line source.

    The serial port is opened once and kept open; re-opening it for every line
    would drop data and reset the receive buffer.
    """

    def __init__(self, source: LineSource) -> None:
        self._source = source

    @classmethod
    def open(cls, port: str = DEFAULT_PORT, baudrate: int = DEFAULT_BAUDRATE) -> GpsReader:
        """Open ``port`` with pyserial and return a reader bound to it."""
        import serial  # imported lazily so parsing can be used without pyserial

        return cls(serial.Serial(port, baudrate=baudrate, timeout=1))

    def fixes(self) -> Iterator[Fix]:
        """Yield a :class:`Fix` for every GGA sentence; stop when the source is exhausted."""
        while True:
            raw = self._source.readline()
            if raw is None:
                return
            if not raw:
                # Read timeout: no data yet, keep waiting.
                continue
            fix = parse_fix(raw.decode("ascii", errors="replace"))
            if fix is not None:
                yield fix
