"""Assemble the trusted local assets shared by the board and standalone briefs."""
import base64
import hashlib
from pathlib import Path
import re

TEMPLATES = Path(__file__).resolve().parents[1] / "templates"


def page(name, *, styles, scripts, **content):
    """Substitute once. Callers encode content for its specific HTML context."""
    def read(path):
        return (TEMPLATES / path).read_text(encoding="utf-8")

    def bundle(paths):
        return "\n".join(read(path) for path in paths)

    style = bundle(["shared/base.css", *styles])
    script = bundle(["dashboard/marked.umd.js", "shared/markdown.js", *scripts])
    content.update(BRAND=read("shared/brand.html").rstrip(), CSS=style, JS=script,
                   HASH=base64.b64encode(hashlib.sha256(script.encode()).digest()).decode())
    return re.sub(r"@@([A-Z]+)@@", lambda m: content[m[1]], read(name + "/index.html"))
