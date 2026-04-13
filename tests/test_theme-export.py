import sys
from unittest.mock import patch, mock_open, MagicMock
import pytest
import theme_export

@pytest.fixture
def valid_theme_config():
    return {
        "colors": {
            "background": "#1e1e1e",
            "foreground": "#d4d4d4",
            "selection": "#333333"
        },
        "fonts": {
            "family": "FiraCode",
            "size": 12
        },
        "valid": True
    }

@pytest.fixture
def invalid_theme_config():
    return {
        "colors": {},
        "missing_required_key": True
    }

@pytest.fixture
def file_path():
    return "/tmp/test_theme.toml"

@pytest.fixture
def mock_toml_library():
    with patch('theme_export.tomli_w') as mock_toml:
        mock_toml.dumps.return_value = "content"
        yield mock_toml

@pytest.fixture
def mock_open_function():
    return mock_open()

def test_validate_config_success(valid_theme_config):
    """Test that valid configuration passes validation."""
    result = theme_export.validate_config(valid_theme_config)
    assert result is True

def test_validate_config_missing_keys(valid_theme_config, invalid_theme_config):
    """Test that configuration missing required keys fails validation."""
    valid_theme_config.pop("valid")
    result = theme_export.validate_config(valid_theme_config)
    assert result is False

def test_validate_config_invalid_type(valid_theme_config):
    """Test that configuration with wrong data types fails validation."""
    valid_theme_config["colors"]["size"] = "not_an_int"
    result = theme_export.validate_config(valid_theme_config)
    assert result is False

def test_export_config_success(valid_theme_config, file_path, mock_open_function, mock_toml_library):
    """Test successful export of configuration to TOML file."""
    with patch('theme_export.open', mock_open_function):
        result = theme_export.export_config(valid_theme_config, file_path)
        assert result is True
        mock_open_function.assert_called_once_with(file_path, 'w')
        mock_toml_library.dumps.assert_called_once()

def test_export_config_validation_failure(valid_theme_config, invalid_theme_config, file_path):
    """Test that export does not proceed if validation fails."""
    with patch('theme_export.open'):
        result = theme_export.export_config(invalid_theme_config, file_path)
        assert result is False

def test_export_config_io_error(valid_theme_config, file_path, mock_toml_library, mocker):
    """Test handling of IOError during file writing."""
    mocker.patch('theme_export.open', side_effect=PermissionError("No permission"))
    with patch('theme_export.tomli_w'):
        result = theme_export.export_config(valid_theme_config, file_path)
        assert result is False

def test_get_current_config_returns_dict(valid_theme_config):
    """Test that get_current_config returns the expected dictionary structure."""
    with patch.object(theme_export, 'CURRENT_STATE', valid_theme_config):
        result = theme_export.get_current_config()
        assert isinstance(result, dict)

def test_get_current_config_empty_state():
    """Test get_current_config with empty or None state."""
    with patch.object(theme_export, 'CURRENT_STATE', {}):
        result = theme_export.get_current_config()
        assert result == {}

def test_get_current_config_exception_handling():
    """Test that get_current_config handles internal exceptions gracefully."""
    with patch.object(theme_export, 'get_state', side_effect=Exception("State unavailable")):
        result = theme_export.get_current_config()
        assert result is None or result == {}