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
    # IHDR data: width(4) + height(4) + bit_depth(1) + color_type(1) + compression(1) + filter(1) + interlace(1)
    width, height, bit_depth, color_type, compression, filter_type, interlace = struct.unpack(">IIBBBBB", png_bytes[16:29])
    assert width == 16
    assert height == 16
    assert bit_depth == 8
    assert color_type == 6
    assert compression == 0
    assert filter_type == 0
    assert interlace == 0
    assert png_bytes[12:16] == b'IHDR'


def test_png_ihdr_size_48():
    png_bytes = atm.png(48)
    width, height, bit_depth, color_type, compression, filter_type, interlace = struct.unpack(">IIBBBBB", png_bytes[16:29])
    assert width == 48
    assert height == 48
    assert bit_depth == 8
    assert color_type == 6
    assert compression == 0
    assert filter_type == 0
    assert interlace == 0
    assert png_bytes[12:16] == b'IHDR'


def test_png_ihdr_size_128():
    png_bytes = atm.png(128)
    width, height, bit_depth, color_type, compression, filter_type, interlace = struct.unpack(">IIBBBBB", png_bytes[16:29])
    assert width == 128
    assert height == 128
    assert bit_depth == 8
    assert color_type == 6
    assert compression == 0
    assert filter_type == 0
    assert interlace == 0
    assert png_bytes[12:16] == b'IHDR'


@pytest.mark.parametrize("size", [16, 48, 128])
def test_png_first_8_bytes(size):
    png_bytes = atm.png(size)
    assert png_bytes[0:8] == b'\x89PNG\r\n\x1a\n'


def test_png_size_1():
    png_bytes = atm.png(1)
    width, height, bit_depth, color_type, compression, filter_type, interlace = struct.unpack(">IIBBBBB", png_bytes[16:29])
    assert width == 1
    assert height == 1
    assert bit_depth == 8
    assert color_type == 6
    assert compression == 0
    assert filter_type == 0
    assert interlace == 0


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

    # Verify three write calls for different sizes with correct data
    assert len(captured_calls) == 3
    for path, data in captured_calls:
        filename = os.path.basename(path)
        if filename == "icon16.png":
            assert data == atm.png(16)
        elif filename == "icon48.png":
            assert data == atm.png(48)
        elif filename == "icon128.png":
            assert data == atm.png(128)
        else:
            raise AssertionError(f"Unexpected filename: {filename}")
