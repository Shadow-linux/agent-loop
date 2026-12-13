#!/usr/bin/env python3
"""Install four Codex shortcuts that use the controller in this checkout."""

import argparse
import hashlib
import stat
from pathlib import Path

from checker_support import atomic_write_bytes, configure_utf8_stdio, require_supported_python


ROOT = Path(__file__).resolve().parents[1]
SHORTCUTS = ("loop-start", "loop-check", "loop-tidy", "loop-board")
FILES = ("SKILL.md", "agents/openai.yaml")
RECEIPT = ".agent-loop-shortcut.sha256"


def exists(path, *, directory=False):
    """Refuse links (including broken links and Windows junctions) before following them."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    expected = stat.S_ISDIR(info.st_mode) if directory else (
        stat.S_ISREG(info.st_mode) and info.st_nlink == 1
    )
    if not expected or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Refusing linked or unexpected path: {path}")
    return True


def receipt(files):
    return hashlib.sha256(b"\0".join(files[name] for name in FILES)).hexdigest().encode()


def installed(target):
    if not exists(target, directory=True):
        return {}
    if not exists(target / "agents", directory=True) or not all(
        exists(target / name) for name in (*FILES, RECEIPT)
    ):
        raise ValueError(f"Refusing unmanaged or incomplete skill: {target}")
    files = {name: (target / name).read_bytes() for name in FILES}
    if (target / RECEIPT).read_bytes() != receipt(files):
        raise ValueError(f"Refusing locally modified skill: {target}")
    return files


def install(dest):
    exists(dest, directory=True)
    scripts = ("loop board_inventory board_memory board_project board_render board_text checker_support "
               "deliver delivery_host delivery_console delivery_loop delivery_planner delivery_project delivery_store "
               "check-feature-context check-root-agents-blocks feature_authority_support feature_archive_support "
               "requirement_product_support "
               "legacy lightweight_change_support root_agents_support stage_barrier work work_board work_memory work_store")
    references = ("runtime design autonomous-delivery project-guidance project-skills work memory onboarding-knowledge-base managed-controller "
                  "managed-design managed-runtime managed-project-guidance")
    assets = ("index.html", "dashboard.css", "work.css", "dashboard.js", "work.js")
    for path in ("SKILL.md", "templates/root-AGENTS.md", "templates/managed-root-AGENTS.md",
                 "templates/delivery-console.html",
                 *(f"scripts/{name}.py" for name in scripts.split()),
                 *(f"references/{name}.md" for name in references.split()),
                 *(f"templates/dashboard/{name}" for name in assets)):
        if not (ROOT / path).is_file():
            raise ValueError(f"Incomplete Agent Loop source: {ROOT / path}")

    # Check the whole set before writing any shortcuts.
    updates = {}
    for name in SHORTCUTS:
        source = ROOT / "codex" / name
        # Codex discovers nested SKILL.md files, including otherwise inactive templates.
        files = {"SKILL.md": (source / "SKILL.template.md").read_bytes(),
                 "agents/openai.yaml": (source / "agents/openai.yaml").read_bytes()}
        files["SKILL.md"] = files["SKILL.md"].replace(b"../../", ROOT.as_posix().encode() + b"/")
        target = dest / name
        if installed(target) != files:
            updates[target] = files

    for target, files in updates.items():
        for path, data in files.items():
            atomic_write_bytes(target / path, data)
        atomic_write_bytes(target / RECEIPT, receipt(files))
    print(f"{len(updates)} updated, {len(SHORTCUTS) - len(updates)} unchanged in {dest}")
    print(f"Keep this Agent Loop source available: {ROOT}")
    print("No project instructions were written. In a target project, ask $loop-start to review the Codex startup guidance.")


def main():
    configure_utf8_stdio()
    require_supported_python()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, default=Path("~/.agents/skills"),
                        help="Codex skills directory (default: %(default)s)")
    args = parser.parse_args()
    try:
        install(args.dest.expanduser().absolute())
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
