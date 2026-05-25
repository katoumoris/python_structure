# -*- coding: utf-8 -*-
"""
模板方法模式（Template Method Pattern）实现

在一个方法中定义算法的骨架，将某些步骤延迟到子类中实现。
模板方法使得子类可以在不改变算法结构的前提下，重新定义算法中的某些步骤。

本示例以"数据挖掘"为场景：
  - DataMiner:       抽象数据挖掘器，定义 mine() 模板方法
  - PDFDataMiner:    从 PDF 文件中挖掘数据
  - CSVDataMiner:    从 CSV 文件中挖掘数据
  - JSONDataMiner:   从 JSON 文件中挖掘数据

核心设计要素：
  1. 模板方法 mine(path) — final，定义了算法骨架，子类不可覆盖
  2. 抽象方法 — 子类必须实现（extract_data, parse_data, analyze_data）
  3. 具体方法 — 父类提供默认实现，子类可选择性覆盖（open_file, close_file, send_report）
  4. 钩子方法 should_send_report() — 控制可选步骤是否执行
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List
import json
import csv
import io


# ══════════════════════════════════════════════════════════════════════════════
# 抽象类：DataMiner — 模板方法模式的骨架
# ══════════════════════════════════════════════════════════════════════════════

class DataMiner(ABC):
    """
    抽象数据挖掘器

    定义 mine() 模板方法，规定了数据挖掘的固定算法骨架：
      1. open_file(path)    — 打开文件
      2. extract_data()     — 提取原始数据
      3. parse_data()       — 解析数据
      4. analyze_data()     — 分析数据
      5. send_report()      — 发送报告（可选，由钩子方法控制）
      6. close_file()       — 关闭文件

    其中 extract_data()、parse_data()、analyze_data() 为抽象方法，
    由子类提供具体实现，从而在不改变算法骨架的情况下定制行为。

    设计原则体现：
      - 好莱坞原则（Hollywood Principle）：
        "Don't call us, we'll call you."
        子类不需要主动调用父类方法，父类在模板方法中按序调用子类的实现。
      - 开闭原则：
        算法骨架对修改封闭（fix），具体步骤对扩展开放（extend）。
    """

    def __init__(self):
        """初始化数据挖掘器，维护内部状态"""
        self._file_handle = None       # 文件句柄
        self._raw_data = None          # 原始数据
        self._parsed_data = None       # 解析后的数据
        self._analysis_result = None   # 分析结果

    # ── 模板方法（不可被子类覆盖）────────────────────────────────────────

    def mine(self, path: str) -> Dict[str, Any]:
        """
        模板方法 —— 定义数据挖掘的算法骨架

        此方法定义了固定的算法步骤顺序，子类不应覆盖此方法。
        子类通过实现各个抽象方法来定制具体行为。

        执行流程：
          open → extract → parse → analyze → [send_report] → close

        Args:
            path: 待处理文件的路径

        Returns:
            包含所有挖掘步骤结果的字典
        """
        steps_log: List[str] = []  # 记录执行步骤，便于追踪

        # 步骤 1：打开文件
        self.open_file(path)
        steps_log.append(f"[1/6] 打开文件: {path}")

        # 步骤 2：提取原始数据（子类实现）
        self._raw_data = self.extract_data()
        steps_log.append(f"[2/6] 提取原始数据: {type(self._raw_data).__name__}")

        # 步骤 3：解析数据（子类实现）
        self._parsed_data = self.parse_data()
        steps_log.append(f"[3/6] 解析数据完成")

        # 步骤 4：分析数据（子类实现）
        self._analysis_result = self.analyze_data()
        steps_log.append(f"[4/6] 分析数据完成")

        # 步骤 5：发送报告（◆ 钩子方法控制：子类可跳过此步骤）
        if self.should_send_report():
            self.send_report()
            steps_log.append(f"[5/6] 发送报告: 已发送 ✓")
        else:
            steps_log.append(f"[5/6] 发送报告: 已跳过（钩子方法返回 False）")

        # 步骤 6：关闭文件
        self.close_file()
        steps_log.append(f"[6/6] 关闭文件")

        return {
            "miner": self.__class__.__name__,
            "steps": steps_log,
            "raw_data": self._raw_data,
            "parsed_data": self._parsed_data,
            "analysis_result": self._analysis_result,
        }

    # ── 具体方法（提供默认实现，子类可覆盖）──────────────────────────────

    def open_file(self, path: str) -> None:
        """
        打开文件（默认实现）

        子类可以覆盖此方法以实现特定的文件打开逻辑（如 PDF 流、CSV 编码处理等）。
        默认实现仅记录文件路径。

        Args:
            path: 文件路径
        """
        print(f"  → [DataMiner] 打开文件: {path}")

    def close_file(self) -> None:
        """
        关闭文件（默认实现）

        子类可以覆盖此方法以实现特定的文件关闭逻辑（如释放 PDF 资源）。
        默认实现仅打印关闭信息。
        """
        print(f"  → [DataMiner] 关闭文件")

    def send_report(self) -> None:
        """
        发送分析报告（默认实现）

        将分析结果通过邮件等方式发送。
        默认实现仅打印报告内容摘要。
        """
        result = self._analysis_result
        print(f"  → [DataMiner] 发送报告: {result}")

    # ── 钩子方法（子类可以覆盖以控制算法流程）───────────────────────────

    def should_send_report(self) -> bool:
        """
        钩子方法：是否发送报告

        子类可以覆盖此方法，返回 False 来跳过发送报告的步骤。
        这是模板方法模式中"钩子"的经典用法：
        —— 提供一个默认行为，允许子类在必要时改变模板方法的流程。

        Returns:
            True 表示发送报告，False 表示跳过报告发送步骤
        """
        return True

    # ── 抽象方法（子类必须实现）──────────────────────────────────────────

    @abstractmethod
    def extract_data(self) -> Any:
        """
        提取原始数据（抽象方法）

        从已打开的文件中提取原始字节或字符串数据。
        每个子类根据自己的文件格式实现提取逻辑。

        Returns:
            提取到的原始数据
        """
        pass

    @abstractmethod
    def parse_data(self) -> Any:
        """
        解析数据（抽象方法）

        将原始数据解析为结构化数据（如字典、列表、DataFrame 等）。
        每个子类根据自己的数据格式实现解析逻辑。

        Returns:
            解析后的结构化数据
        """
        pass

    @abstractmethod
    def analyze_data(self) -> Any:
        """
        分析数据（抽象方法）

        对解析后的数据执行分析逻辑（如统计、聚合、模式识别等）。
        每个子类实现自己领域的分析逻辑。

        Returns:
            分析结果
        """
        pass


# ══════════════════════════════════════════════════════════════════════════════
# 具体子类一：PDFDataMiner — PDF 数据挖掘器
# ══════════════════════════════════════════════════════════════════════════════

class PDFDataMiner(DataMiner):
    """
    PDF 数据挖掘器

    模拟从 PDF 文件中提取、解析和分析数据。
    由于 PDF 文件特殊，需要特定的打开/关闭逻辑和提取算法。
    """

    def __init__(self):
        """初始化 PDF 挖掘器"""
        super().__init__()
        self._pdf_engine = None  # 模拟 PDF 解析引擎

    # ── 覆盖具体方法：实现 PDF 特有的文件操作 ────────────────────────────

    def open_file(self, path: str) -> None:
        """
        打开 PDF 文件

        模拟初始化 PDF 解析引擎的过程。
        PDF 文件的打开比普通文本文件复杂，需要专用的 PDF 引擎。
        """
        print(f"  → [PDF] 初始化 PDF 解析引擎...")
        print(f"  → [PDF] 打开 PDF 文件: {path}")
        self._pdf_engine = "PDFBox v3.0"  # 模拟引擎

    def close_file(self) -> None:
        """
        关闭 PDF 文件

        释放 PDF 解析引擎资源。
        """
        print(f"  → [PDF] 释放 PDF 解析引擎 ({self._pdf_engine})")
        print(f"  → [PDF] 关闭 PDF 文件")
        self._pdf_engine = None

    # ── 实现抽象方法 ──────────────────────────────────────────────────────

    def extract_data(self) -> str:
        """
        从 PDF 中提取文本数据

        模拟 PDF 文本提取过程：使用 OCR 或文本层提取。
        实际场景中可能涉及 PyPDF2、pdfplumber 等库。

        Returns:
            从 PDF 中提取到的文本内容
        """
        print(f"  → [PDF] 使用 {self._pdf_engine} 提取文本层...")
        return (
            "报告标题: 2024年度销售数据\n"
            "---\n"
            "第一季度: 销售额 ¥1,200,000\n"
            "第二季度: 销售额 ¥1,500,000\n"
            "第三季度: 销售额 ¥980,000\n"
            "第四季度: 销售额 ¥2,100,000\n"
            "---\n"
            "年度总销售额: ¥5,780,000"
        )

    def parse_data(self) -> Dict[str, Any]:
        """
        解析 PDF 文本为结构化数据

        使用正则表达式从 PDF 提取的文本中解析出季度销售数据。
        PDF 文本通常是非结构化的，解析逻辑相对复杂。

        Returns:
            包含季度销售额的字典
        """
        import re
        print(f"  → [PDF] 用正则表达式解析文本数据...")

        text = self._raw_data
        # 匹配 "第X季度: 销售额 ¥xxx,xxx"
        pattern = r"第(\S+)季度:\s*销售额\s*¥([\d,]+)"
        matches = re.findall(pattern, text)

        parsed = {}
        for quarter, amount in matches:
            parsed[quarter] = int(amount.replace(",", ""))

        # 额外解析年度总额
        total_match = re.search(r"年度总销售额:\s*¥([\d,]+)", text)
        if total_match:
            parsed["年度总计"] = int(total_match.group(1).replace(",", ""))

        return parsed

    def analyze_data(self) -> Dict[str, Any]:
        """
        分析 PDF 销售数据

        计算各季度占比、最高/最低销售额季度等指标。

        Returns:
            包含销售分析的字典
        """
        print(f"  → [PDF] 分析销售数据趋势...")

        data = self._parsed_data

        # 提取季度数据（排除"年度总计"）
        quarters = {k: v for k, v in data.items() if k != "年度总计"}
        total = data.get("年度总计", sum(quarters.values()))

        # 计算各季度占比
        ratios = {
            f"{q}占比": f"{v / total * 100:.1f}%"
            for q, v in quarters.items()
        }

        # 找出最高和最低销售额季度
        max_quarter = max(quarters, key=quarters.get)
        min_quarter = min(quarters, key=quarters.get)

        return {
            "年度总额": f"¥{total:,}",
            "最高销售额季度": f"{max_quarter} (¥{quarters[max_quarter]:,})",
            "最低销售额季度": f"{min_quarter} (¥{quarters[min_quarter]:,})",
            **ratios,
        }


# ══════════════════════════════════════════════════════════════════════════════
# 具体子类二：CSVDataMiner — CSV 数据挖掘器
# ══════════════════════════════════════════════════════════════════════════════

class CSVDataMiner(DataMiner):
    """
    CSV 数据挖掘器

    模拟从 CSV 文件中提取、解析和分析数据。
    CSV 解析相对简单，使用 Python 内置的 csv 模块即可处理。
    """

    def __init__(self):
        """初始化 CSV 挖掘器，设置默认编码"""
        super().__init__()
        self._encoding = "utf-8"  # 默认编码

    # ── 覆盖具体方法：实现 CSV 特有的文件操作 ────────────────────────────

    def open_file(self, path: str) -> None:
        """
        打开 CSV 文件

        CSV 文件通常需要指定编码，这里模拟检测编码和打开过程。
        """
        print(f"  → [CSV] 检测文件编码: {self._encoding}")
        print(f"  → [CSV] 打开 CSV 文件: {path}")

    def close_file(self) -> None:
        """关闭 CSV 文件"""
        print(f"  → [CSV] 关闭 CSV 文件")

    # ── 覆盖钩子方法：CSV 挖掘器默认不发送报告 ────────────────────────────

    def should_send_report(self) -> bool:
        """
        钩子方法：CSV 数据挖掘默认不发送报告

        演示钩子方法的使用 —— CSV 数据挖掘常用于内部ETL流程，
        不需要发送邮件报告。
        """
        return False

    # ── 实现抽象方法 ──────────────────────────────────────────────────────

    def extract_data(self) -> str:
        """
        从 CSV 中提取原始文本数据

        模拟读取 CSV 文件内容。
        实际场景中可直接使用 open() 读取文件。

        Returns:
            CSV 格式的字符串
        """
        print(f"  → [CSV] 读取 CSV 文件内容...")
        return (
            "姓名,部门,工资,入职年份\n"
            "张三,技术部,15000,2020\n"
            "李四,市场部,12000,2019\n"
            "王五,技术部,18000,2018\n"
            "赵六,人事部,13000,2021\n"
            "孙七,市场部,11000,2022\n"
            "周八,技术部,20000,2017"
        )

    def parse_data(self) -> List[Dict[str, Any]]:
        """
        解析 CSV 数据

        使用 Python 内置 csv 模块将 CSV 字符串解析为字典列表。
        这是标准的结构化数据解析方式。

        Returns:
            包含每行数据的字典列表
        """
        print(f"  → [CSV] 用 csv.DictReader 解析数据...")

        reader = csv.DictReader(io.StringIO(self._raw_data))
        return [dict(row) for row in reader]

    def analyze_data(self) -> Dict[str, Any]:
        """
        分析 CSV 人事数据

        计算部门人数分布、平均工资、最高/最低工资等。

        Returns:
            包含人事分析结果的字典
        """
        print(f"  → [CSV] 分析人事数据...")

        data = self._parsed_data

        # 按部门分组
        departments: Dict[str, List[int]] = {}
        for row in data:
            dept = row["部门"]
            salary = int(row["工资"])
            if dept not in departments:
                departments[dept] = []
            departments[dept].append(salary)

        # 计算每个部门的统计信息
        dept_stats = {}
        for dept, salaries in departments.items():
            dept_stats[dept] = {
                "人数": len(salaries),
                "平均工资": f"¥{sum(salaries) / len(salaries):,.0f}",
                "最高工资": f"¥{max(salaries):,}",
            }

        # 全局统计
        all_salaries = [int(row["工资"]) for row in data]
        return {
            "总人数": len(all_salaries),
            "部门统计": dept_stats,
            "整体平均工资": f"¥{sum(all_salaries) / len(all_salaries):,.0f}",
            "最高工资": f"¥{max(all_salaries):,}",
            "最低工资": f"¥{min(all_salaries):,}",
        }


# ══════════════════════════════════════════════════════════════════════════════
# 具体子类三：JSONDataMiner — JSON 数据挖掘器
# ══════════════════════════════════════════════════════════════════════════════

class JSONDataMiner(DataMiner):
    """
    JSON 数据挖掘器

    模拟从 JSON 文件中提取、解析和分析数据。
    JSON 是现代 API 和数据交换中最常见的格式之一，
    使用 Python 内置的 json 模块即可轻松处理。
    """

    def __init__(self):
        """初始化 JSON 挖掘器"""
        super().__init__()
        self._file_size = 0  # 模拟文件大小

    # ── 覆盖具体方法：实现 JSON 特有的文件操作 ────────────────────────────

    def open_file(self, path: str) -> None:
        """
        打开 JSON 文件

        JSON 文件通常较小，但有时需要流式处理大型 JSON。
        """
        print(f"  → [JSON] 检查 JSON 文件格式...")
        print(f"  → [JSON] 打开 JSON 文件: {path}")
        self._file_size = 2048  # 模拟文件大小（字节）

    def close_file(self) -> None:
        """关闭 JSON 文件"""
        print(f"  → [JSON] 关闭 JSON 文件（已读取 {self._file_size} 字节）")

    def send_report(self) -> None:
        """
        发送 JSON 数据分析报告（覆盖默认实现）

        JSON 挖掘器以 API 格式输出报告，适用于微服务架构。
        """
        print(f"  → [JSON] 通过 REST API 发送报告: {json.dumps(self._analysis_result, ensure_ascii=False, indent=2)}")

    # ── 实现抽象方法 ──────────────────────────────────────────────────────

    def extract_data(self) -> str:
        """
        从 JSON 文件中提取原始文本

        返回一个 JSON 字符串，模拟从文件中读取。
        """
        print(f"  → [JSON] 读取 JSON 文件内容...")
        return json.dumps({
            "服务器": "web-server-01",
            "监控时间": "2024-12-01T10:00:00Z",
            "CPU使用率": 72.5,
            "内存使用率": 65.3,
            "磁盘使用率": 48.2,
            "活跃连接数": 1250,
            "请求数/秒": 340,
            "错误率": 0.02,
            "平均响应时间_ms": 120,
        }, ensure_ascii=False)

    def parse_data(self) -> Dict[str, Any]:
        """
        解析 JSON 数据

        使用 json.loads() 将 JSON 字符串解析为 Python 字典。
        这是最直接的结构化数据解析方式。

        Returns:
            JSON 解析后的字典
        """
        print(f"  → [JSON] 用 json.loads() 解析数据...")
        return json.loads(self._raw_data)

    def analyze_data(self) -> Dict[str, Any]:
        """
        分析 JSON 监控数据

        对服务器监控指标进行健康评估。
        根据 CPU、内存、错误率等指标判断服务器状态。

        Returns:
            包含健康评估的字典
        """
        print(f"  → [JSON] 分析服务器监控指标...")

        d = self._parsed_data

        # 健康检查逻辑
        issues = []
        if d["CPU使用率"] > 80:
            issues.append("⚠ CPU 使用率过高")
        if d["内存使用率"] > 80:
            issues.append("⚠ 内存使用率过高")
        if d["错误率"] > 1.0:
            issues.append("⚠ 错误率超标")
        if d["平均响应时间_ms"] > 500:
            issues.append("⚠ 响应时间过长")

        status = "健康 ✓" if not issues else f"异常 ✗ ({'; '.join(issues)})"

        return {
            "服务器": d["服务器"],
            "监控时间": d["监控时间"],
            "状态": status,
            "资源使用": {
                "CPU": f"{d['CPU使用率']}%",
                "内存": f"{d['内存使用率']}%",
                "磁盘": f"{d['磁盘使用率']}%",
            },
            "流量指标": {
                "活跃连接": d["活跃连接数"],
                "QPS": d["请求数/秒"],
                "平均响应时间": f"{d['平均响应时间_ms']}ms",
            },
        }


# ══════════════════════════════════════════════════════════════════════════════
# 演示入口
# ══════════════════════════════════════════════════════════════════════════════

def demo():
    """
    演示模板方法模式

    展示三种不同的数据挖掘器如何共享同一算法骨架（mine()），
    但在各个步骤中表现出各自独特的行为。
    同时演示钩子方法如何控制可选步骤。
    """
    print("=" * 60)
    print("  模板方法模式（Template Method Pattern）演示")
    print("=" * 60)

    # ── 演示一：CSV 数据挖掘 ──
    print("\n" + "=" * 60)
    print("  【演示一】CSVDataMiner — 挖掘 CSV 人事数据")
    print("  特点：钩子方法跳过发送报告步骤")
    print("=" * 60)
    csv_miner = CSVDataMiner()
    csv_result = csv_miner.mine("员工数据.csv")
    print(f"\n► 最终结果:\n{json.dumps(csv_result['analysis_result'], ensure_ascii=False, indent=2)}")

    # ── 演示二：PDF 数据挖掘 ──
    print("\n" + "=" * 60)
    print("  【演示二】PDFDataMiner — 挖掘 PDF 销售报告")
    print("  特点：覆盖了 open_file/close_file 方法")
    print("=" * 60)
    pdf_miner = PDFDataMiner()
    pdf_result = pdf_miner.mine("销售报告.pdf")
    print(f"\n► 最终结果:\n{json.dumps(pdf_result['analysis_result'], ensure_ascii=False, indent=2)}")

    # ── 演示三：JSON 数据挖掘 ──
    print("\n" + "=" * 60)
    print("  【演示三】JSONDataMiner — 挖掘 JSON 服务器监控数据")
    print("  特点：覆盖了 send_report 方法，使用 REST API 输出")
    print("=" * 60)
    json_miner = JSONDataMiner()
    json_result = json_miner.mine("服务器监控.json")
    print(f"\n► 最终结果:\n{json.dumps(json_result['analysis_result'], ensure_ascii=False, indent=2)}")

    # ── 步骤对比 ──
    print("\n" + "=" * 60)
    print("  【算法骨架对比】三种 Miner 的执行步骤")
    print("=" * 60)
    all_results = [csv_result, pdf_result, json_result]
    for r in all_results:
        print(f"\n◆ {r['miner']}:")
        for step in r["steps"]:
            print(f"    {step}")


if __name__ == "__main__":
    demo()
