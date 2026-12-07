import unittest
from contextlib import redirect_stderr, redirect_stdout
from email.message import Message
from io import BytesIO, StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request

from check_config import (
    DEFAULT_CONFIG,
    OWN_RAW_MAIN,
    OWN_RAW_REPO,
    UPDATE_URL,
    PublicHttpsRedirect,
    check_remote,
    fetch_rule_set,
    read_assignments,
    read_own_rules,
    report_remote,
    split_sections,
    validate_config,
    validate_remote_body,
)

PUBLIC_RULES = "https://rules.example.org/test.list"


def profile(groups="Primary = select,PROXY", rules="FINAL,Primary"):
    return f"""[General]
update-url = {UPDATE_URL}
dns-server = https://dns.example.org/dns-query,192.0.2.1
[Proxy Group]
{groups}
[Rule]
{rules}
"""


class ConfigurationTests(unittest.TestCase):
    def test_public_profile_proxies_doh_for_primary_and_fallback(self):
        sections = split_sections(DEFAULT_CONFIG.read_text(encoding="utf-8-sig"))
        general = read_assignments(sections["General"])
        for key in ("dns-server", "fallback-dns-server"):
            for value in general[key][1].split(","):
                endpoint = urlsplit(value.strip())
                with self.subTest(key=key, value=value):
                    self.assertEqual(endpoint.scheme, "https")
                    self.assertIsNotNone(endpoint.hostname)
                    self.assertEqual(endpoint.fragment, "proxy")

    def test_public_profile_uses_direct_doh_for_direct_domains(self):
        sections = split_sections(DEFAULT_CONFIG.read_text(encoding="utf-8-sig"))
        general = read_assignments(sections["General"])
        self.assertEqual(general["direct-dns-server"][1], "https://dns.alidns.com/dns-query")
        self.assertEqual(general["dns-direct-system"][1], "false")

    def test_direct_dns_server_endpoint_format(self):
        config = profile().replace("[Proxy Group]", "direct-dns-server = {endpoint}\n[Proxy Group]")
        validate_config(config.format(endpoint="https://dns.example.org/dns-query"))
        with self.assertRaisesRegex(ValueError, "DNS 端点格式无效"):
            validate_config(config.format(endpoint="https://"))

    def test_local_subscription_labels_and_explicit_group_references(self):
        groups = (
            "Primary = select,Backup,PROXY,select=1\n"
            "Backup = select,Public subscription label,use=true,policy-regex-filter=(?i)US"
        )
        rules = f"RULE-SET,{PUBLIC_RULES},Primary\nFINAL,Primary"
        group_count, rule_count, remotes = validate_config(profile(groups, rules))
        self.assertEqual((group_count, rule_count), (2, 2))
        self.assertEqual([item[2] for item in remotes], [PUBLIC_RULES])

    def test_unresolved_single_line_diagnostics(self):
        cases = [
            (profile("Primary = select,primary"), "未定义的策略组"),
            (profile(rules="FINAL,primary"), "未定义的目标策略"),
            (profile("Primary = select,Backup\nBackup = select,Primary"), "循环引用"),
            (profile("Primary = select,PROXY,select=1"), "索引超出"),
            (
                profile("Primary = select,PROXY,DIRECT,select=0,policy-select-name=DIRECT"),
                "索引与默认名称指向不同成员",
            ),
            (profile(rules="FINAL,Primary\nDOMAIN,example.org,DIRECT"), "FINAL 规则结束"),
            (profile().replace(UPDATE_URL, PUBLIC_RULES), "约定的配置文件"),
        ]
        for text, diagnostic in cases:
            with self.subTest(diagnostic=diagnostic):
                with self.assertRaisesRegex(ValueError, diagnostic):
                    validate_config(text)

    def test_url_rewrite_302(self):
        config = profile() + "[URL Rewrite]\n"
        rewrite = r"^http://example\.org(/.*)$ https://example.com$1 302"
        validate_config(config + rewrite)
        with self.assertRaisesRegex(ValueError, "捕获组无效"):
            validate_config(config + rewrite.replace("$1", "$2"))

    def test_required_and_duplicate_sections(self):
        for text, diagnostic in [
            (profile().replace("[General]", "[Unknown]"), "区段无效"),
            (profile() + "[Rule]\n", "重复定义区段"),
            (profile().replace("[Rule]\nFINAL,Primary\n", ""), "缺少 \\[Rule\\]"),
        ]:
            with self.subTest(diagnostic=diagnostic):
                with self.assertRaisesRegex(ValueError, diagnostic):
                    validate_config(text)

    def test_regex_and_named_default_with_synthetic_nodes(self):
        groups = r"Primary = select,policy-regex-filter=(?i)(?<![A-Za-z])US(?![A-Za-z])"
        validate_config(profile(groups + ",policy-select-name=VIP US-01"))
        with self.assertRaisesRegex(ValueError, "默认名称不在成员中或不符合筛选条件"):
            validate_config(profile(groups + ",policy-select-name=VIP Australia-01"))
        with self.assertRaisesRegex(ValueError, "节点筛选正则无法解析"):
            validate_config(profile("Primary = select,policy-regex-filter=("))

    def test_sensitive_values_in_active_lines_and_comments_are_redacted(self):
        cases = [
            "[Host]\nexample.org = https://user:synthetic-value@dns.example.org/path",
            "# https://example.org/sub?x=1&access_token=synthetic-value",
            "# subscription-url = https://example.org/sub/synthetic-value",
            "# vless://synthetic-value@example.org:443",
            "# client-secret = synthetic-value",
            "# -----BEGIN OPENSSH PRIVATE KEY-----\n# synthetic-value",
        ]
        for fragment in cases:
            with self.subTest(line_count=len(fragment.splitlines())):
                with self.assertRaisesRegex(ValueError, "第 [0-9]+ 行发现疑似凭据") as error:
                    validate_config(profile() + fragment)
                self.assertNotIn("synthetic-value", str(error.exception))

    def test_duplicate_domain_matcher_with_equal_or_different_actions(self):
        for target, diagnostic in [
            ("Primary", "重复规则"),
            ("DIRECT", "重复匹配条件指向不同策略"),
        ]:
            with self.subTest(target=target):
                rules = f"DOMAIN,Example.org.,Primary\nDOMAIN,example.org,{target}\nFINAL,Primary"
                with self.assertRaisesRegex(ValueError, diagnostic):
                    validate_config(profile(rules=rules))


class OwnRuleTests(unittest.TestCase):
    path = "rules/overrides/Test.list"
    url = OWN_RAW_MAIN + path

    def check_body(self, body, url=None):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / self.path
            path.parent.mkdir(parents=True)
            if body is not None:
                path.write_text(body, encoding="utf-8")
            return read_own_rules([(8, "RULE-SET", url or self.url)], root)

    def test_own_list_path_content_and_duplicates(self):
        body = "DOMAIN,example.org\n"
        self.assertEqual(self.check_body(body), {self.url: body})
        cases = (
            (None, self.url, "文件不存在"),
            ("# comment only", self.url, "没有有效正文"),
            ("example.org", self.url, "格式不符"),
            (body + "DOMAIN,Example.org.\n", self.url, "重复匹配条件"),
            ("# token=synthetic-value\n" + body, self.url, "疑似凭据"),
            (body, OWN_RAW_REPO + "test/" + self.path, "应指向 main"),
            (body, OWN_RAW_MAIN + "../Test.list", "应指向 main"),
        )
        for content, url, diagnostic in cases:
            with self.subTest(diagnostic=diagnostic), self.assertRaisesRegex(ValueError, diagnostic):
                self.check_body(content, url)

    @patch("check_config.fetch_rule_set")
    def test_prepublication_ref_does_not_change_production_url(self, fetch):
        body = "DOMAIN,example.org\n"
        ref = "a" * 40
        remote = (8, "RULE-SET", self.url)
        self.assertEqual(check_remote(remote, {self.url: body}, "worktree")[0], 0)
        fetch.assert_not_called()
        fetch.return_value = body
        self.assertEqual(check_remote(remote, {self.url: body}, ref)[0], 0)
        fetch.assert_called_once_with(OWN_RAW_REPO + ref + "/" + self.path)
        fetch.return_value = "DOMAIN,other.example.org\n"
        self.assertEqual(check_remote(remote, {self.url: body})[0], 1)
        fetch.assert_called_with(self.url)


class ProductionPolicyTests(unittest.TestCase):
    def test_requested_manual_defaults(self):
        profile = DEFAULT_CONFIG.read_text(encoding="utf-8")
        groups = read_assignments(split_sections(profile)["Proxy Group"])
        expected = {
            "Netflix": "美国节点",
            "Disney": "美国节点",
            "HBO": "美国节点",
            "Bahamut": "美国节点",
            "YouTube": "日本节点",
            "Gemini": "日本高级",
            "Claude": "美国高级",
            "Muse": "美国高级",
            "Grok": "美国高级",
        }
        for service, target in expected.items():
            with self.subTest(service=service):
                mode, *choices, index, name = groups[service][1].split(",")
                self.assertEqual(mode, "select")
                self.assertEqual(choices[int(index.split("=", 1)[1])], target)
                self.assertEqual(name, "policy-select-name=" + target)

    def test_service_and_domestic_precedence(self):
        profile = DEFAULT_CONFIG.read_text(encoding="utf-8")
        rules = [line for _, line in split_sections(profile)["Rule"]]
        for first, later in (
            ("/custom/Gemini.list,Gemini", "/Google/Google.list,Google"),
            ("/custom/Grok.list,Grok", "/Twitter/Twitter.list,Twitter"),
            ("/overrides/MicrosoftCN.list,DIRECT", "/Microsoft/Microsoft.list,Microsoft"),
            ("/overrides/Steam.list,DIRECT", "/Steam/Steam.list,Steam"),
            ("/Lan/Lan.list,DIRECT", "/ChinaMax/ChinaMax_Domain.list,DIRECT"),
            ("/ChinaMax/ChinaMax_Domain.list,DIRECT", "GEOIP,CN,DIRECT"),
            ("GEOIP,CN,DIRECT", "/Download/Download.list,Download"),
        ):
            with self.subTest(first=first, later=later):
                self.assertLess(
                    next(i for i, line in enumerate(rules) if line.endswith(first)),
                    next(i for i, line in enumerate(rules) if line.endswith(later)),
                )
        self.assertNotIn("Muse", [rule.rsplit(",", 1)[1] for rule in rules])


class RemoteRuleTests(unittest.TestCase):
    def test_typed_and_domain_lists(self):
        typed = "# header\nDOMAIN-SUFFIX,example.org\nIP-CIDR,192.0.2.0/24,no-resolve"
        domains = "# header\n.example.org\nwww.example.net"
        self.assertEqual(validate_remote_body("RULE-SET", typed), 2)
        self.assertEqual(validate_remote_body("DOMAIN-SET", domains), 2)
        for kind, invalid in [
            ("RULE-SET", domains),
            ("DOMAIN-SET", typed),
            ("DOMAIN-SET", "# comments only"),
            ("RULE-SET", "<!doctype html>\n<html>error</html>"),
            ("RULE-SET", "IP-CIDR,example.org,no-resolve"),
        ]:
            with self.subTest(kind=kind, invalid=invalid):
                with self.assertRaises(ValueError):
                    validate_remote_body(kind, invalid)

    def test_public_https_redirects_only(self):
        handler = PublicHttpsRedirect()
        request = Request(PUBLIC_RULES)
        mirror = "https://mirror.example.org/test.list"
        result = handler.redirect_request(request, None, 301, "", {}, mirror)
        self.assertEqual(result.full_url, mirror)
        for invalid in [
            "http://mirror.example.org/test.list",
            "https://127.0.0.1/test.list",
            "https://mirror.example.org/test.list?token=sample",
        ]:
            with self.subTest(target=invalid):
                with self.assertRaises(ValueError):
                    handler.redirect_request(request, None, 302, "", {}, invalid)

    @patch("check_config.time.sleep")
    @patch("check_config.build_opener")
    def test_transient_http_retry_then_success(self, build_opener, sleep):
        body = b"DOMAIN,example.org\n"
        response = BytesIO(body)
        response.status = 200
        response.headers = Message()
        response.headers["Content-Type"] = "text/plain"
        opener = build_opener.return_value
        opener.open.side_effect = [
            HTTPError(PUBLIC_RULES, 503, "unavailable", Message(), BytesIO()),
            response,
        ]
        self.assertEqual(fetch_rule_set(PUBLIC_RULES), body.decode("utf-8"))
        self.assertEqual(opener.open.call_count, 2)
        sleep.assert_called_once()

    @patch("check_config.time.sleep")
    @patch("check_config.build_opener")
    def test_failure_and_unconfirmed_results(self, build_opener, sleep):
        opener = build_opener.return_value
        for code, expected_status, attempts in [(404, 1, 1), (410, 1, 1), (403, 2, 1), (503, 2, 2)]:
            with self.subTest(code=code):
                opener.reset_mock()
                sleep.reset_mock()
                opener.open.side_effect = [
                    HTTPError(PUBLIC_RULES, code, "sample", Message(), BytesIO())
                    for _ in range(attempts)
                ]
                status, description = check_remote((7, "RULE-SET", PUBLIC_RULES))
                self.assertEqual(status, expected_status)
                self.assertIn(f"HTTP {code}", description)
                self.assertNotIn(PUBLIC_RULES, description)
                self.assertEqual(opener.open.call_count, attempts)
                self.assertEqual(sleep.call_count, attempts - 1)

        opener.reset_mock()
        opener.open.side_effect = TimeoutError
        self.assertEqual(check_remote((7, "RULE-SET", PUBLIC_RULES))[0], 2)
        self.assertEqual(opener.open.call_count, 2)

    @patch("check_config.fetch_rule_set", return_value="<!doctype html>")
    def test_unusable_body_fails_even_when_download_succeeds(self, _fetch):
        self.assertEqual(check_remote((7, "RULE-SET", PUBLIC_RULES))[0], 1)

    @patch("check_config.check_remote")
    def test_aggregate_exit_codes(self, remote_check):
        remotes = [(n, "RULE-SET", PUBLIC_RULES) for n in range(3)]
        for statuses, expected_code in [([0, 0, 0], 0), ([0, 2, 2], 2), ([0, 2, 1], 1)]:
            with self.subTest(statuses=statuses), redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                remote_check.side_effect = [(status, "sample") for status in statuses]
                self.assertEqual(report_remote(remotes), expected_code)


if __name__ == "__main__":
    unittest.main()
