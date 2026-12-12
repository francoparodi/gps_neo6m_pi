# GPS NEO-6M Pi

[![CI](https://github.com/francoparodi/gps_neo6m_pi/actions/workflows/ci.yml/badge.svg)](https://github.com/francoparodi/gps_neo6m_pi/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Read position fixes from a u-blox **NEO-6M** GPS module connected to the UART
of a [Raspberry Pi](https://www.raspberrypi.com/), as a small Python library
and a command line tool.

![Demo](docs/gps_neo6m_pi_demo.gif)

```console
$ gps-neo6m
12:35:19 lat=48.117300 lon=11.516667 alt=545.4M sats=8 quality=1
$ gps-neo6m --json
{"timestamp": "12:35:19+00:00", "latitude": 48.1173, "longitude": 11.516667, "altitude": 545.4, ...}
```

## How it works

The module streams [NMEA 0183](https://en.wikipedia.org/wiki/NMEA_0183)
sentences at 9600 baud. The **GGA** sentence carries time, position, fix
quality, number of satellites and altitude; every other sentence is ignored.

- **`gps_neo6m/reader.py`**
  - `parse_fix(line)` validates the checksum and returns a `Fix` (signed
    decimal degrees; south and west are negative) or `None`.
  - `GpsReader` keeps the serial port open and yields fixes. It depends only on
    an object with a `readline()` method, so tests feed it recorded sentences
    instead of a real port.
- **`gps_neo6m/cli.py`** – the `gps-neo6m` command.

Using it as a library:

```python
from gps_neo6m import GpsReader

for fix in GpsReader.open("/dev/serial0").fixes():
    if fix.has_position:
        print(fix.latitude, fix.longitude)
```

## Hardware

| NEO-6M | Raspberry Pi                              |
| ------ | ----------------------------------------- |
| VCC    | 5 V (pin 2)                               |
| GND    | GND (pin 6)                               |
| TX     | RXD – GPIO 15 (pin 10)                    |
| RX     | TXD – GPIO 14 (pin 8), optional           |

![Wiring diagram](docs/gps_neo6m_pi_schema.png)

The Fritzing source is in [`docs/gps_neo6m.fz`](docs/gps_neo6m.fz).

## Raspberry Pi setup

1. Enable the UART and disable the serial console:

   ```sh
   sudo raspi-config
   # Interface Options → Serial Port
   #   "login shell over serial?"  → No
   #   "serial port hardware enabled?" → Yes
   ```

2. On models with Bluetooth (Pi 3 and later), give the GPS the full PL011 UART
   by adding to `/boot/firmware/config.txt` (`/boot/config.txt` on older
   releases):

   ```ini
   enable_uart=1
   dtoverlay=disable-bt
   ```

3. Reboot. Once the module's LED starts blinking (it has a fix), check the raw
   stream:

   ```sh
   cat /dev/serial0
   ```

`/dev/serial0` always points to the UART on the GPIO header, whatever the
model, so it is the default port.

## Installation

Requires Python 3.10 or later.

```sh
git clone https://github.com/francoparodi/gps_neo6m_pi.git
cd gps_neo6m_pi
python3 -m venv .venv
source .venv/bin/activate
pip install .
gps-neo6m --help
```

Your user must belong to the `dialout` group to open the serial port.

## Development

```sh
pip install -e ".[dev]"
pre-commit install
pytest --cov
```

## License

Released under the [MIT License](LICENSE).
