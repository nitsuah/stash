"""pytest coverage for make_icons.py using isolated vault fixtures."""
import importlib.util
import os
import struct

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "make_icons",
    os.path.join(HERE, "..", "projects", "MM", "chrome-a11y-extension", "make_icons.py"),
)
atm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(atm)


@pytest.mark.parametrize("size", [16, 48, 128])
def test_png_header_bytes(size):
    png_bytes = atm.png(size)
    assert png_bytes.startswith(b'\x89PNG\r\n\x1a\n')


def test_png_ihdr_size_16():
    png_bytes = atm.png(16)
    # IHDR chunk: signature(8) + length(4) + type(4) = 16 bytes before IHDR data
    # IHDR data: width(4) + height(4) + ...
    width, height = struct.unpack(">II", png_bytes[16:24])
    assert width == 16
    assert height == 16
    assert png_bytes[12:16] == b'IHDR'


def test_png_ihdr_size_48():
    png_bytes = atm.png(48)
    width, height = struct.unpack(">II", png_bytes[16:24])
    assert width == 48
    assert height == 48
    assert png_bytes[12:16] == b'IHDR'


def test_png_ihdr_size_128():
    png_bytes = atm.png(128)
    width, height = struct.unpack(">II", png_bytes[16:24])
    assert width == 128
    assert height == 128
    assert png_bytes[12:16] == b'IHDR'


@pytest.mark.parametrize("size", [16, 48, 128])
def test_png_first_8_bytes(size):
    png_bytes = atm.png(size)
    assert png_bytes[0:8] == b'\x89PNG\r\n\x1a\n'


def test_png_size_1():
    png_bytes = atm.png(1)
    width, height = struct.unpack(">II", png_bytes[16:24])
    assert width == 1
    assert height == 1


def test_main_with_mocked_file_writing(tmp_path, monkeypatch):
    from pathlib import Path

    # Mock Path.write_bytes to capture calls
    captured_calls = []

    def mock_write_bytes(self, data):
        captured_calls.append((str(self), data))

    monkeypatch.setattr(Path, "write_bytes", mock_write_bytes)

    # Change directory to tmp_path
    monkeypatch.chdir(tmp_path)

    # Call main function
    atm.main()

    # Verify three write calls for different sizes
    assert len(captured_calls) == 3
    filenames = [os.path.basename(f[0]) for f in captured_calls]
    assert "icon16.png" in filenames
    assert "icon48.png" in filenames
    assert "icon128.png" in filenames
