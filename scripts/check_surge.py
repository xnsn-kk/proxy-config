"""Check the narrow Surge profile subset used here. Never load the device profile."""

import argparse
import re
from concurrent.futures import ThreadPoolExecutor

from check_config import (
    OWN_RAW_MAIN, REPO_ROOT, RemoteUnconfirmed, fetch_rule_set, read_assignments,
    read_own_rules, remote_matchers, rule_matcher, split_sections, validate_public_text,
)

PROFILE = REPO_ROOT / "surge/Surge.conf"
US = {"Gemini", "Claude", "Muse", "Grok"}
HK = {"Netflix", "Disney+", "HBO", "Bahamut", "YouTube"}
SOURCES = {"通用": None, "美国节点": "通用", "香港节点": "通用",
           "美国高级": "美国节点", "香港高级": "香港节点"}
SKK = "https://ruleset.skk.moe/List/"
REMOTE = {OWN_RAW_MAIN + f"rules/custom/{name}.list": name for name in ("Gemini", "Claude", "Grok")}
REMOTE.update({SKK + "non_ip/domestic.conf": "DIRECT",
               SKK + "non_ip/telegram.conf": "Telegram", SKK + "ip/telegram.conf": "Telegram"})


def check_groups(rows):
    # Only backward references are allowed, so cycles cannot be introduced.
    groups = {}
    filters = {}
    for name, (number, spec) in read_assignments(rows).items():
        kind, *members = [item.strip() for item in spec.split(",")]
        if kind != "select" or not members or name in {"REJECT", "DIRECT"}:
            raise ValueError(f"第 {number} 行应为手选组")
        if name in SOURCES:
            parent = SOURCES[name]
            source = f"include-other-group={parent}" if parent else "include-all-proxies=true"
            if (len(members) != 3 or members[:2] != ["REJECT", source]
                    or (parent and parent not in groups) or not members[2].startswith("policy-regex-filter=")):
                raise ValueError(f"第 {number} 行节点来源或空组保护有误")
            filters[name] = re.compile(members[2].split("=", 1)[1])
        else:
            default = "美国节点" if name in US else "香港节点" if name in HK else "通用"
            if (members[0] != default or len(set(members)) != len(members)
                    or not set(members) <= (groups.keys() | {"DIRECT"})):
                raise ValueError(f"第 {number} 行默认候选、重复或前向引用有误")
        groups[name] = members
    if not (US | HK | SOURCES.keys()) <= groups.keys():
        raise ValueError("缺少地区或偏好组")
    return groups, filters


def check_profile(text, online=False):
    validate_public_text(text)
    sections = split_sections(text)
    if (set(sections) != {"General", "Proxy", "Proxy Group", "Rule"} or sections["Proxy"]
            or re.search(r"(?m)^\s*#!", text)
            or [line for _, line in sections["General"]] != [
                "dns-server = system", "udp-policy-not-supported-behaviour = REJECT"]):
        raise ValueError("公开配置只能使用已审核的区段和设置，节点留在设备")
    groups, filters = check_groups(sections["Proxy Group"])
    rows = sections["Rule"]
    ordered = []
    remotes = []
    seen = set()
    used = set()
    if not rows or rows[-1][1] != "FINAL,通用":
        raise ValueError("缺少末尾通用策略")
    for number, line in rows[:-1]:
        kind, value, target, *flags = line.split(",")
        if target not in groups and target != "DIRECT":
            raise ValueError(f"第 {number} 行策略未定义")
        if kind == "RULE-SET" and value in REMOTE:
            expected = ["no-resolve"] if value == SKK + "ip/telegram.conf" else []
            if target != REMOTE[value] or flags != expected + ["update-interval=86400"]:
                raise ValueError(f"第 {number} 行引用策略或参数有误")
            remotes.append((number, kind, value))
        elif line not in {"RULE-SET,LAN,DIRECT,no-resolve", "GEOIP,CN,DIRECT"}:
            if kind not in {"DOMAIN", "DOMAIN-SUFFIX"} or flags:
                raise ValueError(f"第 {number} 行规则或来源未审核")
            value = rule_matcher(kind, value)
        if (kind, value) in seen:
            raise ValueError(f"第 {number} 行条件重复")
        seen.add((kind, value))
        ordered.append((kind, value, target))
        used.add(target)
    if (set(REMOTE) != {url for _, _, url in remotes} or groups.keys() - SOURCES.keys() - used
            or rows[0][1] != "RULE-SET,LAN,DIRECT,no-resolve"):
        raise ValueError("缺少引用、LAN 或存在闲置服务组")
    geo = ordered.index(("GEOIP", "CN", "DIRECT"))
    if not all((i > geo) == (target == "下载") for i, (_, _, target) in enumerate(ordered)):
        raise ValueError("国内 IP 应置于通用下载之前、具体服务之后")
    bodies = read_own_rules(remotes, REPO_ROOT)
    if online:
        with ThreadPoolExecutor(max_workers=4) as pool:
            for url, body in zip(REMOTE, pool.map(fetch_rule_set, REMOTE)):
                if url in bodies and bodies[url] != body:
                    raise ValueError(f"{url} 与检出版本不同")
                bodies[url] = body
    domains = []
    for kind, value, target in ordered:
        if value in REMOTE:
            if value not in bodies:
                continue
            entries = [entry for _, entry in remote_matchers(kind, bodies[value])]
            if online:
                print(f"HTTP 200 · {len(entries)} 条 · {value}")
            for rule, host, flags in entries:
                if value == SKK + "ip/telegram.conf":
                    if rule not in {"IP-CIDR", "IP-CIDR6"} or flags != ("no-resolve",):
                        raise ValueError("Telegram 网段格式变动")
                elif rule in {"DOMAIN", "DOMAIN-SUFFIX"}:
                    domains.append((rule, host, target))
                elif value != SKK + "non_ip/domestic.conf" or rule not in {"USER-AGENT", "DOMAIN-WILDCARD"}:
                    raise ValueError(f"{value} 出现未审核规则类型")
        elif kind in {"DOMAIN", "DOMAIN-SUFFIX"}:
            domains.append((kind, value, target))
    check_hosts(domains, online)
    return groups, filters, len(rows)


def check_hosts(domains, online):
    # First domain match only. No DNS, IP location, UA, or live device state.
    cases = {
        "Gemini": "gemini.google.com generativelanguage.googleapis.com",
        "Claude": "claude.ai api.anthropic.com", "Grok": "grok.x.com api.x.ai",
        "Muse": "muse.ai applink.muse.ai", "OpenAI": "chatgpt.com api.openai.com",
        "Netflix": "www.netflix.com a.nflxvideo.net", "Disney+": "disneyplus.com disney.api.edge.bamgrid.com",
        "HBO": "www.max.com play.hbomax.com", "Bahamut": "ani.gamer.com.tw gamer-cds.cdn.hinet.net",
        "YouTube": "youtubei.googleapis.com www.youtube.com r1.googlevideo.com",
        "Google": "accounts.google.com drive.google.com", "Microsoft": "login.microsoftonline.com",
        "Apple": "music.apple.com", "社交": "x.com instagram.com facebook.com",
        "其他 AI": "api.githubcopilot.com copilot.microsoft.com", "开发": "api.github.com registry.npmjs.org",
        "DIRECT": "alibaba.cdn.steampipe.steamcontent.com www.gov.cn www.alipay.com",
        "通用": "other.akamaized.net hulu.playback.edge.bamgrid.com notmuse.ai",
    }
    if online:
        cases["DIRECT"] += " swcdn.apple.com officecdn.microsoft.com www.bilibili.com"
        cases["Telegram"] = "api.telegram.org t.me"
    for target, hosts in cases.items():
        for host in hosts.split():
            found = next((group for kind, suffix, group in domains if host == suffix or
                          (kind == "DOMAIN-SUFFIX" and host.endswith("." + suffix))), "通用")
            if found != target:
                raise ValueError(f"{host} 预期 {target}，实际域名规则 {found}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-remote", action="store_true")
    args = parser.parse_args()
    try:
        groups, _, count = check_profile(PROFILE.read_text(encoding="utf-8"), args.check_remote)
    except (ValueError, RemoteUnconfirmed, re.error, OSError) as exc:
        raise SystemExit(f"Surge 检查未通过 · {exc}")
    print(f"Surge 检查通过 · {len(groups)} 组，{count} 条规则，{len(REMOTE)} 个远程引用")
