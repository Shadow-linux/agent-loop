"""Short plain-text summaries for the offline board's allowlisted fields."""
import re


_SENSITIVE = re.compile(
    r"(?i)(?:\b(?:[\w-]{0,48}(?:secret|token|password|api[_ -]?key|credential|host|env|command|url)s?|"
    r"access key|test account|ssh|curl|bearer|npm|pnpm|pytest)\b|"
    r"^(?:git|export|python3?|bash|sh|docker|make|sudo)\s|"
    r"(?:\b\w{1,64}_\w{1,64}|passphrase|secret key)\s*[:：=]|"
    r"(?:密码|令牌|密钥|主机|命令|环境变量|environment|access|evidence|confirmed by|"
    r"guidance language|user(?:name)?|auth|account|server|path)\s*[:：=]|"
    r"://|/Users/|/home/|\b[A-Z_]\w*=\S|\$[({A-Z_])"
)
_BULLET = re.compile(r"^(?:[-*+]|\d+[.)])\s+")


def summary_line(line):
    line = _BULLET.sub("", line.strip()).strip(" *`\t")
    if (not line.strip("-|:： ") or line.startswith(("|", "#", "<")) or line.endswith((":", "："))
            or " | " in line or line.casefold() in {"none", "n/a", "unknown", "tbd"} or _SENSITIVE.search(line)):
        return ""
    return line[:360]


def note_content(line):
    return _BULLET.sub("", line.strip())


def note_line(line):
    """Show the prose of a user-authored note, without making Markdown executable."""
    text = note_content(line)
    if not text or text.startswith(("#", "|", "<")):
        return ""
    text = re.sub(r"!?\[([^\[\]]+)\]\((?:[^()]|\([^()]*\))*\)", r"\1", text).replace("`", "")
    # Names of test runners are ordinary evidence in these purpose-written notes.
    if _SENSITIVE.search(re.sub(r"\b(?:pytest|npm|pnpm)\b", "", text)):
        # Do not let a redacted follow-up make open work look complete.
        if re.match(r"(?:下一步|Next)\s*[:：]\s*\S", text, re.I):
            return "下一步：有后续事项，请查看原始笔记。"
        return ""
    return text[:480]


def visible_markdown(text, *, skip_indented_examples=False):
    """Skip commented text and fenced examples when extracting note summaries."""
    shown, fence = [], None
    block_start = True
    for line in text.splitlines():
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{%d,}" % len(fence) + r"[ \t]*", line):
                fence = None
                block_start = True
        elif match := re.match(r" {0,3}(`{3,}|~{3,})", line):
            fence = match[1]
        elif skip_indented_examples and block_start and re.match(r" {4}| {0,3}\t", line):
            continue
        else:
            shown.append(line)
            block_start = not line.strip() or line.startswith("#")
    return re.sub(r"<!--.*?(?:-->|\Z)", "", "\n".join(shown), flags=re.S)
