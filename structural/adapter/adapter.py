"""
适配器模式 (Adapter Pattern) — Python 实现

将一个类的接口转换成客户端期望的另一个接口。
适配器让原本由于接口不兼容而无法合作的类可以一起工作。

比喻：出国旅行时，美标插头(110V)无法直接插入欧标插座(220V)，
      需要一个"电源转换适配器"在中间做转换。

本文件实现了三种适配器方案：
  1. 对象适配器 (组合) —— 推荐
  2. 类适配器   (多继承)
  3. 实际案例：CSV 阅读器适配为统一 ReportReader 接口
"""

import csv
import io
import json
from abc import ABC, abstractmethod
from typing import Any, Dict, List


# ══════════════════════════════════════════════════════════════════════════════
# 场景一：电源插头适配 (电压转换隐喻)
# 美标设备：110V 电压，两扁脚插头
# 欧标插座：220V 电压，两圆脚接口
# ══════════════════════════════════════════════════════════════════════════════


# --- 被适配者 (Adaptee)：美标插头 / 美标设备 ---

class USPlug:
    """美标插头：输出 110V 电压，使用扁平插脚"""

    def provide_power(self) -> str:
        """美标设备供电方法"""
        return "⚡ 110V 美标电源 — 扁平插脚"


class USDevice:
    """使用美标插头的电器"""

    def __init__(self, name: str):
        self._name = name

    def power_on(self, power_supply: str) -> str:
        """设备接受电源并启动"""
        return f"📻 {self._name} 使用 [{power_supply}] 启动运行"


# --- 目标接口 (Target)：欧标插座期望的接口 ---

class EUSocketInterface(ABC):
    """欧标插座接口：所有欧标插座都应实现此接口"""

    @abstractmethod
    def supply_220v(self) -> str:
        """提供 220V 欧标电源，圆脚接口"""
        ...


class EUSocket(EUSocketInterface):
    """具体的欧标插座实现"""

    def supply_220v(self) -> str:
        return "⚡ 220V 欧标电源 — 圆形插脚"


# --- 对象适配器 (Object Adapter) ---
# 通过组合（持有 Adaptee 实例）实现适配
# 这是推荐的方式，因为：
#   a) 更灵活 —— 可以适配 Adaptee 及其所有子类
#   b) 更安全 —— 不暴露 Adaptee 的内部细节
#   c) 遵循"组合优于继承"原则

class USPlugToEUSocketAdapter(EUSocketInterface):
    """
    美标插头 → 欧标插座 适配器 (对象适配器)

    组合一个 USPlug 实例，对外暴露 EUSocketInterface 接口。
    内部完成 110V → 220V 的电压"转换"逻辑。
    """

    def __init__(self, us_plug: USPlug):
        self._us_plug = us_plug  # 组合：持有 Adaptee 对象

    def supply_220v(self) -> str:
        """
        将美标 110V 电源"转换"为欧标 220V 电源

        实际逻辑：
          1. 调用被适配对象的方法获取 110V 电源
          2. 在适配器内部做转换（电压升压 + 插脚转换）
          3. 返回符合目标接口的 220V 电源
        """
        us_power = self._us_plug.provide_power()
        # 模拟电压转换：将 110V 描述转为 220V 描述
        adapted_power = us_power.replace("110V", "220V").replace("扁平", "圆形")
        return f"{adapted_power} (经适配器升压转换)"


# --- 类适配器 (Class Adapter) ---
# 通过多继承同时继承 Target 接口和 Adaptee 实现
# Python 支持多继承，因此可以实现类适配器
# 注意：类适配器在单继承语言（如 Java）中不可行

class USPlugToEUSocketClassAdapter(EUSocketInterface, USPlug):
    """
    美标插头 → 欧标插座 适配器 (类适配器)

    通过多继承同时获得：
      - EUSocketInterface：目标接口规范
      - USPlug：被适配者的实现

    缺点：与具体 Adaptee 类绑定，不如对象适配器灵活。
    """

    def supply_220v(self) -> str:
        """
        重写目标接口方法，内部调用继承自 USPlug 的方法
        """
        us_power = self.provide_power()  # 继承自 USPlug
        adapted_power = us_power.replace("110V", "220V").replace("扁平", "圆形")
        return f"{adapted_power} (经类适配器升压转换)"


# ══════════════════════════════════════════════════════════════════════════════
# 场景二：实际案例 —— 遗留 CSV 阅读器适配为统一报告接口
#
# 背景：公司有一个遗留的 CSV 报告系统，现在新架构统一使用 JSON。
#       不能修改遗留代码（可能来自第三方库或已被广泛使用），
#       但需要让它能像新的 JSON Reader 一样工作。
# ══════════════════════════════════════════════════════════════════════════════


# --- 目标接口 (Target)：新的统一报告阅读器接口 ---

class ReportReader(ABC):
    """统一的报告阅读器接口 — 新架构的标准"""

    @abstractmethod
    def read(self) -> Dict[str, Any]:
        """读取报告并返回标准化字典格式"""
        ...

    @abstractmethod
    def get_headers(self) -> List[str]:
        """获取报告的列标题"""
        ...

    @abstractmethod
    def get_row_count(self) -> int:
        """获取报告的行数"""
        ...


# --- 已有的目标接口实现：JSON 阅读器 ---

class JSONReportReader(ReportReader):
    """JSON 格式报告阅读器 — 新架构的原生实现"""

    def __init__(self, json_data: str):
        self._data = json.loads(json_data)

    def read(self) -> Dict[str, Any]:
        return self._data

    def get_headers(self) -> List[str]:
        if isinstance(self._data, dict):
            return list(self._data.keys())
        return []

    def get_row_count(self) -> int:
        if isinstance(self._data, list):
            return len(self._data)
        if isinstance(self._data, dict):
            return 1
        return 0


# --- 被适配者 (Adaptee)：遗留 CSV 阅读器 ---

class LegacyCSVReader:
    """
    遗留的 CSV 报告阅读器 — 不能修改的旧代码

    接口与新的 ReportReader 完全不兼容：
      - 返回的是嵌套 list，而非 dict
      - 方法名不同（parse / get_column_names / count_records）
      - 直接传文件路径而非数据字符串
    """

    def __init__(self, file_path: str):
        self._file_path = file_path
        self._raw_data: List[List[str]] = []
        self._headers: List[str] = []

    def parse(self) -> List[List[str]]:
        """解析 CSV 文件，返回二维列表"""
        with open(self._file_path, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            self._raw_data = list(reader)
        if self._raw_data:
            self._headers = self._raw_data[0]
        return self._raw_data

    def get_column_names(self) -> List[str]:
        """获取列名 — 遗留接口的方法名"""
        return self._headers

    def count_records(self) -> int:
        """获取记录数（不含表头） — 遗留接口的方法名"""
        return max(0, len(self._raw_data) - 1)


# --- CSV → ReportReader 适配器 ---

class CSVToReportReaderAdapter(ReportReader):
    """
    遗留 CSV 阅读器 → 统一 ReportReader 接口 适配器

    使用对象适配器方式（组合）：
      - 持有 LegacyCSVReader 实例
      - 将旧的接口调用翻译为新的 ReportReader 接口

    这展示了适配器模式的核心价值：
      让不可修改的遗留代码融入新架构，无需改动原有代码。
    """

    def __init__(self, legacy_reader: LegacyCSVReader):
        self._legacy = legacy_reader
        self._legacy.parse()

    def read(self) -> Dict[str, Any]:
        """
        将 CSV 二维列表转换为标准化 dict 格式

        转换逻辑：
          旧格式: [['姓名','年龄'], ['张三','28'], ['李四','35']]
          新格式: {'headers': [...], 'records': [{...}, {...}]}
        """
        raw = self._legacy._raw_data
        if not raw:
            return {"headers": [], "records": []}

        headers = raw[0]
        records = []
        for row in raw[1:]:
            record = {}
            for i, header in enumerate(headers):
                record[header] = row[i] if i < len(row) else None
            records.append(record)

        return {"headers": headers, "records": records}

    def get_headers(self) -> List[str]:
        """适配：将遗留的 get_column_names() 映射到新接口"""
        return self._legacy.get_column_names()

    def get_row_count(self) -> int:
        """适配：将遗留的 count_records() 映射到新接口"""
        return self._legacy.count_records()


# --- 内存 CSV 阅读器 (用于内存中 CSV 字符串) ---

class InMemoryCSVReader(LegacyCSVReader):
    """支持从字符串解析 CSV 的变体，用于测试（无需实际文件）"""

    def __init__(self, csv_content: str):
        self._csv_content = csv_content
        self._raw_data: List[List[str]] = []
        self._headers: List[str] = []

    def parse(self) -> List[List[str]]:
        reader = csv.reader(io.StringIO(self._csv_content))
        self._raw_data = list(reader)
        if self._raw_data:
            self._headers = self._raw_data[0]
        return self._raw_data


# ══════════════════════════════════════════════════════════════════════════════
# 辅助函数：展示适配器工作流程
# ══════════════════════════════════════════════════════════════════════════════


def demonstrate_power_adapter() -> None:
    """演示电源适配器的工作流程"""
    print("=" * 60)
    print("🔌 电源适配器模式演示")
    print("=" * 60)

    # 不使用适配器：美标设备无法接入欧标插座
    us_plug = USPlug()
    print(f"\n1. 美标插头直接供电: {us_plug.provide_power()}")

    eu_socket = EUSocket()
    print(f"2. 欧标插座直接供电: {eu_socket.supply_220v()}")

    # 使用【对象适配器】让美标设备接入欧标插座
    print("\n--- 对象适配器 (组合方式) ---")
    adapter = USPlugToEUSocketAdapter(us_plug)
    adapted_power = adapter.supply_220v()
    print(f"3. 通过对象适配器转换: {adapted_power}")

    us_device = USDevice("美国咖啡机")
    print(f"4. {us_device.power_on(adapted_power)}")

    # 使用【类适配器】
    print("\n--- 类适配器 (多继承方式) ---")
    class_adapter = USPlugToEUSocketClassAdapter()
    adapted_power = class_adapter.supply_220v()
    print(f"5. 通过类适配器转换: {adapted_power}")
    print(f"6. {us_device.power_on(adapted_power)}")

    print()


def demonstrate_csv_adapter() -> None:
    """演示 CSV 阅读器适配器的工作流程"""
    print("=" * 60)
    print("📊 CSV → ReportReader 适配器模式演示")
    print("=" * 60)

    # 模拟遗留 CSV 数据
    csv_content = (
        "姓名,年龄,城市\n"
        "张三,28,北京\n"
        "李四,35,上海\n"
        "王五,42,深圳\n"
    )

    # 遗留方式调用
    legacy_reader = InMemoryCSVReader(csv_content)
    legacy_reader.parse()
    print(f"\n【遗留接口调用】")
    print(f"  列名: {legacy_reader.get_column_names()}")
    print(f"  记录数: {legacy_reader.count_records()}")

    # 通过适配器使用新的统一接口
    adapter = CSVToReportReaderAdapter(legacy_reader)
    print(f"\n【通过适配器 → 统一接口调用】")
    print(f"  表头: {adapter.get_headers()}")
    print(f"  行数: {adapter.get_row_count()}")
    print(f"  数据: {adapter.read()}")

    print()


if __name__ == "__main__":
    demonstrate_power_adapter()
    demonstrate_csv_adapter()
