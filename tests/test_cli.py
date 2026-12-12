import json

from gps_neo6m.cli import format_fix, main
from gps_neo6m.reader import GpsReader, parse_fix
from tests.test_reader import GGA_FIX, GGA_NO_FIX, FakeSerial


def _reader(*sentences):
    return GpsReader(FakeSerial([s.encode() + b"\r\n" for s in sentences]))


def test_text_output(capsys):
    assert main([], reader=_reader(GGA_FIX, GGA_NO_FIX)) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "12:35:19 lat=48.117300 lon=11.516667 alt=545.4M sats=8 quality=1"
    assert lines[1] == "00:00:12 waiting for fix (3 satellites in view)"


def test_json_output(capsys):
    main(["--json"], reader=_reader(GGA_FIX))
    data = json.loads(capsys.readouterr().out)
    assert data["latitude"] == 48.1173


def test_format_fix_without_altitude():
    fix = parse_fix(GGA_FIX)
    fix = type(fix)(**{**fix.__dict__, "altitude": None})
    assert "alt=n/a" in format_fix(fix)


def test_unavailable_port_returns_error(capsys):
    assert main(["--port", "/dev/does-not-exist"]) == 1
    assert "Cannot open /dev/does-not-exist" in capsys.readouterr().err
