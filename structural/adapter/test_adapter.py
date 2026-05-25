"""
适配器模式 — Pytest 测试用例

测试覆盖：
  1. 对象适配器：USPlug 通过组合适配为 EUSocket 接口
  2. 类适配器：多继承方式实现适配
  3. 接口兼容性验证：适配器符合目标接口规范
  4. 实际案例：遗留 CSV 阅读器适配为统一的 ReportReader 接口
"""

import pytest
from structural.adapter.adapter import (
    USPlug,
    USDevice,
    EUSocket,
    EUSocketInterface,
    USPlugToEUSocketAdapter,
    USPlugToEUSocketClassAdapter,
    InMemoryCSVReader,
    CSVToReportReaderAdapter,
    JSONReportReader,
    ReportReader,
)


# ══════════════════════════════════════════════════════════════════════════════
# 电源适配器测试
# ══════════════════════════════════════════════════════════════════════════════


class TestPowerObjectAdapter:
    """测试对象适配器 (Object Adapter) —— 组合方式"""

    def test_us_plug_provides_110v(self):
        """验证美标插头原始输出为 110V"""
        plug = USPlug()
        power = plug.provide_power()
        assert "110V" in power, f"美标插头应输出 110V，实际: {power}"
        print(f"\n✅ 美标插头原始输出: {power}")

    def test_eu_socket_provides_220v(self):
        """验证欧标插座原始输出为 220V"""
        socket = EUSocket()
        power = socket.supply_220v()
        assert "220V" in power, f"欧标插座应输出 220V，实际: {power}"
        print(f"\n✅ 欧标插座原始输出: {power}")

    def test_adapter_converts_110v_to_220v(self):
        """
        对象适配器核心测试：
        美标插头 (110V) 通过适配器输出符合欧标接口 (220V) 的电源
        """
        print("\n--- 对象适配器：110V → 220V 转换过程 ---")

        us_plug = USPlug()
        print(f"  步骤1: 美标插头供电 → {us_plug.provide_power()}")

        adapter = USPlugToEUSocketAdapter(us_plug)
        adapted = adapter.supply_220v()
        print(f"  步骤2: 适配器转换后 → {adapted}")

        assert "220V" in adapted, (
            f"适配后应包含 220V，实际: {adapted}"
        )
        assert "升压转换" in adapted, (
            f"应包含转换说明，实际: {adapted}"
        )
        assert "圆形" in adapted, (
            f"插脚应转为圆形，实际: {adapted}"
        )
        print(f"  ✅ 电压转换成功：110V → 220V，扁平插脚 → 圆形插脚")

    def test_us_device_works_through_adapter(self):
        """
        验证美标设备能通过适配器在欧标环境下正常工作：
        USDevice → [Adapter] → EUSocketInterface
        """
        print("\n--- 美标设备通过适配器在欧标环境运行 ---")

        us_device = USDevice("美制笔记本电脑")
        us_plug = USPlug()
        adapter = USPlugToEUSocketAdapter(us_plug)

        adapted_power = adapter.supply_220v()
        result = us_device.power_on(adapted_power)

        print(f"  设备启动结果: {result}")
        assert "美制笔记本电脑" in result, f"设备名称应出现在输出中，实际: {result}"
        assert "220V" in result, f"适配后电源应包含 220V，实际: {result}"

    def test_adapter_implements_target_interface(self):
        """
        验证适配器实现了目标接口 (EUSocketInterface)
        这是适配器模式的关键约束：适配器必须符合目标接口规范
        """
        adapter = USPlugToEUSocketAdapter(USPlug())

        # 方法一：isinstance 检查
        assert isinstance(adapter, EUSocketInterface), (
            "适配器必须是 EUSocketInterface 的子类型"
        )

        # 方法二：鸭子类型 —— 检查是否具有目标接口方法
        assert hasattr(adapter, "supply_220v"), "适配器缺少 supply_220v() 方法"
        assert callable(adapter.supply_220v), "supply_220v 必须是可调用的"

        print(f"\n✅ 适配器符合 EUSocketInterface 接口规范")


class TestPowerClassAdapter:
    """测试类适配器 (Class Adapter) —— 多继承方式"""

    def test_class_adapter_converts_voltage(self):
        """
        类适配器核心测试：
        通过多继承 USPlug + EUSocketInterface 实现适配
        """
        print("\n--- 类适配器：多继承方式电压转换 ---")

        adapter = USPlugToEUSocketClassAdapter()

        # 验证同时继承了被适配者和目标接口
        assert isinstance(adapter, USPlug), "类适配器应继承 USPlug"
        assert isinstance(adapter, EUSocketInterface), (
            "类适配器应继承 EUSocketInterface"
        )

        adapted = adapter.supply_220v()
        print(f"  类适配器输出: {adapted}")

        assert "220V" in adapted, f"应包含 220V，实际: {adapted}"
        assert "类适配器" in adapted, f"应标注类适配器方式，实际: {adapted}"

    def test_class_adapter_works_with_device(self):
        """验证类适配器同样能让美标设备在欧标环境工作"""
        print("\n--- 类适配器：设备运行测试 ---")

        us_device = USDevice("便携式电热水壶")
        adapter = USPlugToEUSocketClassAdapter()

        result = us_device.power_on(adapter.supply_220v())
        print(f"  设备启动: {result}")

        assert "便携式电热水壶" in result
        assert "220V" in result


class TestObjectVsClassAdapter:
    """对比对象适配器与类适配器的差异"""

    def test_both_adapters_satisfy_same_interface(self):
        """
        两种适配器都实现了相同的目标接口，客户端代码无需区分。
        """
        obj_adapter = USPlugToEUSocketAdapter(USPlug())
        cls_adapter = USPlugToEUSocketClassAdapter()

        # 两者都能放入同一个需要 EUSocketInterface 的列表中
        adapters: list[EUSocketInterface] = [obj_adapter, cls_adapter]

        results = [a.supply_220v() for a in adapters]
        print(f"\n  对象适配器输出: {results[0]}")
        print(f"  类适配器输出:   {results[1]}")

        for result in results:
            assert "220V" in result


# ══════════════════════════════════════════════════════════════════════════════
# CSV → ReportReader 适配器测试
# ══════════════════════════════════════════════════════════════════════════════


class TestCSVAdapter:
    """测试遗留 CSV 阅读器适配为统一 ReportReader 接口"""

    CSV_DATA = "姓名,年龄,城市\n张三,28,北京\n李四,35,上海\n王五,42,深圳"

    def test_legacy_csv_reader_has_incompatible_interface(self):
        """
        验证遗留 CSV 阅读器的接口与新 ReportReader 接口不兼容
        （这正是需要适配器的原因）
        """
        legacy = InMemoryCSVReader(self.CSV_DATA)
        legacy.parse()

        print(f"\n--- 遗留接口 (不兼容) ---")
        print(f"  方法: get_column_names() → {legacy.get_column_names()}")
        print(f"  方法: count_records() → {legacy.count_records()}")

        # 遗留接口方法名与 ReportReader 不同
        assert not isinstance(legacy, ReportReader), (
            "遗留 CSV 阅读器不应直接实现 ReportReader 接口"
        )

    def test_adapter_maps_headers(self):
        """
        验证适配器将 get_column_names() → get_headers() 正确映射
        """
        print("\n--- 适配器：表头映射测试 ---")

        legacy = InMemoryCSVReader(self.CSV_DATA)
        adapter = CSVToReportReaderAdapter(legacy)

        headers = adapter.get_headers()
        print(f"  遗留接口 (get_column_names): {legacy.get_column_names()}")
        print(f"  适配器接口 (get_headers):     {headers}")

        assert headers == ["姓名", "年龄", "城市"], (
            f"表头应正确映射，实际: {headers}"
        )

    def test_adapter_maps_row_count(self):
        """
        验证适配器将 count_records() → get_row_count() 正确映射
        """
        print("\n--- 适配器：行数映射测试 ---")

        legacy = InMemoryCSVReader(self.CSV_DATA)
        adapter = CSVToReportReaderAdapter(legacy)

        row_count = adapter.get_row_count()
        legacy_count = legacy.count_records()

        print(f"  遗留接口 (count_records):    {legacy_count}")
        print(f"  适配器接口 (get_row_count):   {row_count}")

        assert row_count == 3, f"应有 3 条记录（不含表头），实际: {row_count}"
        assert row_count == legacy_count, "适配器应返回与遗留接口一致的结果"

    def test_adapter_transforms_data_format(self):
        """
        CSV 适配器核心测试：
        将 CSV 二维列表格式转换为标准化的 dict 格式
        """
        print("\n--- 适配器：数据格式转换测试 ---")

        legacy = InMemoryCSVReader(self.CSV_DATA)
        legacy.parse()

        print(f"  旧格式 (CSV): {legacy._raw_data}")

        adapter = CSVToReportReaderAdapter(legacy)
        result = adapter.read()

        print(f"  新格式 (Dict): {result}")

        assert "headers" in result, "read() 结果应包含 'headers' 键"
        assert "records" in result, "read() 结果应包含 'records' 键"
        assert result["headers"] == ["姓名", "年龄", "城市"]

        # 验证数据完整性
        assert len(result["records"]) == 3, "应包含 3 条记录"
        assert result["records"][0] == {"姓名": "张三", "年龄": "28", "城市": "北京"}
        assert result["records"][1] == {"姓名": "李四", "年龄": "35", "城市": "上海"}
        assert result["records"][2] == {"姓名": "王五", "年龄": "42", "城市": "深圳"}

    def test_adapter_implements_report_reader_interface(self):
        """
        验证 CSV 适配器实现了 ReportReader 接口
        """
        legacy = InMemoryCSVReader(self.CSV_DATA)
        adapter = CSVToReportReaderAdapter(legacy)

        assert isinstance(adapter, ReportReader), (
            "CSV 适配器应为 ReportReader 的子类型"
        )

        # 鸭子类型检查：所有 ReportReader 方法都应存在
        for method_name in ["read", "get_headers", "get_row_count"]:
            assert hasattr(adapter, method_name), (
                f"适配器缺少方法: {method_name}"
            )

        print(f"\n✅ CSV 适配器完全符合 ReportReader 接口规范")

    def test_csv_and_json_readers_are_interchangeable(self):
        """
        适配器的核心价值：客户端可以透明地在 CSV 和 JSON 阅读器间切换

        ReportReader 接口保证了统一的调用方式，
        客户端代码无需关注底层是 CSV 还是 JSON。
        """
        print("\n--- 适配器：CSV 与 JSON 阅读器互换性测试 ---")

        # CSV 适配器
        legacy = InMemoryCSVReader(self.CSV_DATA)
        csv_adapter: ReportReader = CSVToReportReaderAdapter(legacy)

        # JSON 原生阅读器
        json_data = '{"姓名": "张三", "年龄": 28, "城市": "北京"}'
        json_reader: ReportReader = JSONReportReader(json_data)

        # 两者都以 ReportReader 接口使用
        readers: list[ReportReader] = [csv_adapter, json_reader]

        for i, reader in enumerate(readers):
            headers = reader.get_headers()
            row_count = reader.get_row_count()
            data = reader.read()

            print(f"  阅读器 {i+1}:")
            print(f"    类型: {type(reader).__name__}")
            print(f"    表头: {headers}")
            print(f"    行数: {row_count}")
            print(f"    数据: {data}")

            # 任何 ReportReader 都应能返回有效数据
            assert isinstance(data, dict), "read() 必须返回 dict"


# ══════════════════════════════════════════════════════════════════════════════
# 集成测试：端到端适配流程
# ══════════════════════════════════════════════════════════════════════════════


class TestAdapterIntegration:
    """集成测试：完整的适配器使用场景"""

    def test_full_power_adapter_workflow(self, capsys):
        """
        端到端测试电源适配器完整工作流：
        USPlug → [Adapter] → EUSocketInterface → USDevice
        """
        print("\n" + "=" * 60)
        print("🧪 集成测试：电源适配器完整工作流")
        print("=" * 60)

        # 1. 创建被适配者
        us_plug = USPlug()
        print("1️⃣ 创建美标插头 (Adaptee)")

        # 2. 创建适配器
        adapter = USPlugToEUSocketAdapter(us_plug)
        print("2️⃣ 创建对象适配器 (Adapter)")

        # 3. 创建使用设备
        device = USDevice("苹果 MacBook")
        print("3️⃣ 创建美标设备 (Client)")

        # 4. 适配器转换电压
        adapted = adapter.supply_220v()
        print(f"4️⃣ 适配器转换: {adapted}")

        # 5. 设备在欧标环境启动
        result = device.power_on(adapted)
        print(f"5️⃣ 设备启动: {result}")

        assert "MacBook" in result
        assert "220V" in result
        print("\n✅ 完整适配流程验证通过！")

    def test_full_csv_adapter_workflow(self):
        """
        端到端测试 CSV 适配器完整工作流：
        遗留 CSV 系统 → [Adapter] → 新 ReportReader 架构
        """
        print("\n" + "=" * 60)
        print("🧪 集成测试：CSV 适配器完整工作流")
        print("=" * 60)

        # 模拟新旧两套系统并存
        csv_data = "产品,数量,单价\n键盘,5,299\n鼠标,10,149\n显示器,3,1999"

        # 新架构的 JSON 阅读器（原生实现）
        print("\n📂 新架构 — JSON 阅读器:")
        json_reader = JSONReportReader(
            '{"产品": "键盘", "数量": 5, "单价": 299}'
        )
        print(f"   表头: {json_reader.get_headers()}")
        print(f"   数据: {json_reader.read()}")

        # 遗留 CSV 通过适配器接入新架构
        print("\n📂 遗留系统 — CSV 阅读器 (通过适配器):")
        legacy = InMemoryCSVReader(csv_data)
        csv_adapter = CSVToReportReaderAdapter(legacy)
        print(f"   表头: {csv_adapter.get_headers()}")
        print(f"   行数: {csv_adapter.get_row_count()}")
        print(f"   数据: {csv_adapter.read()}")

        # 统一接口：新旧系统以相同方式工作
        assert csv_adapter.get_headers() == ["产品", "数量", "单价"]
        assert csv_adapter.get_row_count() == 3

        records = csv_adapter.read()["records"]
        assert len(records) == 3
        assert records[0]["产品"] == "键盘"
        assert records[1]["数量"] == "10"
        assert records[2]["单价"] == "1999"

        print("\n✅ 遗留 CSV 系统已成功适配为统一 ReportReader 接口！")
