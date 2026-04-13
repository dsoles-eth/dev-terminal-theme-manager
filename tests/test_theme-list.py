import pytest
import json
import os
import io
import sys
from unittest.mock import patch, MagicMock, mock_open
import theme_list

# Fixtures for test data and mocking dependencies

@pytest.fixture
def themes_data():
    """Provide sample theme data."""
    return [
        {"id": "dark", "name": "Dark Theme", "colors": {"bg": "#000", "fg": "#fff"}},
        {"id": "light", "name": "Light Theme", "colors": {"bg": "#fff", "fg": "#000"}},
        {"id": "monokai", "name": "Monokai", "colors": {"bg": "#272822", "fg": "#f8f8f2"}}
    ]

@pytest.fixture
def mock_cache_dir(tmp_path):
    """Create a temporary directory to act as a cache location."""
    cache_path = tmp_path / "themes_cache"
    cache_path.mkdir()
    return str(cache_path)

@pytest.fixture
def mock_api_response():
    """Return a mock response for API calls."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "themes": [
            {"id": "remote1", "name": "Remote Theme 1"},
            {"id": "remote2", "name": "Remote Theme 2"}
        ]
    }
    return mock_response

@pytest.fixture(autouse=True)
def mock_network_dependencies():
    """Disable real network calls by mocking requests globally for tests."""
    with patch("theme_list.requests") as mock_requests:
        yield mock_requests

@pytest.fixture
def mock_os_functions():
    """Mock OS and filesystem functions to prevent real I/O."""
    with patch.object(theme_list, 'os') as mock_os_module:
        mock_os_module.path.isdir.return_value = True
        mock_os_module.path.exists.return_value = True
        mock_os_module.makedirs = MagicMock()
        yield mock_os_module

@pytest.fixture
def mock_json_dumps():
    """Mock JSON serialization."""
    with patch.object(theme_list, 'json') as mock_json:
        mock_json