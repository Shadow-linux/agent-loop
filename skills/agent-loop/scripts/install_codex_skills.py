#!/usr/bin/env python3
"""Check, install or refresh optional shortcuts for Codex, DeepSeek Harness or both."""

import argparse
import hashlib
import io
import json
import os
import re
from pathlib import Path

from checker_support import (
    atomic_write_bytes, configure_utf8_stdio, direct_destination, direct_exists, require_supported_python,
)


ROOT = Path(__file__).resolve().parents[1]
SHORTCUTS = {
    "loop-start": "开始或继续任务，记录进展和交付结果",
    "loop-check": "只读核对进度和缺口",
    "loop-tidy": "预览整理建议。明确要求后再修正笔记或迁移旧数据",
    "loop-board": "打开任务看板和记忆关系图",
    "loop-team": "Loop Team · 查看协作偏好。on 沿用当前平台上限，off 关闭协作",
    "loop-manage": "Loop Manage · 查看子项目，给出路径纳入管理，remove 只解除上层关联",
    "loop-maintain": ("Loop Maintain · 定时维护 (Beta)。后台定时巡检项目任务、整理项目记忆。无参数只读查看状态，"
                      "on 开启后先整理一次，首次默认每 6 小时，支持 on 4h、on 6h、on 12h 或每天 on HH:MM，"
                      "off 暂停并保留记录"),
}
MAINTAIN_FILES = ("scripts/maintain.py", "references/maintenance.md",
                  "codex/loop-maintain/SKILL.template.md", "codex/loop-maintain/agents/openai.yaml")
HOSTS = {"codex": ("Codex", "$"), "dsh": ("DeepSeek Harness", "/")}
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


def shortcut_files(name):
    source = ROOT / "codex" / name
    # Codex would discover a nested SKILL.md even before the user opts in.
    body = (source / "SKILL.template.md").read_bytes()
    return {"SKILL.md": body.replace(b"../../", ROOT.as_posix().encode() + b"/"),
            "agents/openai.yaml": (source / "agents/openai.yaml").read_bytes()}


def matches_existing(path, expected):
    direct_destination(path.parent)
    exists = direct_exists(path)
    return not exists if expected is None else exists and path.read_bytes() == expected


def write_checked(path, expected, data, *, attempted=None, confirm=None):
    """Expect None for a new path. Check again after staging, just before replacement."""
    def verify():
        if not matches_existing(path, expected):
            raise ValueError(f"刷新期间文件发生变化，已保留 {path}。")

    def before_replace():
        verify()
        if confirm is not None:
            confirm()
        if attempted is not None:
            attempted.append((path, expected, data))

    verify()
    atomic_write_bytes(path, data, before_replace=before_replace)


def refresh_shortcut(target, files, previous):
    """Keep the old receipt valid on a failed update unless another writer intervenes."""
    if installed(target) != previous or shortcut_files(target.name) != files:
        raise ValueError(f"检查后入口或来源已变化，请重新检查 {target}。")

    def confirm_files():
        if (any(not matches_existing(target / name, data) for name, data in files.items())
                or shortcut_files(target.name) != files):
            raise ValueError(f"刷新期间入口或来源已变化，请重新检查 {target}。")

    attempted = []
    try:
        for name, data in files.items():
            if previous[name] != data:
                write_checked(target / name, previous[name], data, attempted=attempted)
        write_checked(target / RECEIPT, receipt(previous), receipt(files), confirm=confirm_files)
    except (OSError, ValueError, KeyboardInterrupt) as error:
        # Another refresh may have committed the same bytes before our receipt check.
        try:
            complete = installed(target)
        except (OSError, ValueError):
            complete = None
        if complete:
            raise
        unrestored = []
        for path, original, replacement in reversed(attempted):
            try:
                if not matches_existing(path, original):
                    write_checked(path, replacement, original)
            except (OSError, ValueError):
                unrestored.append(str(path))
        if unrestored:
            failure = KeyboardInterrupt if isinstance(error, KeyboardInterrupt) else ValueError
            raise failure(f"{error}。未能恢复 {'、'.join(unrestored)}。请先备份并核对差异。") from error
        raise


def harness_home(key, fallback):
    return Path(os.environ.get(key) or Path.home() / fallback).expanduser().absolute()


def skill_roots(host):
    home = Path.home()
    roots = [home / ".agents/skills", home / ".codex/skills"]
    if os.environ.get("CODEX_HOME"):
        roots.append(Path(os.environ["CODEX_HOME"]).expanduser().absolute() / "skills")
    cwd = Path.cwd()
    # Only the current project and its ancestor instructions, never sibling projects.
    boundary = next((p for p in (cwd, *cwd.parents) if (p / ".git").exists()), cwd)
    if host == "dsh":
        return {p.resolve() for p in (
            boundary / ".dsh/skills", boundary / ".agents/skills",
            harness_home("DSH_HOME", ".dsh") / "skills",
            harness_home("DSH_AGENTS_HOME", ".agents") / "skills",
        )}
    for folder in (cwd, *cwd.parents):
        roots.extend((folder / ".agents/skills", folder / ".codex/skills"))
        if folder == boundary:
            break
    return {p.resolve() for p in roots}


def _inline_name(line):
    """Recognize a top-level name in a single-line YAML flow header, without loading tags."""
    depth, field = 0, []
    for match in re.finditer(r'''"(?:\\.|[^"\\])*"|'(?:''|[^'])*'|[{}\[\],:]|[^{}\[\],:'"#]+|#.*''', line):
        token = match[0].strip()
        if not token:
            continue
        if token in ("{", "["):
            depth += 1
        elif token in ("}", "]"):
            depth -= 1
        elif depth == 1:
            if token == ",":
                field.clear()
            elif len(field) == 2 and field[0].strip("'\"") == "name" and field[1] == ":":
                return token
            else:
                field.append(token)
    return ""


def declared_name(skill):
    """Read the top-level name, including a one-line YAML block scalar."""
    # Only the header of a direct file is relevant, including a linked Harness entry.
    with skill.open("rb") as source:
        header = source.read(65536).decode("utf-8-sig", errors="replace")
    with io.StringIO(header) as stream:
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
                if content.startswith("{"):
                    content = "name: " + _inline_name(content)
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
                    # YAML also accepts two-digit hex escapes. Preserve escaped backslashes.
                    decoded = re.sub(r"\\\\|\\x([0-9a-fA-F]{2})",
                                     lambda m: "\\u00" + m[1] if m[1] else m[0], value)
                    return json.loads(decoded).strip()
                except json.JSONDecodeError:
                    pass
            return value.strip("'\"").strip()
    return None


def entries(root, host):
    """Inspect conventional skill headers without executing skills or traversing linked trees."""
    names = {"agent-loop", *SHORTCUTS}
    for base, dirs, files in os.walk(root, followlinks=False):
        path = Path(base)
        dirs[:] = [name for name in dirs if name != ".git"]
        if host == "dsh":
            # Harness scans one level of bundles and flat Markdown files.
            for filename in files:
                file = path / filename
                if file.suffix == ".md" and file.is_file():
                    name = declared_name(file)
                    if name in names:
                        yield name, file
            candidates = [path / name for name in dirs if (path / name / "SKILL.md").is_file()]
            dirs.clear()
        else:
            candidates = [path] if "SKILL.md" in files else []
            candidates.extend(path / name for name in dirs if (path / name).is_symlink())
        for folder in candidates:
            if folder.name in names:
                yield folder.name, folder
            skill = folder / "SKILL.md"
            if not skill.is_file() or (host == "codex" and skill.is_symlink()):
                continue
            name = declared_name(skill)
            if name in names and name != folder.name:
                yield name, folder


def check_homes(dest, hosts):
    """Avoid mixing two versions or shadowing another command."""
    found, visible = {}, set()
    locations = {host: skill_roots(host) for host in hosts}
    if len(hosts) > 1:
        # Running from HOME must not turn a personal directory into a shared project root.
        personal = (Path.home() / ".agents/skills").resolve()
        harness = (harness_home("DSH_AGENTS_HOME", ".agents") / "skills").resolve()
        if (dest == personal != harness) or any(dest not in roots for roots in locations.values()):
            raise ValueError(f"目录不在两个工具的共享搜索路径中：{dest}。"
                             "请核对 DSH_AGENTS_HOME，或用 --dest 指定项目根目录的 .agents/skills。")
    for host, roots in locations.items():
        for root in roots | {dest}:
            for name, path in entries(root, host):
                found.setdefault((name, path), host)
                if name == "agent-loop" and root in roots and path.resolve() == ROOT:
                    visible.add(host)
    main = sorted(path for name, path in found if name == "agent-loop")
    if len(main) > 1 or (main and main[0].resolve() != ROOT):
        paths = "\n".join(str(p) for p in main)
        raise ValueError(f"发现多份主技能或安装路径与来源不一致。当前来源 {ROOT}\n{paths}\n"
                         "请先备份并核对版本，保留一个可发现的副本，从该副本运行安装器。不要删除链接源。")
    for name, path in sorted(found):
        if name in SHORTCUTS and path != dest / name:
            raise ValueError(f"已在另一位置发现同名入口 {HOSTS[found[name, path]][1]}{name} · {path}。请保留自定义内容并核对安装位置。")
    return visible


def install(dest, *, check=False, host="codex", refresh_existing=False):
    hosts = tuple(HOSTS) if host == "both" else (host,)
    if dest is None:
        shared = Path.home() / ".agents"
        dest = (harness_home("DSH_HOME", ".dsh") if host == "dsh" else shared) / "skills"
    dest = direct_destination(dest)
    main_found = check_homes(dest, hosts)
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
    labels = " + ".join(HOSTS[h][0] for h in hosts)
    print(f"快捷入口目录 {dest}")
    mode = "只读检查" if check else "快捷入口安装"
    if refresh_existing:
        mode = "只读检查已安装入口" if check else "仅刷新已安装入口"
    print(f"Agent Loop {version[1]} · {labels} · {mode}")
    print(f"来源 {ROOT}")
    print(f"检查个人和项目技能目录。解析根目录链接，根内的链接只检查直接入口。当前目录 {Path.cwd()}")
    status = {}
    for name in SHORTCUTS:
        target = dest / name
        previous = installed(target)
        if refresh_existing and not previous:
            status[name] = "未安装，跳过"
            continue
        if name == "loop-maintain":
            missing = next((path for path in MAINTAIN_FILES if not (ROOT / path).is_file()), None)
            if missing:
                print(f"Loop Maintain 缺少 {missing}，请先补全主技能再安装或刷新定时维护入口。")
                status[name] = "保留原入口" if previous else "未安装，跳过"
                continue
        files = shortcut_files(name)
        if previous == files:
            status[name] = "文件一致"
        else:
            updates[target] = (files, previous)
            status[name] = "待更新" if previous else "未安装"

    if check:
        pending = f"待更新 {len(updates)} 个" if refresh_existing else f"有 {len(updates)} 个入口可安装或更新"
        print(f"只读检查结束。{pending}，未写入文件。")
        if updates and refresh_existing:
            print("如需刷新，请保留 --refresh-existing 和原有目标参数，仅去掉 --check 后重跑。")
        elif updates:
            if "文件一致" in status.values() or any(previous for _, previous in updates.values()):
                print("如只需刷新已安装入口，请加上 --refresh-existing 再做只读检查。")
            print("如需安装可用入口，请在目标项目中保留平台和目录参数，重新运行同一份 install_codex_skills.py，去掉 --check。")
    else:
        for target, (files, previous) in updates.items():
            if previous:
                refresh_shortcut(target, files, previous)
            else:
                direct_destination(target.parent)
                target.mkdir(parents=True)
                for path, data in files.items():
                    write_checked(target / path, None, data)
                write_checked(target / RECEIPT, None, receipt(files))
            if installed(target) != files:
                raise ValueError(f"入口校验失败，请重新检查 {target}。")
            status[target.name] = "已更新" if refresh_existing else "已写入"
        if refresh_existing:
            print(f"已更新 {len(updates)} 个，未安装的入口已跳过。目录 {dest}")
        else:
            kept = sum(state in ("文件一致", "保留原入口") for state in status.values())
            print(f"已写入 {len(updates)} 个，保留 {kept} 个。目录 {dest}")
        print("请保留来源目录。移动或升级后，可用 --refresh-existing 只刷新已安装的入口。")
    if refresh_existing and "未安装，跳过" in status.values():
        print("如要补装缺少的快捷入口，请保留原目标，去掉 --refresh-existing 并使用 --check 先预览。")
    for h in hosts:
        label, prefix = HOSTS[h]
        print(f"在目标项目新开 {label} 会话，输入 {prefix} 确认可用入口。")
        for name, usage in SHORTCUTS.items():
            if name == "loop-team" and h == "codex":
                usage += "。on 2 最多并发 2 个子 Agent"
            print(f"  {prefix}{name}  {status[name]} · {usage}")
        if h in main_found:
            print(f"{prefix}agent-loop 接入或更新当前项目，保留团队约定，告诉我可用命令。")
        else:
            print(f"常用目录未检测到 {prefix}agent-loop 主技能。请核对安装位置，双平台共用一份 ~/.agents/skills/agent-loop。详见 Usage.md。")
    print("安装或升级快捷入口不会自动开启定时维护。")
    print("安装器只写指定的快捷入口目录。接入时 Agent 会自动维护 AGENTS.md，旧数据迁移需另行提出。")
    print("在同一项目说“继续”即可从笔记和实际文件接手。要看最新进展可说“打开项目看板”。")
    brief_files = ("scripts/brief.py", "templates/brief/index.html", "templates/brief/brief.css",
                   "templates/brief/brief.js")
    if all((ROOT / name).is_file() for name in brief_files):
        print("方案默认在对话中比较。你明确要求或同意后，Agent 才会生成独立网页。看网页不代表选定方案。")
    else:
        print("这份安装缺少独立报告资源，可在对话中比较方案。")


def main():
    configure_utf8_stdio()
    require_supported_python()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Show entry points and conflicts without writing files")
    parser.add_argument("--refresh-existing", action="store_true",
                        help="Update only installed, managed shortcuts in the selected directory. Skip missing ones.")
    parser.add_argument("--host", choices=(*HOSTS, "both"), default="codex",
                        help="codex (default), dsh (DeepSeek Harness), or both (shared skills)")
    parser.add_argument("--dest", type=Path, help="Shortcut directory (default: ~/.agents/skills, DSH only: $DSH_HOME/skills)")
    args = parser.parse_args()
    try:
        install(args.dest.expanduser().absolute() if args.dest else None, check=args.check, host=args.host,
                refresh_existing=args.refresh_existing)
    except (OSError, ValueError, RuntimeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
