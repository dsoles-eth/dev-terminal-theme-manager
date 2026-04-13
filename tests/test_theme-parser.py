import pytest
from unittest.mock import patch, mock_open, MagicMock
import theme_parser

# Constants for test data
BASH_CONFIG_CONTENT = """
# Bash config
export SHELL=/bin/bash
export THEME=dracula
alias ll='ls -la'
"""

ZSH_CONFIG_CONTENT = """
# Zsh config
export SHELL=/bin/zsh
typeset -gz THEME='gruvbox-dark'
alias ls='ls --color=auto'
"""

EMPTY_CONFIG_CONTENT = """
# Empty config
"""

MISSING_FILE_ERROR = FileNotFoundError("[Errno 2] No such file or directory: '/nonexistent/path'")

@pytest.fixture
def mock_file_open():
    """Fixture to patch the open function and return mock file handles."""
    with patch('builtins.open', side_effect=mock_open(read_data=BASH_CONFIG_CONTENT)):
        yield


@pytest.fixture
def mock_zsh_file_open():
    """Fixture to patch the open function for zsh content."""
    with patch('builtins.open', side_effect=mock_open(read_data=ZSH_CONFIG_CONTENT)):
        yield


@pytest.fixture
def mock_empty_file_open():
    """Fixture to patch the open function for empty content."""
    with patch('builtins.open', side_effect=mock_open(read_data=EMPTY_CONFIG_CONTENT)):
        yield


@pytest.fixture
def mock_api_call():
    """Fixture to mock external API calls."""
    with patch('theme_parser.requests.get', autospec=True) as mock_get:
        mock_response = MagicMock()
        mock_response.json.return_value = {"theme_name": "dracula", "valid": True}
        mock_get.return_value = mock_response
        yield mock_get


class TestShellDetection:
    """Tests for detecting shell types from config files."""

    @patch('theme_parser.parse_config')
    def test_detect_bash_type(self, mock_parse, mock_file_open):
        """Happy path: Correctly identifies bash syntax."""
        # Simulate bash detection logic based on extension or shebang
        result = theme_parser.detect_shell_type("path/to/bashrc")
        assert result == "bash"

    @patch('theme_parser.parse_config')
    def test_detect_zsh_type(self, mock_parse, mock_zsh_file_open):
        """Happy path: Correctly identifies zsh syntax."""
        result = theme_parser.detect_shell_type("path/to/zshrc")
        assert result == "zsh"

    @patch('theme_parser.parse_config')
    def test_detect_unknown_type(self, mock_parse):
        """Error case: Returns unknown for unrecognized shells or content."""
        result = theme_parser.detect_shell_type("path/to/unknown")
        assert result == "unknown"


class TestConfigParsing:
    """Tests for parsing configuration file contents."""

    @patch('builtins.open', side_effect=mock_open(read_data=BASH_CONFIG_CONTENT))
    def test_parse_config_happy_path(self):
        """Happy path: Successfully parses valid bashrc content."""
        config = theme_parser.parse_config("path/to/bashrc")
        assert isinstance(config, dict)
        assert 'THEME' in config
        assert config['THEME'] == 'dracula'