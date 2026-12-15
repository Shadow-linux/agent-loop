"""Render a private, standalone explanation. The caller chooses what to show."""
from __future__ import annotations

from datetime import date
from html import escape
import os
from pathlib import Path
import tempfile

from checker_support import direct_destination
from offline import page


ZH = dict(LANG="zh-CN", SKIP="跳到正文", APPEARANCE="外观", SYSTEM="跟随系统", LIGHT="浅色", DARK="深色",
          FOOTER="本地快照 · 页面仅用于查看，决定以对话为准。", DESCRIPTION="项目说明",
          HEADING="结果预览", SWITCH="切换预览", ALL="全部对照", ADVICE="建议", DECISION="需要你决定",
          REPLY="请在 Codex 对话中回复。", VIEWONLY="切换预览不会提交选择。")
EN = dict(LANG="en", SKIP="Skip to content", APPEARANCE="Appearance", SYSTEM="System", LIGHT="Light", DARK="Dark",
          FOOTER="Local snapshot · For review only. Confirm decisions in chat.", DESCRIPTION="Project brief",
          HEADING="Preview", SWITCH="Switch preview", ALL="Compare all", ADVICE="Recommendation",
          DECISION="Your decision", REPLY="Reply in the Codex conversation.",
          VIEWONLY=" Switching previews does not submit a choice.")


def _text(value):
    return escape(str(value))


def _body(text):
    return f'<div data-markdown>{_text(text)}</div>'


def _flow(steps):
    items = []
    for step in steps:
        label, _, value = str(step).partition("\n")
        number = f'<strong>{_text(value)}</strong>' if value else ""
        items.append(f'<li><span>{_text(label)}</span>{number}</li>')
    return '<ol class="flow">' + "".join(items) + '</ol>' if items else ''


def _preview(views, ui):
    if not views:
        return ""
    buttons, panels = [], []
    for i, (label, (steps, note)) in enumerate(views.items()):
        buttons.append(f'<button aria-controls="view-{i}">{_text(label)}</button>')
        panels.append(f'<section id="view-{i}" data-view><h3>{_text(label)}</h3>'
                      f'{_flow(steps)}{_body(note)}</section>')
    controls = ""
    if len(views) > 1:
        controls = (f'<div class="switch" role="group" aria-label="{ui["SWITCH"]}" hidden>'
                    + "".join(buttons) + f'<button data-all>{ui["ALL"]}</button></div>')
    return (f'<section class="preview"><div class="bar"><h2>{ui["HEADING"]}</h2>' + controls
            + '</div><div class="panels" aria-live="polite">' + "".join(panels) + '</div></section>')


def render_brief(title, summary, *, kind="", project="", views=None, sections=None,
                 recommendation="", question="", language="zh-CN"):
    """Sections map headings to Markdown. Views map labels to (step labels, Markdown)."""
    ui = EN if language.lower().split("-")[0] == "en" else ZH
    side = []
    if recommendation:
        side.append(f'<section><h2>{ui["ADVICE"]}</h2>' + _body(recommendation) + '</section>')
    if question:
        hint = ui["REPLY"]
        if views and len(views) > 1:
            hint += ui["VIEWONLY"]
        side.append(f'<section class="question"><h2>{ui["DECISION"]}</h2>' + _body(question)
                    + f'<p class="hint">{hint}</p></section>')
    body = "".join(f'<section class="chapter"><h2>{_text(heading)}</h2>{_body(text)}</section>'
                   for heading, text in (sections or {}).items())
    return page("brief", styles=["shared/markdown.css", "brief/brief.css"], scripts=["brief/brief.js"],
                TITLE=_text(title), SUMMARY=_body(summary), KIND=_text(kind or ui["DESCRIPTION"]),
                PROJECT=_text(project), DATE=date.today().isoformat(), PREVIEW=_preview(views, ui),
                SECTIONS=body, ASIDE='<aside>' + "".join(side) + '</aside>' if side else "", **ui)


def write_brief(title, summary, *, directory=None, **options) -> Path:
    """Always create a new private file. No project discovery or record updates."""
    html = render_brief(title, summary, **options)
    if directory is None:
        directory = tempfile.mkdtemp(prefix="loop-brief-")
    if not directory:
        raise ValueError("Use a nonempty directory for the private brief.")
    folder = direct_destination(Path(directory).expanduser().absolute())
    if not folder.is_dir():
        raise ValueError("Use an existing, trusted directory for the private brief.")
    fd, name = tempfile.mkstemp(dir=folder, prefix="loop-", suffix=".html")
    with os.fdopen(fd, "wb") as file:
        file.write(html.encode("utf-8"))
    return Path(name)
