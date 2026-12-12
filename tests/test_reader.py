import pytest

from gps_neo6m.reader import Fix, GpsReader, parse_fix

# Reference sentences; checksums are valid.
GGA_FIX = "$GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,*47"
GGA_NO_FIX = "$GPGGA,000012,,,,,0,03,,,M,,M,,*66"
GNGGA_SOUTH_WEST = "$GNGGA,092750.000,5321.6802,S,00630.3372,W,1,8,1.03,61.7,M,55.2,M,,*75"
RMC = "$GPRMC,123519,A,4807.038,N,01131.000,E,022.4,084.4,230394,003.1,W*6A"


def test_parse_gga():
    fix = parse_fix(GGA_FIX)
    assert fix is not None
    assert fix.timestamp.isoformat() == "12:35:19+00:00"
    assert fix.latitude == pytest.approx(48.1173)
    assert fix.longitude == pytest.approx(11.516667)
    assert fix.altitude == pytest.approx(545.4)
    assert fix.altitude_units == "M"
    assert fix.satellites == 8
    assert fix.quality == 1
    assert fix.has_position


def test_southern_and_western_coordinates_are_negative():
    fix = parse_fix(GNGGA_SOUTH_WEST)
    assert fix.latitude < 0
    assert fix.longitude < 0


def test_no_fix_yet():
    fix = parse_fix(GGA_NO_FIX)
    assert fix is not None
    assert not fix.has_position
    assert fix.satellites == 3


@pytest.mark.parametrize(
    "line",
    [
        RMC,  # not a GGA sentence
        "",
        "garbage",
        GGA_FIX[:-2] + "00",  # wrong checksum
    ],
)
def test_other_lines_are_ignored(line):
    assert parse_fix(line) is None


def test_to_dict_is_json_friendly():
    data = parse_fix(GGA_FIX).to_dict()
    assert data["timestamp"] == "12:35:19+00:00"
    assert data["satellites"] == 8


class FakeSerial:
    """Return the given lines, then ``None`` to signal the end of the stream."""

    def __init__(self, lines):
        self._lines = iter(lines)

    def readline(self):
        return next(self._lines, None)


def test_reader_yields_only_fixes_and_skips_timeouts():
    source = FakeSerial(
        [
            b"",  # read timeout
            RMC.encode() + b"\r\n",
            GGA_FIX.encode() + b"\r\n",
            b"\xff\xfe noise\r\n",
            GGA_NO_FIX.encode() + b"\r\n",
        ]
    )
    fixes = list(GpsReader(source).fixes())
    assert [fix.quality for fix in fixes] == [1, 0]
    assert all(isinstance(fix, Fix) for fix in fixes)
