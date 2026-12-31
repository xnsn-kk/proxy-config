import unittest

from check_surge import PROFILE, SOURCES, check_profile
from test_region_filters import NOTICE_NODES, PREMIUM_NODES, REGIONAL_NODES, UNRELATED_NODES


class SurgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = PROFILE.read_text(encoding="utf-8")
        cls.groups, cls.filters, _ = check_profile(cls.text)

    def candidates(self, node):
        matched = set()
        for group, parent in SOURCES.items():
            if (not parent or parent in matched) and self.filters[group].search(node):
                matched.add(group)
        return matched

    def test_region_and_tier(self):
        for region, nodes in REGIONAL_NODES.items():
            expected = {"通用"}
            if region in {"美国", "香港"}:
                expected.add(region + "节点")
            for node in nodes:
                self.assertEqual(self.candidates(node), expected, node)
            if region in {"美国", "香港"}:
                expected.add(region + "高级")
            self.assertEqual(self.candidates(PREMIUM_NODES[region]), expected)
        self.assertEqual(self.candidates("US01 Premium"), {"通用", "美国节点", "美国高级"})
        self.assertEqual(self.candidates("香港 高級"), {"通用", "香港节点", "香港高级"})
        self.assertEqual(self.candidates("HK-SVIP01"), {"通用", "香港节点"})
        for node in UNRELATED_NODES:
            self.assertEqual(self.candidates(node), {"通用"}, node)

    def test_notices_are_never_candidates(self):
        for node in (*NOTICE_NODES, "US VIP 10GB / 100GB", "香港高级 用量 20G",
                     "US VIP Expires 2099", "HK 套餐流量", "美国 VIP 流量重置"):
            self.assertFalse(self.candidates(node), node)
        for group in SOURCES:
            self.assertEqual(self.groups[group][0], "REJECT")

    def test_reject_bad_profiles(self):
        for old, new in (
            ("Muse = select, 美国节点", "Muse = select, 香港节点"),
            ("Netflix = select, 香港节点", "Netflix = select, 美国节点"),
            ("include-other-group=美国节点", "include-other-group=美国高级"),
            ("DOMAIN-SUFFIX,muse.ai,Muse", "DOMAIN-SUFFIX,meta.com,Muse"),
            ("[Proxy]", "[Proxy]\n#!include private.dconf"),
            ("[Proxy]", "[Proxy]\nLocal = direct"),
            ("non_ip/domestic.conf", "non_ip/unknown.conf"),
            ("GEOIP,CN,DIRECT", "FINAL,DIRECT"),
            ("FINAL,通用", "FINAL,DIRECT"),
            ("DOMAIN-SUFFIX,x.com,社交", "DOMAIN-SUFFIX,x.com,Unknown"),
        ):
            with self.subTest(change=old), self.assertRaises(ValueError):
                check_profile(self.text.replace(old, new))
