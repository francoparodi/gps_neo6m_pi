"""Read position fixes from a u-blox NEO-6M GPS module over a serial port."""

from gps_neo6m.reader import Fix, GpsReader, parse_fix

__version__ = "1.0.0"

__all__ = ["Fix", "GpsReader", "parse_fix"]
