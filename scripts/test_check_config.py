import unittest
from email.message import Message
from io import BytesIO
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request

from check_config import (
    UPDATE_URL,
    PublicHttpsRedirect,
    fetch_rule_set,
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
            (profile(rules="FINAL,Primary\nDOMAIN,example.org,DIRECT"), "FINAL 规则结束"),
            (profile().replace(UPDATE_URL, PUBLIC_RULES), "约定的配置文件"),
        ]
        for text, diagnostic in cases:
            with self.subTest(diagnostic=diagnostic):
                with self.assertRaisesRegex(ValueError, diagnostic):
                    validate_config(text)

    def test_duplicate_domain_matcher_with_equal_or_different_actions(self):
        for target, diagnostic in [
            ("Primary", "重复规则"),
            ("DIRECT", "重复匹配条件指向不同策略"),
        ]:
            with self.subTest(target=target):
                rules = f"DOMAIN,Example.org.,Primary\nDOMAIN,example.org,{target}\nFINAL,Primary"
                with self.assertRaisesRegex(ValueError, diagnostic):
                    validate_config(profile(rules=rules))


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


if __name__ == "__main__":
    unittest.main()
