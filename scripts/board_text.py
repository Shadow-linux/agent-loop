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
