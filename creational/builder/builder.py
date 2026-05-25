"""
建造者模式 (Builder Pattern) 实现

意图：将一个复杂对象的构建与其表示分离，使得同样的构建过程可以创建不同的表示。

本文件包含：
  1. Product — 待构建的复杂对象 (Computer)
  2. Builder 接口 — 定义构建各部分的抽象步骤 (ComputerBuilder)
  3. ConcreteBuilder — Builder 的具体实现 (GamingComputerBuilder, OfficeComputerBuilder)
  4. Director — 编排构建步骤的指挥者 (ComputerDirector)
  5. 流式/方法链 Builder — 另一种常见的 Builder 变体 (FluentComputerBuilder)
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


# ============================================================
# Product: 待构建的复杂对象
# ============================================================
@dataclass
class Computer:
    """
    计算机产品类 —— Builder 模式的最终产物。
    使用 dataclass 来减少样板代码，自动生成 __init__、__repr__ 等方法。
    属性含义：
      - cpu:        中央处理器型号
      - ram:        内存容量 (GB)
      - storage:    存储容量 (GB)
      - gpu:        显卡型号，None 表示使用集成显卡
    """
    cpu: str
    ram: int
    storage: int
    gpu: str | None = None

    def display(self) -> str:
        """
        以人类可读的格式返回计算机配置信息。
        """
        return (
            f"计算机配置:\n"
            f"  CPU:     {self.cpu}\n"
            f"  内存:    {self.ram} GB\n"
            f"  存储:    {self.storage} GB\n"
            f"  显卡:    {self.gpu or '集成显卡'}"
        )


# ============================================================
# Builder 接口: 定义构建各部分的抽象步骤
# ============================================================
class ComputerBuilder(ABC):
    """
    建造者抽象基类 (Builder)。
    声明了构建 Product 各部分所需的步骤接口。
    所有具体建造者都必须实现这些方法。
    这种设计的价值在于：客户端代码只需要依赖这个接口，
    而不需要知道具体建造者的实现细节。
    """

    @abstractmethod
    def set_cpu(self) -> None:
        """设置 CPU 型号"""

    @abstractmethod
    def set_ram(self) -> None:
        """设置内存容量"""

    @abstractmethod
    def set_storage(self) -> None:
        """设置存储容量"""

    @abstractmethod
    def set_gpu(self) -> None:
        """设置显卡型号"""

    @abstractmethod
    def get_result(self) -> Computer:
        """
        返回构建完成的 Product 对象。
        这是 Builder 模式的关键方法之一：
        它将内部累积的构建状态"封装"成一个不可变的 Product。
        """


# ============================================================
# ConcreteBuilder: 具体建造者实现
# ============================================================
class GamingComputerBuilder(ComputerBuilder):
    """
    游戏电脑建造者。
    负责组装一台高性能的游戏电脑 —— 高端 CPU、大内存、高速存储和独立显卡。
    所有组件规格在此建造者中"硬编码"，体现了"每种 Builder 对应一种产品变体"的思想。
    """

    def __init__(self) -> None:
        """初始化一个空的 Computer 对象作为构建中间态。"""
        self._computer: Computer | None = None
        self.reset()

    def reset(self) -> None:
        """
        重置构建状态，准备构建一台新的 Computer。
        这个方法使得同一个 Builder 实例可以被重复使用。
        """
        self._computer = Computer(cpu="", ram=0, storage=0)

    def set_cpu(self) -> None:
        """游戏电脑需要高性能多核 CPU"""
        self._computer.cpu = "Intel Core i9-14900K"

    def set_ram(self) -> None:
        """游戏电脑需要 32GB 大容量内存"""
        self._computer.ram = 32

    def set_storage(self) -> None:
        """游戏电脑需要 2TB NVMe 高速固态硬盘"""
        self._computer.storage = 2048

    def set_gpu(self) -> None:
        """游戏电脑必须配备独立显卡"""
        self._computer.gpu = "NVIDIA GeForce RTX 4090"

    def get_result(self) -> Computer:
        """
        返回构建完成的 Computer 对象，然后重置自身以备下次构建。
        这里采用"取出后重置"策略，防止外部代码持有 builder 内部引用。
        """
        result = self._computer
        self.reset()
        return result


class OfficeComputerBuilder(ComputerBuilder):
    """
    办公电脑建造者。
    负责组装一台性价比高的办公电脑 —— 主流 CPU、适中内存和存储、无独立显卡。
    与 GamingComputerBuilder 形成鲜明对比，展示"相同接口、不同产品"。
    """

    def __init__(self) -> None:
        self._computer: Computer | None = None
        self.reset()

    def reset(self) -> None:
        self._computer = Computer(cpu="", ram=0, storage=0)

    def set_cpu(self) -> None:
        """办公电脑使用能效比优秀的中端 CPU"""
        self._computer.cpu = "Intel Core i5-13400"

    def set_ram(self) -> None:
        """办公电脑 16GB 内存已足够应对日常办公"""
        self._computer.ram = 16

    def set_storage(self) -> None:
        """办公电脑 512GB 固态硬盘满足文档存储需求"""
        self._computer.storage = 512

    def set_gpu(self) -> None:
        """办公场景不需要独立显卡，使用集成显卡即可"""
        self._computer.gpu = None

    def get_result(self) -> Computer:
        result = self._computer
        self.reset()
        return result


# ============================================================
# Director: 编排构建步骤的指挥者
# ============================================================
class ComputerDirector:
    """
    指挥者 (Director)。
    封装了构建 Product 的步骤顺序和流程。
    Director 不直接创建 Product，而是通过 Builder 接口来间接完成。
    这使得 Director 可以与任意 ConcreteBuilder 配合使用，
    产生不同配置但在结构上一致的 Product。

    关键设计思想：
      - Director 只知道 Builder 接口，不依赖具体 Builder 类
      - 同一个 Director 可以指挥不同的 Builder 来生成不同变体
      - 客户端只需要选择合适的 Builder 并传给 Director 即可
    """

    def __init__(self, builder: ComputerBuilder) -> None:
        """
        初始化 Director，绑定一个具体建造者。

        Args:
            builder: 任意实现了 ComputerBuilder 接口的建造者实例
        """
        self._builder = builder

    def change_builder(self, builder: ComputerBuilder) -> None:
        """
        切换建造者。允许同一个 Director 实例在不同 Builder 之间切换。
        """
        self._builder = builder

    def construct(self) -> Computer:
        """
        执行构建流程，返回最终产品。

        构建顺序：CPU → RAM → Storage → GPU
        这个顺序是固定的，但每一步的具体行为取决于绑定的 Builder。
        这就是"将构建步骤与具体实现分离"的核心体现。
        """
        self._builder.set_cpu()
        self._builder.set_ram()
        self._builder.set_storage()
        self._builder.set_gpu()
        return self._builder.get_result()

    def construct_minimal(self) -> Computer:
        """
        最精简构建流程：只装配 CPU 和 RAM，省略存储和显卡。
        展示 Director 可以提供多种构建"套餐"，
        同一 Builder 可以按不同流程组装出不同配置的产品。
        """
        self._builder.set_cpu()
        self._builder.set_ram()
        return self._builder.get_result()


# ============================================================
# 流式 Builder (Fluent Builder / Method Chaining)
# ============================================================
class FluentComputerBuilder:
    """
    流式建造者 —— Builder 模式的另一种常见变体。
    通过方法链 (method chaining) 调用，使代码更简洁可读。
    - 每个 setter 方法返回 self，实现链式调用
    - 通过 build() 方法最终产出 Product
    - 不需要 Director，客户端直接编排构建步骤

    适用场景：
      - 构建步骤固定、不需要不同"套餐"时
      - 需要极致简洁的客户端代码时
      - 作为库的公开 API 时（用户友好）
    """

    def __init__(self) -> None:
        self._cpu: str = ""
        self._ram: int = 0
        self._storage: int = 0
        self._gpu: str | None = None

    def cpu(self, model: str) -> "FluentComputerBuilder":
        self._cpu = model
        return self

    def ram(self, gb: int) -> "FluentComputerBuilder":
        self._ram = gb
        return self

    def storage(self, gb: int) -> "FluentComputerBuilder":
        self._storage = gb
        return self

    def gpu(self, model: str | None) -> "FluentComputerBuilder":
        self._gpu = model
        return self

    def build(self) -> Computer:
        """
        产出最终 Computer 对象。
        在此处可以做参数校验，确保所有必填字段已设置。
        """
        if not self._cpu:
            raise ValueError("CPU 型号是必填项，请调用 .cpu() 设置")
        if self._ram <= 0:
            raise ValueError("内存必须大于 0 GB，请调用 .ram() 设置")
        if self._storage <= 0:
            raise ValueError("存储必须大于 0 GB，请调用 .storage() 设置")

        return Computer(
            cpu=self._cpu,
            ram=self._ram,
            storage=self._storage,
            gpu=self._gpu,
        )
