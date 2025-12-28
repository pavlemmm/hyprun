# Hyprun

Hyprland Project/Session Launcher written in Python.
Launch multiple projects with predefined workspace layouts, windows, and special workspaces.

---

## Features

* Spawn windows/apps in specific Hyprland workspaces
* Support for special floating windows
* Execute pre-commands (e.g., `systemctl start docker`) before launching
* Simple CLI:

  * `hyprun ls` – list available projects
  * `hyprun run <project>` – run a project
* Optional integration with `rofi` for project selection

---

## Installation

**Recommended via pipx**:

```bash
pipx install .
```

**For development / editable install**:

```bash
pip install -e .
```

---

## Configuration

### Global config

Create `~/.config/hyprun/config.yaml`:

```yaml
terminal: alacritty
```

This sets the default terminal used for `terminal` apps in projects.

### Projects

Place your project YAML files in `~/.config/hyprun/projects/`.

Example: `petera.yaml`:

```yaml
project: petera
dir: ~/Documents/petera/

# Optional commands executed before launching windows
commands:
  - systemctl start docker

workspaces:
  2:
    windows:
      - app: terminal
        args: npm run dev

  3:
    layout: horizontal
    windows:
      - app: terminal
        args: docker compose up
      - app: terminal
        args: docker exec -it petera-postgres psql -U postgres -d petera
        delay: 0.5

  4:
    windows:
      - app: nvim

  5:
    windows:
      - app: terminal
        args: opencode

special:
  sp:
    windows:
      - app: terminal
        float: true
        center: true
        size: "75%"
```

**Field explanations:**

* `commands` – list of commands executed before spawning windows.
* `workspaces` – definition of workspaces and their windows.

  * `layout` – `horizontal` or `vertical`. If omitted, default layout is used.
  * `windows` – list of windows with parameters:

    * `app` – application name (e.g., `terminal`, `nvim`).
    * `args` – command or arguments passed to the application.
    * `delay` – optional delay before spawning (seconds).
* `special` – definition of special workspaces and their windows.

* `float` – boolean, whether the window is floating.
* `center` – boolean, whether it should be centered.
* `size` – window size (e.g., `"75%"`).

---

## Usage

List available projects:

```bash
hyprun ls
```

Run a project:

```bash
hyprun run petera
```

### Rofi integration example

You can launch projects via `rofi` with this script:

```bash
#!/usr/bin/env bash

if pgrep -x rofi; then
    killall rofi
    exit
fi

chosen=$(hyprun ls | rofi -dmenu -i -p "run project")

if [ -n "$chosen" ]; then
    hyprun run "$chosen"
fi
```

This allows selecting a project from a dmenu-like interface.

---

## License

MIT License
