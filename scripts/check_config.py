"""Check the public Shadowrocket profile and, optionally, its remote rule sets."""

import argparse
import ipaddress
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

PROFILE = "xnsn 的 Shadowrocket配置.conf"
REPO_ROOT = Path(__file__).resolve().parents[1]
OWN_RAW_REPO = "https://raw.githubusercontent.com/xnsn-kk/proxy-config/"
OWN_RAW_MAIN = OWN_RAW_REPO + "refs/heads/main/"
UPDATE_URL = OWN_RAW_MAIN + quote(PROFILE)
DEFAULT_CONFIG = REPO_ROOT / PROFILE
OWN_RULE_PATH = re.compile(r"rules/(?:overrides|custom|managed)/[A-Za-z0-9][A-Za-z0-9_-]*\.list")
SECTIONS = {"General", "Proxy", "Proxy Group", "Rule", "Host", "URL Rewrite"}
REQUIRED_SECTIONS = {"General", "Proxy Group", "Rule"}
BUILTINS = {
    "DIRECT", "PROXY", "REJECT", "REJECT-DICT", "REJECT-ARRAY", "REJECT-200",
    "REJECT-IMG", "REJECT-TINYGIF", "REJECT-DROP", "REJECT-NO-DROP",
}
GROUP_TYPES = {"select", "url-test", "fallback", "load-balance", "random"}
BOOLEAN_OPTIONS = {"use", "hidden"}
NUMERIC_OPTIONS = {"select", "interval", "timeout", "tolerance"}
REMOTE_TYPES = {"RULE-SET", "DOMAIN-SET"}
IP_TYPES = {"IP-CIDR", "IP-CIDR6", "IP-ASN", "GEOIP"}
DOMAIN_TYPES = {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "DOMAIN-WILDCARD"}
TYPED_RULES = DOMAIN_TYPES | IP_TYPES | {"USER-AGENT", "URL-REGEX", "DST-PORT", "PROTOCOL"}
BOOLEAN_SETTINGS = {
    "bypass-system", "ipv6", "prefer-ipv6", "dns-direct-system",
    "icmp-auto-reply", "always-reject-url-rewrite", "private-ip-answer",
    "dns-direct-fallback-proxy",
}
KEY = re.compile(r"[A-Za-z][A-Za-z0-9_-]*")
DOMAIN = re.compile(r"[A-Za-z0-9_](?:[A-Za-z0-9_.-]*[A-Za-z0-9_])?")
SENSITIVE = re.compile(
    r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----"
    r"|\b(?:ss|ssr|vmess|vless|trojan|hysteria2?|hy2|tuic)://[^\s,]+"
    r"|\bhttps?://[^\s/?,#]+@[^\s/?,#]+"
    r"|(?:^|[\s,?&;#])(?:password|passwd|(?:access[-_])?token|subscription[-_]?url|"
    r"api[-_]?key|client[-_]?secret|private[-_]?key|auth[-_]?key)\s*=\s*[^\s,&#;]+",
    re.IGNORECASE,
)
MAX_REMOTE_BYTES = 10 * 1024 * 1024
RETRYABLE_HTTP = {408, 425, 429, 500, 502, 503, 504}
MISSING_HTTP = {404, 410}


class RemoteUnconfirmed(Exception):
    """The response or connection did not establish whether the list works."""


def active_lines(text):
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if line and not line.startswith(("#", ";", "//")):
            yield number, line


def split_sections(text):
    sections = {}
    current = None
    for number, line in active_lines(text):
        if line.startswith("["):
            current = line[1:-1]
            if not line.endswith("]") or current not in SECTIONS:
                raise ValueError(f"第 {number} 行区段无效或未纳入公开配置检查")
            if current in sections:
                raise ValueError(f"第 {number} 行重复定义区段 [{current}]")
            sections[current] = []
        elif current is None:
            raise ValueError(f"第 {number} 行缺少区段")
        else:
            sections[current].append((number, line))
    for section in sorted(REQUIRED_SECTIONS - sections.keys()):
        raise ValueError(f"缺少 [{section}] 区段")
    return sections


def read_assignments(rows):
    assignments = {}
    for number, line in rows:
        key, delimiter, value = (item.strip() for item in line.partition("="))
        if not delimiter or not key:
            raise ValueError(f"第 {number} 行应使用「名称 = 值」格式")
        if key in assignments:
            raise ValueError(f"第 {number} 行重复定义，首次出现在第 {assignments[key][0]} 行")
        assignments[key] = (number, value)
    return assignments


def https_rule_url(value):
    try:
        uri = urlsplit(value)
        host = uri.hostname or ""
        valid = (
            uri.scheme == "https" and "." in host and DOMAIN.fullmatch(host)
            and not host.endswith((".local", ".internal", ".localhost"))
            and not uri.username and not uri.password and "@" not in uri.netloc
            and uri.port in (None, 443) and uri.path not in ("", "/")
            and not any(char.isspace() or char in "?#\\" for char in value)
        )
        if valid:
            try:
                ipaddress.ip_address(host)
            except ValueError:
                return True
    except ValueError:
        pass
    return False


def valid_dns(value):
    if value == "system":
        return True
    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        pass
    try:
        uri = urlsplit(value if "://" in value else f"//{value}")
        return bool(
            uri.hostname and uri.scheme in ("", "https", "h3", "quic", "tls", "tcp")
            and not uri.username and not uri.password and "@" not in uri.netloc
            and not uri.query and not any(char.isspace() for char in value)
            and (uri.scheme or uri.port)
            and (uri.port is None or uri.port > 0)
        )
    except ValueError:
        return False


def validate_general(rows):
    for key, (number, value) in rows.items():
        if not KEY.fullmatch(key):
            raise ValueError(f"第 {number} 行通用参数名称无效")
        if key in BOOLEAN_SETTINGS and value not in {"true", "false"}:
            raise ValueError(f"第 {number} 行通用布尔参数无效")
        if key in {"dns-server", "direct-dns-server", "fallback-dns-server", "hijack-dns"} and value:
            if not all(valid_dns(item.strip()) for item in value.split(",")):
                raise ValueError(f"第 {number} 行 DNS 端点格式无效")
        if key == "include" and value:
            raise ValueError(f"第 {number} 行引用了未纳入检查的配置")
    if rows.get("update-url", (None, None))[1] != UPDATE_URL:
        raise ValueError("update-url 应指向 main 上约定的配置文件")


def validate_groups(groups):
    edges = {}
    for name, (number, spec) in groups.items():
        kind, *tokens = (token.strip() for token in spec.split(","))
        if name in BUILTINS or kind not in GROUP_TYPES or "" in tokens:
            raise ValueError(f"第 {number} 行策略组名称、类型或分隔符无效")

        members = []
        options = {}
        for token in tokens:
            key, equal, value = (item.strip() for item in token.partition("="))
            if equal:
                if not KEY.fullmatch(key) or not value or key in options:
                    raise ValueError(f"第 {number} 行策略组参数无效或重复")
                options[key] = value
            elif "://" in token:
                raise ValueError(f"第 {number} 行策略组成员应使用名称")
            else:
                members.append(token)

        if not members and "policy-regex-filter" not in options:
            raise ValueError(f"第 {number} 行策略组没有成员或筛选条件")
        for key in BOOLEAN_OPTIONS & options.keys():
            if options[key] not in {"true", "false", "0", "1"}:
                raise ValueError(f"第 {number} 行策略组布尔参数无效")
        for key in NUMERIC_OPTIONS & options.keys():
            if not re.fullmatch(r"[0-9]+", options[key]):
                raise ValueError(f"第 {number} 行策略组数值参数无效")

        subscription_mode = options.get("use") in {"true", "1"}
        pattern = None
        if "policy-regex-filter" in options:
            try:
                pattern = re.compile(options["policy-regex-filter"])
            except re.error:
                raise ValueError(f"第 {number} 行节点筛选正则无法解析") from None
        for member in members:
            if member not in groups and member not in BUILTINS and not subscription_mode:
                raise ValueError(f"第 {number} 行引用了未定义的策略组，请核对拼写和大小写")
        if "select" in options and members and not subscription_mode and pattern is None:
            if int(options["select"]) >= len(members):
                raise ValueError(f"第 {number} 行 select 索引超出显式成员范围")
        if "policy-select-name" in options:
            default = options["policy-select-name"]
            if not subscription_mode and default not in members:
                if pattern is None or not pattern.search(default):
                    raise ValueError(f"第 {number} 行默认名称不在成员中或不符合筛选条件")
            if kind == "select" and "select" in options and not subscription_mode and pattern is None:
                if members[int(options["select"])] != default:
                    raise ValueError(f"第 {number} 行 select 索引与默认名称指向不同成员")
        edges[name] = [member for member in members if member in groups]

    visiting = set()
    visited = set()

    def visit(name):
        if name in visiting:
            raise ValueError(f"第 {groups[name][0]} 行涉及策略组循环引用")
        if name not in visited:
            visiting.add(name)
            for member in edges[name]:
                visit(member)
            visiting.remove(name)
            visited.add(name)

    for name in groups:
        visit(name)


def rule_matcher(kind, value):
    """Validate and normalize the matcher for duplicate detection."""
    if kind in {"DOMAIN", "DOMAIN-SUFFIX"}:
        domain = value.rstrip(".")
        if not DOMAIN.fullmatch(domain) or ".." in domain:
            raise ValueError("域名匹配值无效")
        return domain.lower()
    if kind in {"IP-CIDR", "IP-CIDR6"}:
        if "/" not in value:
            raise ValueError("CIDR 缺少前缀长度")
        try:
            network = ipaddress.ip_network(value, strict=False)
        except ValueError:
            raise ValueError("CIDR 无效") from None
        if kind == "IP-CIDR6" and network.version != 6:
            raise ValueError("IP-CIDR6 应使用 IPv6 地址")
        return str(network)
    if kind == "IP-ASN" and not re.fullmatch(r"[0-9]+", value):
        raise ValueError("ASN 应为数字")
    if kind == "GEOIP":
        if not re.fullmatch(r"[A-Za-z]{2}|LAN", value, re.IGNORECASE):
            raise ValueError("GEOIP 应使用地区代码或 LAN")
        return value.upper()
    if kind in {"DOMAIN-KEYWORD", "DOMAIN-WILDCARD"}:
        if any(char.isspace() for char in value):
            raise ValueError("域名匹配值包含空白字符")
        return value.lower()
    if kind in REMOTE_TYPES and not https_rule_url(value):
        raise ValueError("远程规则应使用不带查询参数或凭据的公开 HTTPS 地址")
    return value


def validate_rules(rows, groups):
    seen = {}
    remotes = []
    for number, line in rows:
        kind, *fields = (field.strip() for field in line.split(","))
        try:
            if kind == "FINAL":
                if len(fields) != 1:
                    raise ValueError("FINAL 应只有一个目标策略")
                matcher, target, flags = "", fields[0], []
            elif kind in TYPED_RULES | REMOTE_TYPES:
                if len(fields) not in (2, 3) or "" in fields:
                    raise ValueError("规则应包含匹配值、策略及可选的 no-resolve")
                value, target, *flags = fields
                if flags and (kind not in IP_TYPES | {"RULE-SET"} or flags != ["no-resolve"]):
                    raise ValueError("无效或不适用的规则修饰符")
                matcher = rule_matcher(kind, value)
            else:
                raise ValueError("规则类型无效或未纳入检查")
            if target not in groups and target not in BUILTINS:
                raise ValueError("引用了未定义的目标策略，请核对拼写和大小写")
            key = (kind, matcher, tuple(flags))
            if key in seen:
                first, first_target = seen[key]
                detail = "重复规则" if first_target == target else "重复匹配条件指向不同策略"
                raise ValueError(f"{detail}，首次出现在第 {first} 行")
            seen[key] = (number, target)
            if kind in REMOTE_TYPES:
                remotes.append((number, kind, matcher))
        except ValueError as exc:
            raise ValueError(f"第 {number} 行 {exc}") from None
    if not rows or rows[-1][1].partition(",")[0].strip() != "FINAL":
        raise ValueError("[Rule] 应以一条 FINAL 规则结束")
    return remotes


def validate_public_text(text):
    for number, raw in enumerate(text.splitlines(), 1):
        if SENSITIVE.search(raw):
            raise ValueError(f"第 {number} 行发现疑似凭据或节点链接，请在设备本地核对")


def validate_config(text):
    validate_public_text(text)
    sections = split_sections(text)
    validate_general(read_assignments(sections["General"]))
    if sections.get("Proxy"):
        raise ValueError("公开配置的 [Proxy] 应保持为空，节点由设备本地管理")
    if any(not value for _, value in read_assignments(sections.get("Host", [])).values()):
        raise ValueError("[Host] 映射值不能为空")
    for number, line in sections.get("URL Rewrite", []):
        fields = line.split()
        if len(fields) != 3 or fields[2] != "302":
            raise ValueError(f"第 {number} 行应使用三字段的 302 重写格式")
        pattern, target, _ = fields
        try:
            regex = re.compile(pattern)
        except re.error:
            raise ValueError(f"第 {number} 行重写正则无法解析") from None
        if not re.fullmatch(r"https?://[^\s/]+[^\s]*", target) or any(
            int(group) > regex.groups for group in re.findall(r"\$(\d+)", target)
        ):
            raise ValueError(f"第 {number} 行重写目标或捕获组无效")
    groups = read_assignments(sections["Proxy Group"])
    validate_groups(groups)
    rules = sections["Rule"]
    return len(groups), len(rules), validate_rules(rules, groups)


def remote_matchers(kind, body):
    found = False
    for number, line in active_lines(body):
        try:
            if kind == "DOMAIN-SET":
                rule_type = "DOMAIN-SUFFIX" if line.startswith(".") else "DOMAIN"
                value = line.removeprefix(".")
                flags = []
            else:
                rule_type, *fields = (field.strip() for field in line.split(","))
                if rule_type not in TYPED_RULES or len(fields) not in (1, 2) or "" in fields:
                    raise ValueError
                value, *flags = fields
                if flags and (rule_type not in IP_TYPES or flags != ["no-resolve"]):
                    raise ValueError
            matcher = rule_matcher(rule_type, value)
        except ValueError:
            raise ValueError(f"正文第 {number} 行与 {kind} 列表格式不符") from None
        found = True
        yield number, (rule_type, matcher, tuple(flags))
    if not found:
        raise ValueError("规则列表没有有效正文")


def validate_remote_body(kind, body):
    return sum(1 for _ in remote_matchers(kind, body))


def read_own_rules(remotes, root):
    bodies = {}
    seen = {}
    root = root.resolve()
    for number, kind, url in remotes:
        if not url.lower().startswith(OWN_RAW_REPO):
            continue
        relative = url.removeprefix(OWN_RAW_MAIN)
        if not OWN_RULE_PATH.fullmatch(relative):
            raise ValueError(f"配置第 {number} 行自有规则应指向 main 的 rules 子目录及 .list 文件")
        path = root / relative
        try:
            if path.resolve() != path:
                raise ValueError("自有规则路径不能使用符号链接")
            body = path.read_bytes().decode("utf-8-sig")
            validate_public_text(body)
            for line, matcher in remote_matchers(kind, body):
                if matcher in seen:
                    first_path, first_line = seen[matcher]
                    raise ValueError(f"正文第 {line} 行重复匹配条件，首次为 {first_path} 第 {first_line} 行")
                seen[matcher] = relative, line
        except (OSError, UnicodeError):
            raise ValueError(f"配置第 {number} 行自有规则文件不存在或无法按 UTF-8 读取 · {relative}") from None
        except ValueError as exc:
            raise ValueError(f"配置第 {number} 行自有规则 {relative} · {exc}") from None
        bodies[url] = body
    return bodies

class PublicHttpsRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not https_rule_url(newurl):
            raise ValueError("重定向目标不符合公开 HTTPS 规则地址格式")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch_rule_set(url):
    opener = build_opener(PublicHttpsRedirect)
    request = Request(url, headers={"User-Agent": "proxy-config-rule-check/1.0"})
    for attempt in range(2):
        try:
            with opener.open(request, timeout=12) as response:
                if response.status != 200:
                    raise ValueError(f"意外的 HTTP 状态 {response.status}")
                if response.headers.get_content_type() in {"text/html", "application/xhtml+xml"}:
                    raise ValueError("HTTP 200 返回了网页")
                body = response.read(MAX_REMOTE_BYTES + 1)
            if len(body) > MAX_REMOTE_BYTES:
                raise ValueError("规则正文超过 10 MiB")
            return body.decode("utf-8-sig")
        except HTTPError as exc:
            exc.close()
            if exc.code in MISSING_HTTP:
                raise ValueError(f"HTTP {exc.code}") from None
            if attempt or exc.code not in RETRYABLE_HTTP:
                raise RemoteUnconfirmed(f"HTTP {exc.code}，待复查来源或网络") from None
        except (URLError, OSError, HTTPException):
            if attempt:
                raise RemoteUnconfirmed("连接、读取或 TLS 校验失败，待复查网络") from None
        except UnicodeError:
            raise ValueError("规则正文不是 UTF-8") from None
        time.sleep(1)


def check_remote(remote, own_bodies=None, own_rules_ref=None):
    number, kind, url = remote
    label = f"配置第 {number} 行 {kind}"
    own_body = own_bodies.get(url) if own_bodies is not None else None
    try:
        if own_body is not None and own_rules_ref == "worktree":
            count = validate_remote_body(kind, own_body)
            return 0, f"{label} · {count} 条 · 本地候选"
        if own_body is not None and own_rules_ref:
            url = OWN_RAW_REPO + own_rules_ref + "/" + url.removeprefix(OWN_RAW_MAIN)
        body = fetch_rule_set(url)
        count = validate_remote_body(kind, body)
        if own_body is not None and body != own_body:
            raise ValueError("已发布的自有规则正文与当前检出版本不同")
    except RemoteUnconfirmed as exc:
        return 2, f"{label} · 未确认 · {exc}"
    except ValueError as exc:
        return 1, f"{label} · 失败 · {exc}"
    return 0, f"{label} · {count} 条 · HTTP 200"


def report_remote(remotes, own_bodies=None, own_rules_ref=None):
    check = partial(check_remote, own_bodies=own_bodies, own_rules_ref=own_rules_ref)
    with ThreadPoolExecutor(max_workers=6) as pool:
        outcomes = list(pool.map(check, remotes))
    for status, description in outcomes:
        print(description, file=sys.stderr if status else sys.stdout)
    failures = sum(status == 1 for status, _ in outcomes)
    unconfirmed = sum(status == 2 for status, _ in outcomes)
    successes = len(outcomes) - failures - unconfirmed
    print(f"远程检查 · {successes}/{len(outcomes)} 个列表通过，{failures} 个失败，{unconfirmed} 个未确认")
    if failures:
        return 1
    return 2 if unconfirmed else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--check-remote", action="store_true", help="GET 并验证远程列表正文")
    parser.add_argument(
        "--own-rules-ref", metavar="worktree|SHA",
        help="预发布检查时，用当前文件或指定的 40 位 Git 提交检查自有规则",
    )
    args = parser.parse_args()
    if args.own_rules_ref is not None:
        if not args.check_remote or (
            args.own_rules_ref != "worktree" and not re.fullmatch(r"[0-9a-f]{40}", args.own_rules_ref)
        ):
            parser.error("--own-rules-ref 需要 --check-remote，取值为 worktree 或 40 位小写 Git 提交 SHA")

    try:
        groups, rules, remotes = validate_config(args.config.read_text(encoding="utf-8-sig"))
        own_bodies = read_own_rules(remotes, REPO_ROOT)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"配置检查失败 · {exc}", file=sys.stderr)
        return 1
    print(f"静态检查通过 · {groups} 个策略组，{rules} 条规则，{len(remotes)} 个远程规则引用")
    return report_remote(remotes, own_bodies, args.own_rules_ref) if args.check_remote else 0


if __name__ == "__main__":
    sys.exit(main())
