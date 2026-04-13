# Terminal Theme Manager

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)
![License](https://img.shields.io/badge/License-MIT-blue.svg)
![PyPI Version](https://img.shields.io/pypi/v/dev-terminal-theme-manager)
![GitHub stars](https://img.shields.io/github/stars/username/terminal-theme-manager?style=social)

<div align="center">
  <h3>Manage your terminal aesthetics with confidence</h3>
  <p>A lightweight, cross-platform CLI tool for switching and managing shell color themes.</p>
</div>

---

## Description

**Terminal Theme Manager** (`dev-terminal-theme-manager`) is a robust command-line utility designed for developers, DevOps engineers, and power users who value customization. It provides a programmatic way to identify, validate, install, and switch between terminal color themes across different shell environments. With built-in support for TOML configurations and real-time previews, it ensures your terminal remains both functional and visually consistent across your workflow.

## Features

*   **Cross-Platform Support**: Works seamlessly on macOS, Linux, and Windows (via WSL/PowerShell).
*   **Smart Parsing**: Automatically detects and parses existing shell configurations (`bashrc`, `zshrc`).
*   **Color Validation**: Ensures hex/RGB codes meet terminal compatibility and accessibility standards.
*   **Live Previews**: Test color schemes in your current terminal before applying them permanently.
*   **Portable Configs**: Export and share theme configurations as portable TOML files.
*   **Safe Resets**: Quickly revert to factory defaults with a single command.
*   **Dependency Free**: Relies on standard libraries with lightweight dependencies (`click`, `rich`).

## Installation

Install the package directly from PyPI:

```bash
pip install dev-terminal-theme-manager
```

*Ensure you have Python 3.8 or higher installed.*

## Quick Start

Get up and running in seconds. First, discover available themes, then preview one.

```bash
# Install a new theme
ttm install --theme dracula

# Preview the active configuration
ttm preview --theme dracula

# Switch to the new theme immediately
ttm switch --theme dracula
```

## Usage

### Listing Available Themes
List all locally cached themes or fetch from remote repositories.

```bash
# List local themes
ttm list

# Fetch remote repositories
ttm list --remote
```

### Managing Configurations
Export your current setup or parse existing shell files for analysis.

```bash
# Export current settings to a TOML file
ttm export --output my-shell-config.toml

# Analyze the active shell configuration
ttm parse --shell zsh
```

### Previewing and Validation
Validate specific color codes or preview a theme in the terminal.

```bash
# Preview a specific theme before installing
ttm preview --theme monokai-pro

# Validate a color hex code
ttm validate --color #ff00ff
```

### System Maintenance
Reset your terminal if something goes wrong or you need a clean slate.

```bash
# Restore default terminal configuration
ttm reset
```

## Architecture

The project is modular, allowing for independent testing and extension of core functionalities.

| Module | Description |
| :--- | :--- |
| **`theme-parser`** | Parses user shell configurations (`bashrc`, `zshrc`, `profile`) to identify active themes. |
| **`color-validator`** | Validates hex/rgb color codes for terminal compatibility and accessibility compliance. |
| **`theme-installer`** | Applies selected theme configurations to shell initialization files securely. |
| **`theme-list`** | Lists available themes from local cache or fetches from remote repositories. |
| **`theme-export`** | Exports the current terminal configuration to a portable TOML file. |
| **`theme-preview`** | Displays a live preview of selected theme colors within the current terminal session. |
| **`theme-reset`** | Restores the default terminal configuration to factory settings. |

## Contributing

Contributions are welcome! Please follow these steps to get started:

1.  **Fork** the repository.
2.  **Create a branch** for your feature (`git checkout -b feature/amazing-feature`).
3.