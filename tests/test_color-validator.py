import pytest
import unittest.mock as mock
import color_validator


@pytest.fixture
def valid_short_hex():
    return "#F00"


@pytest.fixture
def valid_long_hex():
    return "#FF0000"


@pytest.fixture
def valid_rgb_tuple():
    return (255, 128, 64)


@pytest.fixture
def invalid_hex_chars():
    return "#ZZZZZZ"


@pytest.fixture
def rgb_negative():
    return (-1, 255, 255)


@pytest.fixture
def rgb_overflow():
    return (256, 0, 0)


class TestHexValidation:
    def test_validate_hex_valid_short_format(self, valid_short_hex):
        result = color_validator.validate_hex(valid_short_hex)
        assert result is True

    def test_validate_hex_valid_long_format(self, valid_long_hex):
        result = color_validator.validate_hex(valid_long_hex)
        assert result is True

    def test_validate_hex_invalid_characters(self, invalid_hex_chars):
        with pytest.raises(ValueError):