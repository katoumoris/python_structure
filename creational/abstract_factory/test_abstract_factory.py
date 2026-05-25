"""
抽象工厂模式 — pytest 测试文件
================================

测试覆盖以下模式特性：
  1. 具体工厂必须创建正确的具体产品（产品族一致性）
  2. 切换工厂能产生不同的产品族（运行时替换）
  3. 所有产品都实现了正确的抽象接口（类型安全）
  4. 工厂注册表能正确查找和实例化工厂
  5. 动态注册新工厂的可扩展性
"""

import pytest
from creational.abstract_factory.abstract_factory import (
    # 抽象接口
    Button,
    Checkbox,
    GUIFactory,
    # 具体产品
    WinButton,
    MacButton,
    WinCheckbox,
    MacCheckbox,
    # 具体工厂
    WinFactory,
    MacFactory,
    # 客户端
    Application,
    # 工厂注册表
    get_factory,
    register_factory,
    _factory_registry,
)


# ╔══════════════════════════════════════════════════════════════════╗
# ║   测试组 1：验证 WinFactory 创建正确的 Windows 产品族              ║
# ║   测试"一个具体工厂创建的所有产品属于同一产品族"这一核心约束        ║
# ╚══════════════════════════════════════════════════════════════════╝

class TestWinFactory:
    """验证 Windows 工厂的产品族一致性"""

    def test_creates_win_button(self):
        """
        验证 WinFactory.create_button() 返回 WinButton 实例。
        这保证了 Windows 工厂只创建 Windows 风格按钮。
        """
        factory = WinFactory()
        button = factory.create_button()
        assert isinstance(button, WinButton), (
            f"期望 WinButton 实例，实际得到 {type(button).__name__}"
        )
        assert button.render() == "[Windows 风格按钮] 渲染完成"

    def test_creates_win_checkbox(self):
        """
        验证 WinFactory.create_checkbox() 返回 WinCheckbox 实例。
        这保证了 Windows 工厂只创建 Windows 风格复选框。
        """
        factory = WinFactory()
        checkbox = factory.create_checkbox()
        assert isinstance(checkbox, WinCheckbox), (
            f"期望 WinCheckbox 实例，实际得到 {type(checkbox).__name__}"
        )
        assert checkbox.render() == "[Windows 风格复选框] ✓ 渲染完成"

    def test_all_products_from_same_family(self):
        """
        验证同一个工厂创建的所有产品属于同一产品族。
        这是抽象工厂模式的核心保证：一个工厂产出的产品相互兼容。
        """
        factory = WinFactory()
        button = factory.create_button()
        checkbox = factory.create_checkbox()

        assert isinstance(button, WinButton)
        assert isinstance(checkbox, WinCheckbox)
        print(f"✅ WinFactory 产品族: {button.render()}, {checkbox.render()}")


# ╔══════════════════════════════════════════════════════════════════╗
# ║   测试组 2：验证 MacFactory 创建正确的 macOS 产品族                ║
# ║   与测试组 1 对称，确保两个工厂各自产出独立的产品族                  ║
# ╚══════════════════════════════════════════════════════════════════╝

class TestMacFactory:
    """验证 macOS 工厂的产品族一致性"""

    def test_creates_mac_button(self):
        factory = MacFactory()
        button = factory.create_button()
        assert isinstance(button, MacButton), (
            f"期望 MacButton 实例，实际得到 {type(button).__name__}"
        )
        assert button.render() == "[macOS 风格按钮] 渲染完成"

    def test_creates_mac_checkbox(self):
        factory = MacFactory()
        checkbox = factory.create_checkbox()
        assert isinstance(checkbox, MacCheckbox), (
            f"期望 MacCheckbox 实例，实际得到 {type(checkbox).__name__}"
        )
        assert checkbox.render() == "[macOS 风格复选框] ✓ 渲染完成"

    def test_all_products_from_same_family(self):
        factory = MacFactory()
        button = factory.create_button()
        checkbox = factory.create_checkbox()

        assert isinstance(button, MacButton)
        assert isinstance(checkbox, MacCheckbox)
        print(f"✅ MacFactory 产品族: {button.render()}, {checkbox.render()}")


# ╔══════════════════════════════════════════════════════════════════╗
# ║   测试组 3：验证切换工厂产生不同产品族                            ║
# ║   这是抽象工厂模式的关键价值：运行时替换整个产品族                  ║
# ╚══════════════════════════════════════════════════════════════════╝

class TestFactorySwitching:
    """验证运行时切换工厂的能力"""

    def test_switch_from_win_to_mac(self):
        """
        验证：先使用 WinFactory，再切换到 MacFactory，
        客户端代码完全不变，但产品族发生了切换。
        这展示了抽象工厂模式的"产品族整体替换"能力。
        """
        # 使用 Windows 工厂
        app = Application(WinFactory())
        app.build_ui()
        assert isinstance(app.button, WinButton)
        assert isinstance(app.checkbox, WinCheckbox)
        print(f"  切换前: {app.button.render()}")
        print(f"  切换前: {app.checkbox.render()}")

        # 切换到 macOS 工厂 —— 客户端代码零修改
        app = Application(MacFactory())
        app.build_ui()
        assert isinstance(app.button, MacButton)
        assert isinstance(app.checkbox, MacCheckbox)
        print(f"  切换后: {app.button.render()}")
        print(f"  切换后: {app.checkbox.render()}")

    def test_different_factories_produce_different_classes(self):
        """
        验证两个不同工厂创建的产品确实是不同的具体类。
        如果两个工厂返回相同类的实例，说明模式实现有误。
        """
        win_button = WinFactory().create_button()
        mac_button = MacFactory().create_button()

        assert type(win_button) is not type(mac_button), (
            f"不同工厂应该创建不同的具体产品类，"
            f"但两者都是 {type(win_button).__name__}"
        )
        print(f"  WinFactory 按钮类型: {type(win_button).__name__}")
        print(f"  MacFactory 按钮类型: {type(mac_button).__name__}")


# ╔══════════════════════════════════════════════════════════════════╗
# ║   测试组 4：验证所有产品实现了正确的抽象接口（isinstance 检查）    ║
# ║   确保类型系统完整性，不破坏 Liskov 替换原则                       ║
# ╚══════════════════════════════════════════════════════════════════╝

class TestProductInterfaces:
    """验证产品的类型层级结构"""

    @pytest.mark.parametrize("product", [
        WinButton(),
        MacButton(),
    ])
    def test_buttons_implement_button_interface(self, product):
        """
        验证所有按钮产品都实现了 Button 抽象接口。
        确保客户端可以通过 Button 类型安全地使用任何具体按钮。
        """
        assert isinstance(product, Button), (
            f"{type(product).__name__} 必须实现 Button 接口"
        )

    @pytest.mark.parametrize("product", [
        WinCheckbox(),
        MacCheckbox(),
    ])
    def test_checkboxes_implement_checkbox_interface(self, product):
        """验证所有复选框产品都实现了 Checkbox 抽象接口"""
        assert isinstance(product, Checkbox), (
            f"{type(product).__name__} 必须实现 Checkbox 接口"
        )

    def test_factories_implement_guifactory_interface(self):
        """验证所有具体工厂都实现了 GUIFactory 抽象接口"""
        for factory in [WinFactory(), MacFactory()]:
            assert isinstance(factory, GUIFactory), (
                f"{type(factory).__name__} 必须实现 GUIFactory 接口"
            )


# ╔══════════════════════════════════════════════════════════════════╗
# ║   测试组 5：验证工厂注册表（Pythonic dict 映射）                   ║
# ║   测试 get_factory() 和 register_factory() 函数                  ║
# ╚══════════════════════════════════════════════════════════════════╝

class TestFactoryRegistry:
    """验证工厂注册表的查找和扩展功能"""

    def test_get_factory_returns_correct_factory_type(self):
        """
        验证 get_factory() 根据键名返回正确的工厂实例。
        这展示了 Python 中 dict 映射替代 switch 语句的优雅模式。
        """
        win_factory = get_factory("windows")
        assert isinstance(win_factory, WinFactory), (
            f"'windows' 键应返回 WinFactory，实际返回 {type(win_factory).__name__}"
        )

        mac_factory = get_factory("mac")
        assert isinstance(mac_factory, MacFactory), (
            f"'mac' 键应返回 MacFactory，实际返回 {type(mac_factory).__name__}"
        )

    def test_get_factory_unknown_key_raises_keyerror(self):
        """
        验证传入未知的操作系统类型时抛出 KeyError。
        好的错误消息帮助调用者快速定位问题。
        """
        with pytest.raises(KeyError, match="不支持的操作系统类型"):
            get_factory("linux")

    def test_register_new_factory(self):
        """
        验证 register_factory() 允许动态扩展工厂注册表。
        这是开闭原则的体现：无需修改 get_factory() 就能支持新平台。
        """

        class LinuxButton(Button):
            def render(self) -> str:
                return "[Linux 风格按钮] 渲染完成"

        class LinuxCheckbox(Checkbox):
            def render(self) -> str:
                return "[Linux 风格复选框] ✓ 渲染完成"

        class LinuxFactory(GUIFactory):
            def create_button(self) -> Button:
                return LinuxButton()

            def create_checkbox(self) -> Checkbox:
                return LinuxCheckbox()

        # 动态注册新工厂
        register_factory("linux", LinuxFactory)

        # 验证注册表已更新
        linux_factory = get_factory("linux")
        assert isinstance(linux_factory, LinuxFactory)

        button = linux_factory.create_button()
        assert button.render() == "[Linux 风格按钮] 渲染完成"
        print(f"✅ 动态注册成功: {button.render()}")

        # 清理：从注册表中移除以避免影响其他测试
        del _factory_registry["linux"]


# ╔══════════════════════════════════════════════════════════════════╗
# ║   测试组 6：验证客户端 Application 的完整性                        ║
# ║   测试 build_ui → render_ui 工作流和错误处理                      ║
# ╚══════════════════════════════════════════════════════════════════╝

class TestApplication:
    """验证客户端代码的完整工作流"""

    def test_build_and_render_ui(self):
        """
        验证完整的 build_ui → render_ui 工作流。
        确保：创建产品 → 渲染产品 整个流程无误。
        """
        app = Application(WinFactory())
        app.build_ui()
        # 不应抛出异常
        app.render_ui()
        print("✅ build_ui() → render_ui() 工作流正常")

    def test_render_without_build_raises_error(self):
        """
        验证在未调用 build_ui() 时直接调用 render_ui() 会抛出 RuntimeError。
        这是防御性编程的体现：确保客户端按正确的顺序使用 API。
        """
        app = Application(WinFactory())
        with pytest.raises(RuntimeError, match="请先调用 build_ui"):
            app.render_ui()
