import re
import unittest

from check_config import DEFAULT_CONFIG, read_assignments, split_sections


REGIONAL_NODES = {
    "香港": ("HK-03", "hk03", "HKG01", "HongKong01", "Hong-Kong 02", "🇭🇰 03", "香港03"),
    "台湾": ("TW01", "TWN01", "Taiwan02", "Taipei-01", "台灣-01", "臺灣-01", "台湾01", "台北-01", "臺北-01", "🇹🇼03"),
    "新加坡": ("SG-03", "SGP01", "Singapore02", "新加坡01", "狮城01", "獅城01", "🇸🇬03", "SG01 流量优化"),
    "美国": ("US01", "USA", "USA-01", "UnitedStates01", "United_States-01", "美國01", "美国01", "🇺🇸03", "American-01"),
    "日本": ("JP01", "JPN01", "Japan02", "Tokyo-01", "東京01", "东京01", "日本01", "🇯🇵03", "JP-09 试用"),
}
PREMIUM_NODES = {
    "香港": "VIP HongKong01",
    "台湾": "臺北-01 高級",
    "新加坡": "Premium SGP01",
    "美国": "VIP US01",
    "日本": "Tokyo-01 高级",
}
NON_PREMIUM_NODES = {
    "香港": "HK-SVIP01",
    "台湾": "TW01 PremiumPlus",
}
NOTICE_NODES = (
    "香港｜VIP 剩余流量 50 GB",
    "臺灣｜高級 流量剩餘 50 GB",
    "🇸🇬 Premium 訂閱到期 2099-12-31",
    "VIP US-过期通知",
    "JP01 高级 到期時間 2099-12-31",
    "HK01 剩餘流量 5 GB",
    "SG01 套餐到期 2099-12-31",
    "Tokyo 01 到期：2099-12-31",
    "US01 Remaining Traffic 50 GB",
    "Taipei Premium ExpiryDate 2099-12-31",
)
UNRELATED_NODES = (
    "Australia-02", "VIP Russia-03", "Chongqing-01", "VIP ChongKong-01",
    "BUS01", "JPNorth01", "USB01", "ATW01", "SGate01", "States-01", "獅子-01",
)


class RegionFilterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sections = split_sections(DEFAULT_CONFIG.read_text(encoding="utf-8-sig"))
        groups = read_assignments(sections["Proxy Group"])
        cls.filters = {}
        for region in REGIONAL_NODES:
            for suffix in ("节点", "高级"):
                name = region + suffix
                spec = groups[name][1]
                pattern = spec.partition(",policy-regex-filter=")[2].partition(",")[0]
                if not pattern:
                    raise ValueError(f"{name} 缺少筛选规则")
                cls.filters[name] = re.compile(pattern)

    def groups_for(self, node):
        return {name for name, pattern in self.filters.items() if pattern.search(node)}

    def test_names_match_their_region_only(self):
        for region, nodes in REGIONAL_NODES.items():
            for node in nodes:
                with self.subTest(node=node):
                    self.assertEqual(self.groups_for(node), {region + "节点"})

    def test_premium_label_and_region_are_both_required(self):
        for region, node in PREMIUM_NODES.items():
            with self.subTest(node=node):
                self.assertEqual(self.groups_for(node), {region + "节点", region + "高级"})
        for region, node in NON_PREMIUM_NODES.items():
            with self.subTest(node=node):
                self.assertEqual(self.groups_for(node), {region + "节点"})

    def test_notices_and_unrelated_names_leave_groups_empty(self):
        for node in (*NOTICE_NODES, *UNRELATED_NODES):
            with self.subTest(node=node):
                self.assertEqual(self.groups_for(node), set())
