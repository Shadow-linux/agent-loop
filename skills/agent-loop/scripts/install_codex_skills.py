#!/usr/bin/env python3
"""Check or install optional Codex shortcuts. Project guidance belongs to Codex."""

import argparse
import hashlib
import json
import os
import re
from pathlib import Path

from checker_support import (
    atomic_write_bytes, configure_utf8_stdio, direct_destination, direct_exists, require_supported_python,
)


ROOT = Path(__file__).resolve().parents[1]
SHORTCUTS = {
    "loop-start": "开始或继续任务，记录进展，核验并交付",
    "loop-check": "只读核对进度和缺口",
    "loop-tidy": "预览整理建议。明确要求后再修正笔记或迁移旧数据",
    "loop-board": "打开任务看板和记忆关系图",
    "loop-team": "查看 Agent Team 偏好。on 2 最多并发 2 个子 Agent，on 沿用 Codex 上限，off 关闭协作",
}
FILES = ("SKILL.md", "agents/openai.yaml")
RECEIPT = ".agent-loop-shortcut.sha256"


def receipt(files):
    return hashlib.sha256(b"\0".join(files[name] for name in FILES)).hexdigest().encode()


def installed(target):
    if not direct_exists(target, directory=True):
        return {}
    if not direct_exists(target / "agents", directory=True) or not all(
        direct_exists(target / name) for name in (*FILES, RECEIPT)
    ):
        raise ValueError(f"已保留未托管或不完整的入口 {target}。请先备份并核对原件。")
    files = {name: (target / name).read_bytes() for name in FILES}
    if (target / RECEIPT).read_bytes() != receipt(files):
        raise ValueError(f"已保留本地修改过的入口 {target}。请先备份并核对差异。")
    return files


def skill_roots(dest):
    home = Path.home()
    roots = [home / ".agents/skills", home / ".codex/skills", dest]
    if os.environ.get("CODEX_HOME"):
        roots.append(Path(os.environ["CODEX_HOME"]).expanduser().absolute() / "skills")
    cwd = Path.cwd()
    # Only the current project and its ancestor instructions, never sibling projects.
    boundary = next((p for p in (cwd, *cwd.parents) if (p / ".git").exists()), cwd)
    for folder in (cwd, *cwd.parents):
        roots.extend((folder / ".agents/skills", folder / ".codex/skills"))
        if folder == boundary:
            break
    return dict.fromkeys(p.resolve() for p in roots)


def declared_name(skill):
    """Read the top-level name, including a one-line YAML block scalar."""
    with skill.open(encoding="utf-8-sig", errors="replace") as stream:
        if stream.readline().strip() != "---":
            return None
        root_indent = None
        for line in stream:
            if line.rstrip() == "---":
                break
            content = line.lstrip()
            if not content or content.startswith("#"):
                continue
            # YAML permits the entire mapping to be indented. Ignore nested keys.
            indent = len(line) - len(content)
            if root_indent is None:
                root_indent = indent
            key, colon, value = content.partition(":")
            if indent != root_indent or not colon or key.strip(" '\"") != "name":
                continue
            if not value.strip() or value.lstrip().startswith("#"):
                # A plain or quoted scalar can start on the next indented line.
                value = next((part for part in stream
                              if part.strip() and not part.lstrip().startswith("#")), "")
                if not value.startswith(" " * (root_indent + 1)):
                    return None
            value = value.split("#", 1)[0].strip()
            value = re.sub(r"^(?:(?:!!str|&\S+)\s+)+", "", value)
            if re.fullmatch(r"[>|][1-9+-]{0,2}", value):
                # Recognized shortcut names occupy a single indented line.
                body = next((part for part in stream if part.strip()), "")
                return body.strip() if body.startswith(" " * (root_indent + 1)) else None
            # Codex trims decoded names, including quoted aliases in other directories.
            if value.startswith('"'):
                try:
                    return json.loads(value).strip()
                except json.JSONDecodeError:
                    pass
            return value.strip("'\"").strip()
    return None


def entries(root):
    """Inspect conventional skill headers without executing skills or traversing linked trees."""
    names = {"agent-loop", *SHORTCUTS}
    for base, dirs, files in os.walk(root, followlinks=False):
        path = Path(base)
        dirs[:] = [name for name in dirs if name != ".git"]
        candidates = [path] if "SKILL.md" in files else []
        candidates.extend(path / name for name in dirs if (path / name).is_symlink())
        for folder in candidates:
            if folder.name in names:
                yield folder.name, folder
            skill = folder / "SKILL.md"
            if skill.is_symlink() or not skill.is_file():
                continue
            name = declared_name(skill)
            if name in names and name != folder.name:
                yield name, folder


def check_homes(dest):
    """Avoid mixing two versions or shadowing another command."""
    found = {item for root in skill_roots(dest) for item in entries(root)}
    main = sorted(path for name, path in found if name == "agent-loop")
    if len(main) > 1 or (main and main[0].resolve() != ROOT):
        paths = "\n".join(str(p) for p in main)
        raise ValueError(f"发现多份主技能或安装路径与来源不一致。当前来源 {ROOT}\n{paths}\n"
                         "请先备份并核对版本，保留一个可发现的副本，从该副本运行安装器。不要删除链接源。")
    for name, path in sorted(found):
        if name in SHORTCUTS and path != dest / name:
            raise ValueError(f"已在另一位置发现同名入口 ${name} · {path}。请保留自定义内容并核对安装位置。")
    return bool(main)


def install(dest, *, check=False):
    dest = direct_destination(dest)
    main_found = check_homes(dest)
    scripts = ("loop board_inventory board_memory board_project board_render board_text checker_support "
               "legacy markdown_links offline stage_barrier")
    references = "runtime design project-guidance work memory briefs"
    assets = ("index.html", "dashboard.css", "work.css", "reader.css", "dashboard.js", "work.js",
              "graph.js", "reader.js", "marked.umd.js")
    shared = ("base.css", "brand.html", "markdown.css", "markdown.js")

    for path in ("SKILL.md", "templates/root-AGENTS.md", "templates/managed-root-AGENTS.md",
                 *(f"scripts/{name}.py" for name in scripts.split()),
                 *(f"references/{name}.md" for name in references.split()),
                 *(f"templates/shared/{name}" for name in shared),
                 *(f"templates/dashboard/{name}" for name in assets)):
        if not (ROOT / path).is_file():
            raise ValueError(f"Incomplete Agent Loop source: {ROOT / path}")

    # Check the whole set before writing any shortcuts.
    updates = {}
    version = re.search(r"^Version: ([0-9.]+)$", (ROOT / "SKILL.md").read_text(encoding="utf-8"), re.M)
    if not version:
        raise ValueError(f"Cannot identify the Agent Loop version in {ROOT}")
    print(f"Agent Loop {version[1]} · Codex · {'只读检查' if check else '快捷入口安装'}")
    print(f"来源 {ROOT}")
    print(f"检查个人和项目技能目录。解析根目录链接，根内的链接只检查直接入口。当前目录 {Path.cwd()}")
    status = {}
    for name in SHORTCUTS:
        source = ROOT / "codex" / name
        # Codex discovers nested SKILL.md files, including otherwise inactive templates.
        files = {"SKILL.md": (source / "SKILL.template.md").read_bytes(),
                 "agents/openai.yaml": (source / "agents/openai.yaml").read_bytes()}
        files["SKILL.md"] = files["SKILL.md"].replace(b"../../", ROOT.as_posix().encode() + b"/")
        target = dest / name
        previous = installed(target)
        if previous != files:
            updates[target] = files
        status[name] = "文件一致" if previous == files else "待更新" if previous else "未安装"

    if check:
        print(f"只读检查结束。有 {len(updates)} 个入口可安装或更新，未写入文件。")
        if updates:
            print("如需安装，请在目标项目中重新运行同一份 install_codex_skills.py，去掉 --check。")
    else:
        for target, files in updates.items():
            for path, data in files.items():
                atomic_write_bytes(target / path, data)
            atomic_write_bytes(target / RECEIPT, receipt(files))
            status[target.name] = "已写入"
        print(f"已写入 {len(updates)} 个，保留 {len(SHORTCUTS) - len(updates)} 个。目录 {dest}")
        print("请保留来源目录，移动或升级后重新运行安装器。")
    for name, usage in SHORTCUTS.items():
        print(f"  ${name}  {status[name]} · {usage}")
    if main_found:
        print("在目标项目新开 Codex 会话，输入 $ 确认可用入口。只装主技能也可直接描述任务。")
        print("$agent-loop 接入或更新当前项目，保留团队约定，告诉我可用命令。")
    else:
        print("常用目录未检测到 $agent-loop 主技能。请核对安装位置，安装方法见 Usage.md。")
    print("安装器只写指定的快捷入口目录。接入时 Codex 会自动维护 AGENTS.md，旧数据迁移需另行提出。")
    print("接入后直接说需求，Codex 会把进展写入 Markdown。需要最新看板时用 $loop-board，或直接说“打开项目看板”。")
    brief_files = ("scripts/brief.py", "templates/brief/index.html", "templates/brief/brief.css",
                   "templates/brief/brief.js")
    if all((ROOT / name).is_file() for name in brief_files):
        print("方案默认在对话中比较。你明确要求或同意后，Codex 才会生成独立网页。看网页不代表选定方案。")
    else:
        print("这份安装缺少独立报告资源，可在对话中比较方案。")


def main():
    configure_utf8_stdio()
    require_supported_python()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Show entry points and conflicts without writing files")
    parser.add_argument("--dest", type=Path, default=Path("~/.agents/skills"),
                        help="Codex skills directory (default: %(default)s)")
    args = parser.parse_args()
    try:
        install(args.dest.expanduser().absolute(), check=args.check)
    except (OSError, ValueError, RuntimeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
