import pytest
import sys
import io
from unittest.mock import patch, MagicMock, call
from theme_preview import (
    fetch_theme_config,
    generate_ansi_preview,
    validate_color_code,
    save_theme_snapshot
)

# Fixtures
@pytest.fixture
def mock_requests_module():
    """Mock the requests module to prevent actual network calls."""
    with patch('theme_preview.requests') as mock_requests:
        yield mock_requests

@pytest.fixture
def standard_theme_data():
    """Provide standard test theme data."""
    return {
        "name": "Dark",
        "background": "#1e1e1e",
        "text": "#d4d4d4",
        "cursor": "#ffffff"
    }

@pytest.fixture
def invalid_color():
    """Provide invalid color string for error testing."""
    return "#XYZ999"

@pytest.fixture
def capture_stdout():
    """Capture stdout output for testing."""
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    yield sys.stdout
    sys.stdout = old_stdout

@pytest.fixture
def mock_filesystem():
    """Mock filesystem operations to prevent real writes."""
    with patch('os.path') as mock_os:
        mock_os.path.dirname.return_value = '/tmp'
        mock_os.path.exists.return_value = True
        yield mock_os

# Tests for fetch_theme_config
@patch('theme_preview.requests.get')
def test_fetch_theme_config_success(mock_get, standard_theme_data):
    """Test successful retrieval of theme configuration."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = standard_theme_data
    mock_get.return_value = mock_response

    result = fetch_theme_config("dark-theme")

    assert result == standard_theme_data
    mock_get.assert_called_once_with("https://api.themes/preview/dark-theme")

@patch('theme_preview.requests.get')
def test_fetch_theme_config_network_error(mock_get, standard_theme_data):
    """Test handling of network connection errors."""
    import requests
    mock_get.side_effect = requests.exceptions.ConnectionError("Network unreachable")

    with pytest.raises(requests.exceptions.ConnectionError):
        fetch_theme_config("dark-theme")

    mock_get.assert_called_once()

@patch('theme_preview.requests.get')
def test_fetch_theme_config_invalid_id(mock_get):
    """Test handling of non-existent theme ID."""
    mock_response = MagicMock()
    mock_response.status_code = 404
    mock_get.return_value = mock_response

    with pytest.raises(ValueError):
        fetch_theme_config("invalid-id-999")

    mock_get.assert_called_once()

# Tests for generate_ansi_preview
@patch('theme_preview.requests.get')
def test_generate_ansi_preview_happy_path(mock_get, capture_stdout, standard_theme_data):
    """Test generating ANSI codes for valid theme."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = standard_theme_data
    mock_get.return_value = mock_response

    generate_ansi_preview("dark-theme", capture_stdout)

    output = capture_stdout.getvalue()
    assert "Background" in output or "#1e1e1e" in output
    assert len(output) > 0

@patch('theme_preview.requests.get')
def test_generate_ansi_preview_empty_theme(mock_get):
    """Test handling of empty theme data."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {}
    mock_get.return_value = mock_response

    generate_ansi_preview("empty-theme")

@patch('theme_preview.requests.get')
def test_generate_ansi_preview_missing_data(mock_get, standard_theme_data):
    """Test behavior when essential data is missing."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    incomplete_data = standard_theme_data
    del incomplete_data['background']
    mock_response.json.return_value = incomplete_data
    mock_get.return_value = mock_response

    generate_ansi_preview("incomplete-theme")

# Tests for validate_color_code
def test_validate_color_code_valid_hex(mock_requests_module):
    """Test validation of valid hexadecimal color codes."""
    assert validate_color_code("#FFFFFF") is True
    assert validate_color_code("#000000") is True
    assert validate_color_code("#F00") is True

def test_validate_color_code_invalid_format(mock_requests_module):
    """Test rejection of invalid color string formats."""
    assert validate_color_code("FFFFFF") is False
    assert validate_color_code("#XYZ999") is False
    assert validate_color_code("red") is False

def test_validate_color_code_edge_cases(mock_requests_module):
    """Test edge cases in color validation."""
    assert validate_color_code("#GHIJKL") is False
    assert validate_color_code("") is False
    assert validate_color_code("#112233") is True

# Tests for save_theme_snapshot
@patch('theme_preview.open')
@patch('theme_preview.json')
def test_save_theme_snapshot_success(mock_json, mock_open, mock_filesystem):
    """Test successful saving of theme snapshot to file."""
    data = {"theme": "test", "status": "saved"}
    save_theme_snapshot(data)

    mock_open.assert_called_once()
    mock_filesystem.path.dirname.assert_called()

@patch('theme_preview.open')
@patch('theme_preview.json')
def test_save_theme_snapshot_permission_error(mock_json, mock_open):
    """Test handling permission errors during save."""
    mock_open.side_effect = PermissionError("Permission denied")
    
    with pytest.raises(SystemError):
        save_theme_snapshot({"test": True})

@patch('theme_preview.open')
@patch('theme_preview.json')
def test_save_theme_snapshot_validation_error(mock_json, mock_open):
    """Test handling of invalid data structures."""
    invalid_data = None
    
    with pytest.raises(ValueError):
        save_theme_snapshot(invalid_data)