# -*- coding: utf-8 -*-
"""
模板方法模式（Template Method Pattern）单元测试

测试覆盖：
  1. CSVDataMiner 按正确顺序执行模板方法的所有步骤
  2. PDFDataMiner 具有不同的 extract/parse 行为
  3. JSONDataMiner 具有不同的 extract/parse 行为
  4. 钩子方法 should_send_report() 控制可选步骤
  5. 模板方法固定了算法骨架结构
"""

import json

import pytest
from behavioral.template_method.template_method import (
    DataMiner,
    PDFDataMiner,
    CSVDataMiner,
    JSONDataMiner,
)


# ══════════════════════════════════════════════════════════════════════════════
# 测试一：CSVDataMiner 模板方法步骤顺序
# ══════════════════════════════════════════════════════════════════════════════

class TestCSVMinerStepOrder:
    """测试 CSVDataMiner 是否按正确的顺序执行模板方法步骤"""

    def test_mine_executes_steps_in_correct_order(self):
        """
        验证 CSVDataMiner.mine() 按以下顺序执行步骤：
          [1/6] 打开文件
          [2/6] 提取原始数据
          [3/6] 解析数据
          [4/6] 分析数据
          [5/6] 发送报告（CSV 默认跳过）
          [6/6] 关闭文件
        """
        miner = CSVDataMiner()
        result = miner.mine("测试数据.csv")

        steps = result["steps"]
        print(f"\n  ◆ CSVDataMiner 执行步骤记录:")
        for step in steps:
            print(f"      {step}")

        # 验证返回结构包含所需字段
        assert "miner" in result
        assert "steps" in result
        assert "raw_data" in result
        assert "parsed_data" in result
        assert "analysis_result" in result

        # 验证执行了 6 个步骤
        assert len(steps) == 6, f"期望 6 个步骤，实际 {len(steps)} 个"

        # 验证步骤顺序
        assert "[1/6] 打开文件" in steps[0]
        assert "[2/6] 提取原始数据" in steps[1]
        assert "[3/6] 解析数据" in steps[2]
        assert "[4/6] 分析数据" in steps[3]
        assert "[5/6] 发送报告" in steps[4]
        assert "[6/6] 关闭文件" in steps[5]

        print(f"    ✓ 步骤顺序验证通过")

    def test_mine_returns_structured_result(self):
        """验证 mine() 返回的数据结构完整且正确"""
        miner = CSVDataMiner()
        result = miner.mine("测试数据.csv")

        # 验证 miner 名称
        assert result["miner"] == "CSVDataMiner"

        # 验证 raw_data 存在且为字符串（CSV 提取结果）
        assert result["raw_data"] is not None
        assert isinstance(result["raw_data"], str)
        assert "姓名,部门" in result["raw_data"]

        # 验证 parsed_data 为列表
        assert isinstance(result["parsed_data"], list)
        assert len(result["parsed_data"]) == 6  # 6 条员工记录

        # 验证 analysis_result 包含人事分析
        analysis = result["analysis_result"]
        assert "总人数" in analysis
        assert analysis["总人数"] == 6
        assert "部门统计" in analysis
        assert "整体平均工资" in analysis

        print(f"    ✓ 返回结构验证通过")
        print(f"      - miner: {result['miner']}")
        print(f"      - 记录数: {analysis['总人数']}")
        print(f"      - 平均工资: {analysis['整体平均工资']}")


# ══════════════════════════════════════════════════════════════════════════════
# 测试二：PDFDataMiner 不同的 extract/parse 行为
# ══════════════════════════════════════════════════════════════════════════════

class TestPDFMinerDifferentBehavior:
    """测试 PDFDataMiner 具有与 CSV 不同的 extract/parse/analyze 行为"""

    def test_pdf_miner_has_same_steps_skeleton(self):
        """
        验证 PDFDataMiner 共享相同的算法骨架（6 步骤），
        但每个步骤的具体实现不同。
        """
        pdf_miner = PDFDataMiner()
        result = pdf_miner.mine("销售报告.pdf")

        steps = result["steps"]
        print(f"\n  ◆ PDFDataMiner 执行步骤记录:")
        for step in steps:
            print(f"      {step}")

        # 同样的 6 步骤骨架
        assert len(steps) == 6
        assert "[1/6] 打开文件" in steps[0]
        assert "[2/6] 提取原始数据" in steps[1]
        assert "[3/6] 解析数据" in steps[2]
        assert "[4/6] 分析数据" in steps[3]
        assert "[5/6] 发送报告" in steps[4]
        assert "[6/6] 关闭文件" in steps[5]

        print(f"    ✓ PDFDataMiner 使用相同的 6 步骤骨架")

    def test_pdf_extract_returns_different_data(self):
        """
        验证 PDFDataMiner 的 extract_data() 返回与 CSV 完全不同的数据。

        PDF 提取的是包含"销售额"的非结构化文本，
        CSV 提取的是包含"姓名,部门"的结构化 CSV 文本。
        """
        pdf_miner = PDFDataMiner()
        csv_miner = CSVDataMiner()

        # 分别执行 extract（但通过模板方法间接获取）
        pdf_result = pdf_miner.mine("test.pdf")
        csv_result = csv_miner.mine("test.csv")

        pdf_raw = pdf_result["raw_data"]
        csv_raw = csv_result["raw_data"]

        # PDF 内容包含销售额相关信息
        assert "销售额" in pdf_raw
        assert "年度总销售额" in pdf_raw

        # CSV 内容包含员工信息
        assert "姓名" in csv_raw
        assert "部门" in csv_raw

        # 两种数据格式完全不同（交叉验证）
        assert "销售额" not in csv_raw
        assert "姓名" not in pdf_raw

        print(f"    ✓ PDF 和 CSV 提取的数据格式完全不同")
        print(f"      PDF 原始数据预览: {pdf_raw[:50]}...")
        print(f"      CSV 原始数据预览: {csv_raw[:50]}...")

    def test_pdf_parse_uses_regex_not_csv_reader(self):
        """
        验证 PDFDataMiner 的 parse_data() 使用正则表达式解析，
        而非 csv.DictReader。

        PDF 文本是非结构化的，必须用正则提取；
        CSV 文本是结构化的，可以用 csv 模块解析。
        这是模板方法模式"不同子类、不同实现"的核心体现。
        """
        pdf_miner = PDFDataMiner()
        result = pdf_miner.mine("test.pdf")

        parsed = result["parsed_data"]

        # PDF 解析结果为字典，键为"一","二","三","四"等季度名
        assert isinstance(parsed, dict)
        assert "一" in parsed  # 第一季度
        assert "四" in parsed  # 第四季度
        assert "年度总计" in parsed

        # 验证解析出的金额正确
        assert parsed["一"] == 1200000
        assert parsed["四"] == 2100000
        assert parsed["年度总计"] == 5780000

        print(f"    ✓ PDF 使用正则表达式解析季度销售数据")
        print(f"      解析结果: {parsed}")

    def test_pdf_analyze_calculates_quarterly_ratios(self):
        """
        验证 PDFDataMiner 的 analyze_data() 计算季度占比分析，
        与 CSV 的人事统计分析完全不同。
        """
        pdf_miner = PDFDataMiner()
        result = pdf_miner.mine("test.pdf")

        analysis = result["analysis_result"]

        # PDF 分析结果包含销售相关指标
        assert "年度总额" in analysis
        assert "最高销售额季度" in analysis
        assert "最低销售额季度" in analysis
        assert "一占比" in analysis  # 各季度占比

        # 验证具体数值
        assert analysis["年度总额"] == "¥5,780,000"
        assert "四" in analysis["最高销售额季度"]  # 季度名在解析后为 "一/二/三/四"
        assert "三" in analysis["最低销售额季度"]

        print(f"    ✓ PDF 分析结果包含季度销售占比")
        print(f"      年度总额: {analysis['年度总额']}")
        print(f"      最高: {analysis['最高销售额季度']}")
        print(f"      最低: {analysis['最低销售额季度']}")

    def test_pdf_overrides_open_and_close(self):
        """
        验证 PDFDataMiner 覆盖了父类的 open_file() 和 close_file()，
        添加了 PDF 引擎的初始化和释放逻辑。
        """
        pdf_miner = PDFDataMiner()

        # 初始状态：引擎未初始化
        assert pdf_miner._pdf_engine is None

        # 执行 mine() —— 内部调用 open_file() 初始化引擎
        pdf_miner.mine("test.pdf")

        # 执行后 close_file() 应释放引擎
        assert pdf_miner._pdf_engine is None

        print(f"    ✓ PDFDataMiner 正确覆盖了 open_file/close_file")
        print(f"      - open: 初始化 PDF 引擎")
        print(f"      - close: 释放 PDF 引擎")

    def test_pdf_sends_report_by_default(self):
        """验证 PDFDataMiner 默认发送报告（钩子方法返回 True）"""
        pdf_miner = PDFDataMiner()
        result = pdf_miner.mine("test.pdf")

        step_5 = result["steps"][4]
        assert "已发送" in step_5
        assert "跳过" not in step_5

        print(f"    ✓ PDFDataMiner 默认发送报告: {step_5}")


# ══════════════════════════════════════════════════════════════════════════════
# 测试三：JSONDataMiner 不同的 extract/parse 行为
# ══════════════════════════════════════════════════════════════════════════════

class TestJSONMinerDifferentBehavior:
    """测试 JSONDataMiner 具有独一无二的 extract/parse/analyze 行为"""

    def test_json_miner_has_same_skeleton(self):
        """
        验证 JSONDataMiner 也遵循同样的 6 步骤骨架，
        保证模板方法模式对所有子类的一致性约束。
        """
        json_miner = JSONDataMiner()
        result = json_miner.mine("监控.json")

        steps = result["steps"]
        print(f"\n  ◆ JSONDataMiner 执行步骤记录:")
        for step in steps:
            print(f"      {step}")

        assert len(steps) == 6
        assert all(f"[{i}/6]" in steps[i - 1] for i in range(1, 7))

        print(f"    ✓ JSONDataMiner 同样遵循 6 步骤骨架")

    def test_json_extract_returns_json_string(self):
        """
        验证 JSONDataMiner 的 extract_data() 返回 JSON 格式字符串，
        与 PDF 的销售报告文本和 CSV 的逗号分隔文本完全不同。
        """
        json_miner = JSONDataMiner()
        result = json_miner.mine("test.json")

        raw = result["raw_data"]

        # JSON 字符串应包含 JSON 特征
        assert "{" in raw
        assert "服务器" in raw
        assert "CPU使用率" in raw

        # JSON 不应包含 PDF 或 CSV 的特征
        assert "销售额" not in raw
        assert "姓名,部门" not in raw

        print(f"    ✓ JSON 提取的数据为 JSON 格式")
        print(f"      JSON 原始数据: {raw[:80]}...")

    def test_json_parse_uses_json_loads(self):
        """
        验证 JSONDataMiner 的 parse_data() 使用 json.loads() 解析，
        与 PDF 的正则解析和 CSV 的 csv 模块解析均不同。
        """
        json_miner = JSONDataMiner()
        result = json_miner.mine("test.json")

        parsed = result["parsed_data"]

        # JSON 解析结果为字典，键值均为监控指标
        assert isinstance(parsed, dict)
        assert parsed["服务器"] == "web-server-01"
        assert parsed["CPU使用率"] == 72.5
        assert isinstance(parsed["活跃连接数"], int)

        print(f"    ✓ JSON 使用 json.loads() 解析为字典")
        print(f"      解析结果: {json.dumps(parsed, ensure_ascii=False)[:100]}...")

    def test_json_analyze_produces_health_check(self):
        """
        验证 JSONDataMiner 的 analyze_data() 产生服务器健康检查报告，
        与 PDF 的销售分析和 CSV 的人事分析完全不同。
        """
        json_miner = JSONDataMiner()
        result = json_miner.mine("test.json")

        analysis = result["analysis_result"]

        # JSON 分析结果包含健康检查字段
        assert "状态" in analysis
        assert "资源使用" in analysis
        assert "流量指标" in analysis
        assert analysis["状态"] == "健康 ✓"  # 模拟数据中指标均正常

        # 验证资源使用指标
        resources = analysis["资源使用"]
        assert resources["CPU"] == "72.5%"
        assert resources["内存"] == "65.3%"

        # 验证流量指标
        traffic = analysis["流量指标"]
        assert traffic["QPS"] == 340
        assert traffic["平均响应时间"] == "120ms"

        print(f"    ✓ JSON 分析产生服务器健康检查报告")
        print(f"      状态: {analysis['状态']}")
        print(f"      CPU: {resources['CPU']}, 内存: {resources['内存']}")

    def test_json_overrides_send_report_as_rest_api(self):
        """
        验证 JSONDataMiner 覆盖了父类的 send_report() 方法，
        使用 REST API 格式输出报告（而非默认的纯文本打印）。
        """
        json_miner = JSONDataMiner()
        result = json_miner.mine("test.json")

        # 步骤 5 应显示已发送
        step_5 = result["steps"][4]
        assert "已发送" in step_5

        print(f"    ✓ JSONDataMiner 覆盖 send_report 为 REST API 格式")
        print(f"      {step_5}")


# ══════════════════════════════════════════════════════════════════════════════
# 测试四：钩子方法 should_send_report() 控制可选步骤
# ══════════════════════════════════════════════════════════════════════════════

class TestHookMethod:
    """测试钩子方法 should_send_report() 对算法流程的控制"""

    def test_csv_miner_skips_report_via_hook(self):
        """
        验证 CSVDataMiner 通过覆盖钩子方法 should_send_report() 返回 False，
        成功跳过了发送报告步骤。

        钩子方法是模板方法模式的核心机制之一：
        —— 子类不必覆盖整个模板方法，只需覆盖钩子即可改变流程。
        """
        miner = CSVDataMiner()

        # 直接验证钩子方法返回值
        assert miner.should_send_report() is False

        result = miner.mine("test.csv")
        step_5 = result["steps"][4]

        # 报告步骤应标记为跳过
        assert "跳过" in step_5
        assert "已发送" not in step_5

        print(f"\n  ◆ 钩子方法测试")
        print(f"      should_send_report() 返回: {miner.should_send_report()}")
        print(f"      步骤 5 结果: {step_5}")
        print(f"    ✓ CSVDataMiner 通过钩子方法成功跳过报告步骤")

    def test_pdf_miner_sends_report_via_default_hook(self):
        """
        验证 PDFDataMiner 使用父类的默认钩子方法（返回 True），
        正常执行了发送报告步骤。

        对比 CSV 的钩子返回 False，展示钩子方法如何实现差异化流程控制。
        """
        miner = PDFDataMiner()

        # PDF 使用父类默认钩子，应返回 True
        assert miner.should_send_report() is True

        result = miner.mine("test.pdf")
        step_5 = result["steps"][4]

        assert "已发送" in step_5
        assert "跳过" not in step_5

        print(f"\n      should_send_report() 返回: {miner.should_send_report()}")
        print(f"      步骤 5 结果: {step_5}")
        print(f"    ✓ PDFDataMiner 通过默认钩子正常发送报告")

    def test_json_miner_sends_report_via_default_hook(self):
        """
        验证 JSONDataMiner 也使用父类的默认钩子（返回 True），
        但覆盖了 send_report() 方法以 REST API 格式发送。
        钩子和具体实现独立变化。
        """
        miner = JSONDataMiner()

        assert miner.should_send_report() is True

        result = miner.mine("test.json")
        step_5 = result["steps"][4]

        assert "已发送" in step_5

        print(f"\n      should_send_report() 返回: {miner.should_send_report()}")
        print(f"      步骤 5 结果: {step_5}")
        print(f"    ✓ JSONDataMiner 通过默认钩子 + 自定义 send_report 发送报告")


# ══════════════════════════════════════════════════════════════════════════════
# 测试五：模板方法固定了算法骨架结构
# ══════════════════════════════════════════════════════════════════════════════

class TestTemplateMethodFixesAlgorithmStructure:
    """测试模板方法模式确保算法骨架结构在所有子类中保持一致"""

    def test_all_miners_have_identical_step_structure(self):
        """
        验证所有三个 Miner 子类都执行了相同的 6 个步骤，
        且步骤顺序完全一致。

        这证明了模板方法模式的核心价值：
        —— 算法骨架由父类的 mine() 方法固定，子类无法改变。
        """
        miners = [
            CSVDataMiner(),
            PDFDataMiner(),
            JSONDataMiner(),
        ]

        all_results = []
        for miner in miners:
            result = miner.mine("test")
            all_results.append(result)

        print(f"\n  ◆ 模板方法骨架一致性验证")
        print(f"  {'Miner':<16} {'步骤数':<8} {'步骤1':<20} {'步骤6':<20}")
        print(f"  {'-' * 64}")

        for r in all_results:
            print(f"  {r['miner']:<16} {len(r['steps']):<8} "
                  f"{r['steps'][0][:18]:<20} {r['steps'][5][:18]:<20}")

        # 所有 Miner 都有 6 个步骤
        for r in all_results:
            assert len(r["steps"]) == 6, f"{r['miner']} 应有 6 个步骤"

        # 所有 Miner 的第一步都是"打开文件"
        for r in all_results:
            assert "打开文件" in r["steps"][0]

        # 所有 Miner 的最后一步都是"关闭文件"
        for r in all_results:
            assert "关闭文件" in r["steps"][5]

        print(f"\n    ✓ 所有 Miner 共享相同的 6 步骤算法骨架")

    def test_subclasses_cannot_change_step_order(self):
        """
        验证子类无法改变模板方法中定义的步骤顺序。

        无论子类如何实现 extract_data/parse_data/analyze_data，
        mine() 方法始终按 open → extract → parse → analyze → send → close 顺序执行。

        这是模板方法模式与策略模式的核心区别：
        —— 策略模式可以替换整个算法，模板方法模式只能替换部分步骤。
        """
        miners = [CSVDataMiner(), PDFDataMiner(), JSONDataMiner()]

        for miner in miners:
            result = miner.mine("test")
            steps = result["steps"]

            # 步骤索引与内容必须严格对应
            assert "打开文件" in steps[0], f"{miner.__class__.__name__} 步骤1应为打开文件"
            assert "提取原始数据" in steps[1], f"{miner.__class__.__name__} 步骤2应为提取数据"
            assert "解析数据" in steps[2], f"{miner.__class__.__name__} 步骤3应为解析数据"
            assert "分析数据" in steps[3], f"{miner.__class__.__name__} 步骤4应为分析数据"
            assert "发送报告" in steps[4], f"{miner.__class__.__name__} 步骤5应为发送报告"
            assert "关闭文件" in steps[5], f"{miner.__class__.__name__} 步骤6应为关闭文件"

            print(f"  ✓ {miner.__class__.__name__}: 步骤顺序正确")

        print(f"\n    ✓ 所有子类的步骤顺序完全一致，不可被改变")

    def test_cannot_instantiate_abstract_class(self):
        """
        验证无法直接实例化抽象类 DataMiner。

        Python 的 abc 模块通过 @abstractmethod 装饰器强制子类实现
        所有抽象方法，否则在实例化时抛出 TypeError。

        这确保了模板方法模式的安全性 —— 不会出现步骤未实现的运行时错误。
        """
        with pytest.raises(TypeError) as exc_info:
            DataMiner()

        error_msg = str(exc_info.value)
        # 错误信息应包含抽象方法相关提示
        assert "abstract" in error_msg.lower() or "Can't instantiate" in error_msg

        print(f"\n    ✓ 无法直接实例化抽象类 DataMiner")
        print(f"      Python 报错: {error_msg.split(chr(10))[0]}")

    def test_all_three_miners_produce_different_analysis_results(self):
        """
        验证三种 Miner 产生完全不同类型的分析结果。

        相同骨架 + 不同实现 = 不同输出 —— 这正是模板方法模式的价值所在。
        """
        csv_result = CSVDataMiner().mine("test.csv")
        pdf_result = PDFDataMiner().mine("test.pdf")
        json_result = JSONDataMiner().mine("test.json")

        csv_analysis = csv_result["analysis_result"]
        pdf_analysis = pdf_result["analysis_result"]
        json_analysis = json_result["analysis_result"]

        # CSV 分析结果包含人事相关字段
        assert "总人数" in csv_analysis
        assert "部门统计" in csv_analysis

        # PDF 分析结果包含销售相关字段
        assert "年度总额" in pdf_analysis
        assert "最高销售额季度" in pdf_analysis

        # JSON 分析结果包含健康检查字段
        assert "状态" in json_analysis
        assert "资源使用" in json_analysis

        # 三者的分析结果字段互不相交（证明分析逻辑完全不同）
        csv_keys = set(csv_analysis.keys())
        pdf_keys = set(pdf_analysis.keys())
        json_keys = set(json_analysis.keys())

        # CSV 特有的键
        assert "总人数" not in pdf_keys
        assert "总人数" not in json_keys

        # PDF 特有的键
        assert "年度总额" not in csv_keys
        assert "年度总额" not in json_keys

        # JSON 特有的键
        assert "状态" not in csv_keys
        assert "状态" not in pdf_keys

        print(f"\n    ✓ 三种 Miner 产生完全不同类型的分析结果")
        print(f"      CSV 分析字段:  {sorted(csv_keys)}")
        print(f"      PDF 分析字段:  {sorted(pdf_keys)}")
        print(f"      JSON 分析字段: {sorted(json_keys)}")
