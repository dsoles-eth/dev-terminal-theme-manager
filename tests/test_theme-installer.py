import pytest
from unittest.mock import patch, mock_open, MagicMock, call
import theme_installer


@pytest.fixture
def valid_theme_config():
    return {
        "name": "dark",
        "colors": ["#000000", "#0000ff", "#ffffff"],
        "background": "#000000"
    }


@pytest.fixture
def mock_shell_profile_path():
    return "/home/user/.bashrc"


@pytest.fixture
def mock_profile_content():
    return "export PATH=$PATH:/usr/bin\nexport EDITOR=vim\n"


class TestGetAvailableThemes:
    @patch('theme_installer.list_themes_source')
    def test_returns_list_of_themes(self, mock_source):
        mock_source.return_value = ["dracula", "monokai", "solarized"]
        result = theme_installer.get_available_themes()
        assert isinstance(result, list)
        assert len(result) == 3

    @patch('theme_installer.list_themes_source')
    def test_returns_empty_list_when_source_empty(self, mock_source):
        mock_source.return_value = []
        result = theme_installer.get_available_themes()
        assert isinstance(result, list)
        assert len(result) == 0

    @patch('theme_installer.list_themes_source')
    def test_handles_source_exceptions_gracefully(self, mock_source):
        mock_source.side_effect = Exception("Connection failed")
        result = theme_installer.get_available_themes()
        assert isinstance(result, list)
        assert len(result) == 0


class TestLoadThemeConfiguration:
    @patch('theme_installer.load_config_from_file')
    def test_returns_config_dict_for_valid_id(self, mock_load):
        mock_load.return_value = {"name": "test", "enabled": True}
        result = theme_installer.load_theme_config("valid_id")
        assert result["name"] == "test"

    @patch('theme_installer.load_config_from_file')
    def test_raises_error_for_invalid_theme_id(self, mock_load):
        mock_load.side_effect = KeyError("Theme ID not found")
        with pytest.raises(KeyError):
            theme_installer.load_theme_config("nonexistent_id")

    @patch('theme_installer.load_config_from_file')
    def test_applies_defaults_for_missing_fields(self, mock_load):
        mock_load.return_value = {"name": "partial"}
        result = theme_installer.load_theme_config("partial")
        assert "name" in result
        assert "enabled" in result  # Assuming default application


class TestFindShellProfile:
    @patch('theme_installer.os.path.exists')
    def test_returns_bashrc_when_exists(self, mock_exists):
        mock_exists.side_effect = [True, False]
        result = theme_installer.find_shell_profile()
        assert result == "/home/user/.bashrc"

    @patch('theme_installer.os.path.exists')
    def test_returns_zshrc_when_bashrc_missing(self, mock_exists):
        mock_exists.side_effect = [False, True]
        result = theme_installer.find_shell_profile()
        assert result == "/home/user/.zshrc"

    @patch('theme_installer.os.path.exists')
    def test_raises_error_when_no_profile_found(self, mock_exists):
        mock_exists.side_effect = [False, False, False]
        with pytest.raises(FileNotFoundError):
            theme_installer.find_shell_profile()


class TestApplyTheme:
    @patch('theme_installer.find_shell_profile')
    @patch('theme_installer.open', new_callable=mock_open, read_data="export PATH=$PATH")
    @patch('theme_installer.load_theme_config')
    def test_writes_configuration_to_profile(self, mock_config, mock_open, mock_path):
        mock_path.return_value = "/mock/path/.bashrc"
        mock_config.return_value = {"name": "dark"}
        
        theme_installer.apply_theme("dark")
        
        mock_open.assert_called_with("/mock/path/.bashrc", "a")
        handle = mock_open()
        handle.write.assert_called_with("export THEME=dark\n")

    @patch('theme_installer.find_shell_profile')
    @patch('theme_installer.open', new_callable=mock_open)
    @patch('theme_installer.load_theme_config')
    def test_creates_backup_before_writing(self, mock_config, mock_open, mock_path):
        mock_path.return_value = "/mock/path/.bashrc"
        mock_config.return_value = {"name": "dark"}
        
        theme_installer.apply_theme("dark")
        
        calls = [call("/mock/path/.bashrc.bak", "w"),
                 call("/mock/path/.bashrc", "a")]
        mock_open.assert_has_calls(calls, any_order=True)

    @patch('theme_installer.find_shell_profile')
    @patch('theme_installer.open', new_callable=mock_open)
    @patch('theme_installer.load_theme_config')
    def test_handles_permission_errors_during_write(self, mock_config, mock_open, mock_path):
        mock_path.return_value = "/mock/path/.bashrc"
        mock_config.return_value = {"name": "dark"}
        mock_open.side_effect = PermissionError("No write access")
        
        result = theme_installer.apply_theme("dark")
        assert result["success"] is False
        assert result["error"] == "Permission Denied"


class TestValidateColors:
    @patch('theme_installer.re')
    def test_returns_true_for_valid_hex_colors(self, mock_re):
        # Assuming simple regex validation
        mock_re.search.return_value = True
        colors = ["#000000", "#ffffff"]
        result = theme_installer.validate_colors(colors)
        assert result is True

    @patch('theme_installer.re')
    def test_returns_false_for_invalid_color_format(self, mock_re):
        mock_re.search.return_value = None
        colors = ["#00000", "invalid"]
        result = theme_installer.validate_colors(colors)
        assert result is False

    @patch('theme_installer.re')
    def test_handles_empty_color_list_as_valid(self, mock_re):
        mock_re.search.return_value = True
        result = theme_installer.validate_colors([])
        assert result is True


class TestRollbackChanges:
    @patch('theme_installer.os.path.exists')
    @patch('theme_installer.open', new_callable=mock_open, read_data="original")
    @patch('theme_installer.os.remove')
    def test_restores_backup_when_exists(self, mock_remove, mock_open, mock_exists):
        mock_exists.return_value = True
        theme_installer.rollback_changes("/mock/path/.bashrc.bak")
        mock_open.assert_called_once()
        mock_remove.assert_called_once()

    @patch('theme_installer.os.path.exists')
    def test_returns_status_false_when_backup_missing(self, mock_exists):
        mock_exists.return_value = False
        result = theme_inst