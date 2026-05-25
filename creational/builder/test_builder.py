"""
Builder 模式的测试用例。

测试覆盖：
  1. GamingComputerBuilder — 验证游戏电脑各级别组件的规格正确性
  2. OfficeComputerBuilder — 验证办公电脑各级别组件的规格正确性
  3. ComputerDirector — 验证 Director 可以指挥不同 Builder 产出不同产品
  4. FluentComputerBuilder — 验证流式 Builder 的链式调用和最终产品正确性
  5. 边界场景 — 验证 FluentComputerBuilder 的参数校验
"""

import pytest
from creational.builder.builder import (
    Computer,
    ComputerBuilder,
    ComputerDirector,
    FluentComputerBuilder,
    GamingComputerBuilder,
    OfficeComputerBuilder,
)


class TestGamingComputerBuilder:
    """
    测试 GamingComputerBuilder 各部件规格。
    验证：游戏电脑的每个组件都应该符合高端配置预期。
    """

    def test_builds_gaming_cpu(self) -> None:
        """验证游戏电脑使用高端旗舰 CPU"""
        builder = GamingComputerBuilder()
        builder.set_cpu()
        computer = builder.get_result()
        assert computer.cpu == "Intel Core i9-14900K"

    def test_builds_gaming_ram(self) -> None:
        """验证游戏电脑配备 32GB 大内存"""
        builder = GamingComputerBuilder()
        builder.set_ram()
        computer = builder.get_result()
        assert computer.ram == 32

    def test_builds_gaming_storage(self) -> None:
        """验证游戏电脑使用 2TB 高速固态硬盘"""
        builder = GamingComputerBuilder()
        builder.set_storage()
        computer = builder.get_result()
        assert computer.storage == 2048

    def test_builds_gaming_gpu(self) -> None:
        """验证游戏电脑配备了独立高端显卡"""
        builder = GamingComputerBuilder()
        builder.set_gpu()
        computer = builder.get_result()
        assert computer.gpu == "NVIDIA GeForce RTX 4090"

    def test_builds_complete_gaming_computer(self) -> None:
        """
        验证完整构建的游戏电脑所有部件。
        模拟 Director 的完整构建流程，确保所有组件正确装配。
        """
        builder = GamingComputerBuilder()
        builder.set_cpu()
        builder.set_ram()
        builder.set_storage()
        builder.set_gpu()
        computer = builder.get_result()

        print("\n=== 游戏电脑配置 ===")
        print(computer.display())

        assert computer.cpu == "Intel Core i9-14900K"
        assert computer.ram == 32
        assert computer.storage == 2048
        assert computer.gpu == "NVIDIA GeForce RTX 4090"


class TestOfficeComputerBuilder:
    """
    测试 OfficeComputerBuilder 各部件规格。
    验证：办公电脑的每个组件都应该符合性价比配置预期。
    """

    def test_builds_office_cpu(self) -> None:
        """验证办公电脑使用中端能效 CPU"""
        builder = OfficeComputerBuilder()
        builder.set_cpu()
        computer = builder.get_result()
        assert computer.cpu == "Intel Core i5-13400"

    def test_builds_office_ram(self) -> None:
        """验证办公电脑配备 16GB 内存"""
        builder = OfficeComputerBuilder()
        builder.set_ram()
        computer = builder.get_result()
        assert computer.ram == 16

    def test_builds_office_storage(self) -> None:
        """验证办公电脑使用 512GB 固态硬盘"""
        builder = OfficeComputerBuilder()
        builder.set_storage()
        computer = builder.get_result()
        assert computer.storage == 512

    def test_builds_office_gpu(self) -> None:
        """验证办公电脑不使用独立显卡（集成显卡）"""
        builder = OfficeComputerBuilder()
        builder.set_gpu()
        computer = builder.get_result()
        assert computer.gpu is None

    def test_builds_complete_office_computer(self) -> None:
        """
        验证完整构建的办公电脑所有部件。
        确保办公电脑与游戏电脑在配置上有明显区分。
        """
        builder = OfficeComputerBuilder()
        builder.set_cpu()
        builder.set_ram()
        builder.set_storage()
        builder.set_gpu()
        computer = builder.get_result()

        print("\n=== 办公电脑配置 ===")
        print(computer.display())

        assert computer.cpu == "Intel Core i5-13400"
        assert computer.ram == 16
        assert computer.storage == 512
        assert computer.gpu is None


class TestComputerDirector:
    """
    测试 Director 指挥不同 Builder 的能力。
    核心验证：同一个 Director.construct() 流程对不同 Builder 产出不同的正确产品。
    """

    def test_director_builds_gaming_computer(self) -> None:
        """验证 Director 指挥 GamingComputerBuilder 产出正确配置的游戏电脑"""
        director = ComputerDirector(GamingComputerBuilder())
        computer = director.construct()

        print("\n=== Director 构建的游戏电脑 ===")
        print(computer.display())

        assert computer.cpu == "Intel Core i9-14900K"
        assert computer.ram == 32
        assert computer.storage == 2048
        assert computer.gpu == "NVIDIA GeForce RTX 4090"

    def test_director_builds_office_computer(self) -> None:
        """验证 Director 指挥 OfficeComputerBuilder 产出正确配置的办公电脑"""
        director = ComputerDirector(OfficeComputerBuilder())
        computer = director.construct()

        print("\n=== Director 构建的办公电脑 ===")
        print(computer.display())

        assert computer.cpu == "Intel Core i5-13400"
        assert computer.ram == 16
        assert computer.storage == 512
        assert computer.gpu is None

    def test_director_can_switch_builder(self) -> None:
        """
        验证 Director 可以在运行时切换 Builder。
        同一个 Director 实例，先建一台游戏电脑，再建一台办公电脑。
        """
        director = ComputerDirector(GamingComputerBuilder())

        gaming_pc = director.construct()
        assert gaming_pc.cpu == "Intel Core i9-14900K"

        # 切换 Builder 后重新构建
        director.change_builder(OfficeComputerBuilder())
        office_pc = director.construct()
        assert office_pc.cpu == "Intel Core i5-13400"

        print("\n=== 同一 Director 切换 Builder 构建的两台电脑 ===")
        print("--- 游戏电脑 ---")
        print(gaming_pc.display())
        print("--- 办公电脑 ---")
        print(office_pc.display())

    def test_director_minimal_build(self) -> None:
        """
        验证 Director 的精简构建流程。
        只装配 CPU 和 RAM，不装配存储和显卡。
        展示 Director 可以提供不同的构建"套餐"。
        """
        director = ComputerDirector(GamingComputerBuilder())
        computer = director.construct_minimal()

        print("\n=== Director 精简构建（仅 CPU + RAM）===")
        print(computer.display())

        assert computer.cpu == "Intel Core i9-14900K"
        assert computer.ram == 32
        # 未调用 set_storage 和 set_gpu，保持默认值
        assert computer.storage == 0
        assert computer.gpu is None


class TestFluentComputerBuilder:
    """
    测试流式 Builder 的链式调用能力。
    验证：所有 setter 支持链式调用，build() 产出正确的 Computer 对象。
    """

    def test_fluent_builds_gaming_computer(self) -> None:
        """验证流式 Builder 可以一步链式构建游戏电脑"""
        computer = (
            FluentComputerBuilder()
            .cpu("Intel Core i9-14900K")
            .ram(32)
            .storage(2048)
            .gpu("NVIDIA GeForce RTX 4090")
            .build()
        )

        print("\n=== 流式 Builder 构建的游戏电脑 ===")
        print(computer.display())

        assert computer.cpu == "Intel Core i9-14900K"
        assert computer.ram == 32
        assert computer.storage == 2048
        assert computer.gpu == "NVIDIA GeForce RTX 4090"

    def test_fluent_builds_office_computer(self) -> None:
        """验证流式 Builder 可以链式构建办公电脑（无独显）"""
        computer = (
            FluentComputerBuilder()
            .cpu("Intel Core i5-13400")
            .ram(16)
            .storage(512)
            .gpu(None)
            .build()
        )

        print("\n=== 流式 Builder 构建的办公电脑 ===")
        print(computer.display())

        assert computer.cpu == "Intel Core i5-13400"
        assert computer.ram == 16
        assert computer.storage == 512
        assert computer.gpu is None

    def test_fluent_builder_missing_required_fields_raises_error(self) -> None:
        """
        验证流式 Builder 的参数校验。
        如果必填字段（CPU、RAM、Storage）未设置或无效，build() 应抛出 ValueError。
        """
        # 未设置 CPU
        with pytest.raises(ValueError, match="CPU"):
            FluentComputerBuilder().ram(16).storage(512).build()

        # 设置了 RAM=0
        with pytest.raises(ValueError, match="内存"):
            FluentComputerBuilder().cpu("i5").ram(0).storage(512).build()

        # 未设置 Storage
        with pytest.raises(ValueError, match="存储"):
            FluentComputerBuilder().cpu("i5").ram(16).storage(0).build()

    def test_fluent_builder_is_reusable(self) -> None:
        """验证流式 Builder 不可复用（每次 build() 后状态保留，设计如此）"""
        builder = FluentComputerBuilder().cpu("AMD Ryzen 5").ram(32).storage(1024)

        pc1 = builder.build()
        # 同一个 builder 再次调用 build() 产出相同配置
        pc2 = builder.build()

        assert pc1.cpu == pc2.cpu
        assert pc1.ram == pc2.ram
        assert pc1.storage == pc2.storage


class TestComputerProduct:
    """
    测试 Computer dataclass 的基本功能。
    """

    def test_display_formatting(self) -> None:
        """验证 Computer.display() 输出的格式正确性"""
        computer = Computer(cpu="Test CPU", ram=8, storage=256, gpu=None)
        output = computer.display()

        assert "Test CPU" in output
        assert "8 GB" in output
        assert "256 GB" in output
        assert "集成显卡" in output

    def test_equality(self) -> None:
        """验证 dataclass 自动生成的 __eq__ 方法"""
        a = Computer(cpu="A", ram=16, storage=512, gpu="RTX 3060")
        b = Computer(cpu="A", ram=16, storage=512, gpu="RTX 3060")
        c = Computer(cpu="B", ram=16, storage=512, gpu="RTX 3060")

        assert a == b
        assert a != c
