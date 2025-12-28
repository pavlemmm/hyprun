#!/usr/bin/env python3
"""
Hyprland Project Launcher (Python ≥3.11)
Reads a YAML project layout, spawns windows in correct workspaces,
including special workspace, without stealing focus.
"""

import subprocess
import yaml
import json
import os
import time
import typer
from dataclasses import dataclass

HC = "hyprctl"
TERMINAL_DEFAULT = "alacritty"

CONFIG_DIR = os.path.expanduser("~/.config/hyprun")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.yaml")
PROJECTS_DIR = os.path.join(CONFIG_DIR, "projects")

@dataclass
class LayoutTask:
    ws: str
    layout: str
    special: bool

@dataclass
class AppConfig:
    terminal: str

app = typer.Typer(help="Hyprland project/session launcher")

def get_config() -> AppConfig:
    cfg = {}
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            cfg = yaml.safe_load(f) or {}
    return AppConfig(
        terminal=cfg.get("terminal", TERMINAL_DEFAULT)
    )

def close_windows_on_ws(ws):
    clients = json.loads(subprocess.check_output([HC, "clients", "-j"], text=True))
    for c in clients:
        if c["workspace"]["name"] == str(ws):
            subprocess.run([HC, "dispatch", "closewindow", f"address:{c['address']}"])

def spawn_window(ws, win, dir, cfg):
    """
    Build the command and spawn the window
    Handles:
        - terminal + cmd -> alacritty -e cmd
        - normal apps + args
    """
    app = win["app"]


    match app:
        case "terminal":
            cmd = (
                f'{cfg.terminal} --working-directory {dir} '
                f'-e zsh -c "{win.get("args", "")}; exec zsh"'
            )
        case "nvim":
            cmd = f'{cfg.terminal} --working-directory {dir} -e nvim'
        case "opencode":
            cmd = f'{cfg.terminal} --working-directory {dir} -e opencode'
        case _:
            cmd = f'{app} {win.get("args", "")}'

    floating = ""
    if win.get("float", False):
        parts = ["float"]
        if win.get("center", True):
            parts.append("center")
        size = win.get("size", "75%")
        parts.append(f"size {size} {size}")
        floating = "; ".join(parts) + ";"

    win_rules = f"[workspace {ws} silent; {floating}]"

    # Add delay to window if you want to wait for something
    delay = win.get("delay", None)
    if delay: time.sleep(delay)

    # spawn window with hyprctl
    subprocess.run([HC, "dispatch", f"exec {win_rules} {cmd}"])


def set_layout(ws, layout, special=False):
    if special:
        subprocess.run([HC, "dispatch", f"togglespecialworkspace {ws}"])
        if layout == "horizontal":
            subprocess.run([HC, "dispatch", "orientationtop"])
        subprocess.run([HC, "dispatch", f"togglespecialworkspace {ws}"])
        return

    subprocess.run([HC, "dispatch", f"workspace {ws}"])
    if layout == "horizontal":
        subprocess.run([HC, "dispatch", "layoutmsg", "orientationtop"])
    subprocess.run([HC, "dispatch", f"workspace previous"])

def launch_project(project_file):
    with open(project_file, "r") as f:
        data = yaml.safe_load(f)

    project_dir = os.path.expanduser(data.get("dir", "~"))

    # if dir doesnt exist
    os.makedirs(project_dir, exist_ok=True)

    workspaces = data.get("workspaces", {})
    special_workspaces = data.get("special", {})
    commands = data.get("commands", [])
    layouts = []

    cfg = get_config()

    # exec pre commands
    for command in commands:
        subprocess.run(command, shell=True, check=True)

    # iterate through workspaces
    for ws_key, ws_data in workspaces.items():
        windows = ws_data.get("windows", [])

        layout = ws_data.get("layout")
        if layout:
            layouts.append(LayoutTask(ws_key, layout, False))

        close_windows_on_ws(ws_key)
        for win in windows:
            spawn_window(ws_key, win, project_dir, cfg)

    # iterate through special workspaces
    for special_key, special_data in special_workspaces.items():
        windows = special_data.get("windows", [])

        layout = special_data.get("layout")
        if layout:
            layouts.append(LayoutTask(special_key, layout, True))

        close_windows_on_ws(f"special:{special_key}")
        for win in windows:
            spawn_window(f"special:{special_key}", win, project_dir, cfg)

    # set layouts
    for task in layouts:
        set_layout(task.ws, task.layout, task.special)


@app.command()
def ls():
    """List available projects"""
    if not os.path.exists(PROJECTS_DIR):
        typer.echo("No projects directory found")
        raise typer.Exit(1)

    for f in sorted(os.listdir(PROJECTS_DIR)):
        if f.endswith(".yaml"):
            typer.echo(os.path.splitext(f)[0])



@app.command()
def run(project: str):
    """Run a project"""

    project_file = os.path.join(PROJECTS_DIR, f"{project}.yaml")
    if not os.path.exists(project_file):
        typer.echo(f"Project '{project}' not found")
        raise typer.Exit(1)

    typer.echo(f"Running project: {project}")
    launch_project(project_file)


if __name__ == "__main__":
    app()
