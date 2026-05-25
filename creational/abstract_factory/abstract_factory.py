"""
抽象工厂模式 (Abstract Factory Pattern) 实现
============================================

意图：提供一个创建一系列相关或相互依赖对象的接口，而无需指定它们具体的类。

本示例模拟跨平台 GUI 组件库：同一套 UI 组件（Button、Checkbox）在不同操作系统
（Windows、macOS）上有不同的外观和行为。

角色划分：
  抽象产品   — Button, Checkbox（定义产品接口）
  具体产品   — WinButton, MacButton, WinCheckbox, MacCheckbox
  抽象工厂   — GUIFactory（声明创建抽象产品的接口）
  具体工厂   — WinFactory, MacFactory（实现创建具体产品的操作）
  客户端     — Application（通过抽象工厂使用产品，不依赖具体类）
"""

from abc import ABC, abstractmethod
from typing import Dict, Type


# ╔══════════════════════════════════════════════════════════════════╗
# ║                    抽象产品 (Abstract Products)                    ║
# ╚══════════════════════════════════════════════════════════════════╝

class Button(ABC):
    """
    抽象产品：按钮接口
    所有具体按钮类必须实现 render() 方法。
    """

    @abstractmethod
    def render(self) -> str:
        """渲染按钮，返回描述字符串"""
        pass


class Checkbox(ABC):
    """
    抽象产品：复选框接口
    所有具体复选框类必须实现 render() 方法。
    """

    @abstractmethod
    def render(self) -> str:
        """渲染复选框，返回描述字符串"""
        pass


# ╔══════════════════════════════════════════════════════════════════╗
# ║                    具体产品 (Concrete Products)                   ║
# ╚══════════════════════════════════════════════════════════════════╝

class WinButton(Button):
    """
    具体产品：Windows 风格的按钮
    实现了 Button 抽象接口，提供 Windows 平台的外观。
    """

    def render(self) -> str:
        return "[Windows 风格按钮] 渲染完成"


class MacButton(Button):
    """
    具体产品：macOS 风格的按钮
    实现了 Button 抽象接口，提供 macOS 平台的外观。
    """

    def render(self) -> str:
        return "[macOS 风格按钮] 渲染完成"


class WinCheckbox(Checkbox):
    """
    具体产品：Windows 风格的复选框
    实现了 Checkbox 抽象接口，提供 Windows 平台的外观。
    """

    def render(self) -> str:
        return "[Windows 风格复选框] ✓ 渲染完成"


class MacCheckbox(Checkbox):
    """
    具体产品：macOS 风格的复选框
    实现了 Checkbox 抽象接口，提供 macOS 平台的外观。
    """

    def render(self) -> str:
        return "[macOS 风格复选框] ✓ 渲染完成"


# ╔══════════════════════════════════════════════════════════════════╗
# ║                    抽象工厂 (Abstract Factory)                     ║
# ╚══════════════════════════════════════════════════════════════════╝

class GUIFactory(ABC):
    """
    抽象工厂：GUI 工厂接口

    声明了一组工厂方法，每个方法负责创建一个抽象产品。
    子类（具体工厂）必须实现这些方法以返回同一产品族的具体产品。

    这种设计确保了：客户端通过同一个工厂创建的所有产品都是相互兼容的
    （即属于同一个操作系统风格）。
    """

    @abstractmethod
    def create_button(self) -> Button:
        """创建按钮产品"""
        pass

    @abstractmethod
    def create_checkbox(self) -> Checkbox:
        """创建复选框产品"""
        pass


# ╔══════════════════════════════════════════════════════════════════╗
# ║                    具体工厂 (Concrete Factories)                   ║
# ╚══════════════════════════════════════════════════════════════════╝

class WinFactory(GUIFactory):
    """
    具体工厂：Windows 工厂
    负责创建 Windows 风格的产品族（WinButton + WinCheckbox）。
    确保所有创建的产品都属于 Windows 产品族。
    """

    def create_button(self) -> Button:
        return WinButton()

    def create_checkbox(self) -> Checkbox:
        return WinCheckbox()


class MacFactory(GUIFactory):
    """
    具体工厂：macOS 工厂
    负责创建 macOS 风格的产品族（MacButton + MacCheckbox）。
    确保所有创建的产品都属于 macOS 产品族。
    """

    def create_button(self) -> Button:
        return MacButton()

    def create_checkbox(self) -> Checkbox:
        return MacCheckbox()


# ╔══════════════════════════════════════════════════════════════════╗
# ║                 客户端代码 (Client Code)                           ║
# ╚══════════════════════════════════════════════════════════════════╝

class Application:
    """
    客户端：应用程序

    通过抽象工厂 GUIFactory 来创建 UI 组件，完全不依赖具体产品类。
    这使得可以在运行时切换整个产品族（如从 Windows 风格切换到 macOS 风格），
    而无需修改任何客户端代码 —— 只需注入不同的工厂实例即可。

    依赖倒置原则的体现：
      Application 依赖的是抽象（GUIFactory, Button, Checkbox），
      而不是具体类（WinFactory, MacButton 等）。
    """

    def __init__(self, factory: GUIFactory) -> None:
        """
        构造函数接收一个抽象工厂实例。
        客户端不关心传入的是哪个具体工厂，只使用工厂的抽象接口。
        """
        self._factory = factory
        self._button: Button | None = None
        self._checkbox: Checkbox | None = None

    def build_ui(self) -> None:
        """使用工厂创建一组兼容的 UI 组件"""
        self._button = self._factory.create_button()
        self._checkbox = self._factory.create_checkbox()

    def render_ui(self) -> None:
        """渲染所有 UI 组件"""
        if self._button is None or self._checkbox is None:
            raise RuntimeError("请先调用 build_ui() 创建 UI 组件")
        print(self._button.render())
        print(self._checkbox.render())

    @property
    def button(self) -> Button | None:
        return self._button

    @property
    def checkbox(self) -> Checkbox | None:
        return self._checkbox


# ╔══════════════════════════════════════════════════════════════════╗
# ║          Pythonic 增强：工厂注册表 (Factory Registry)              ║
# ╚══════════════════════════════════════════════════════════════════╝

# 使用 dict 映射替代传统的 switch/if-else 工厂选择逻辑。
# 这是 Python 中一种优雅的模式：键 → 工厂类映射，按需查找并实例化。
#
# 优点：
#   - O(1) 查找，比 if-else 链更高效
#   - 易于扩展：新增平台只需在 dict 中添加一行
#   - 遵循开闭原则：对扩展开放，对修改关闭

_factory_registry: Dict[str, Type[GUIFactory]] = {
    "windows": WinFactory,
    "mac": MacFactory,
}


def get_factory(os_type: str) -> GUIFactory:
    """
    工厂提供函数：根据操作系统类型返回对应的具体工厂。

    通过 dict 映射实现工厂选择，避免了冗长的 if-elif-else 链。
    如果传入不支持的操作系统类型，抛出 KeyError 并给出清晰的错误提示。
    """
    factory_cls = _factory_registry.get(os_type)
    if factory_cls is None:
        available = ", ".join(_factory_registry.keys())
        raise KeyError(
            f"不支持的操作系统类型: '{os_type}'，"
            f"可用选项: {available}"
        )
    return factory_cls()


def register_factory(name: str, factory_cls: Type[GUIFactory]) -> None:
    """
    动态注册新的工厂类。
    允许在不修改源代码的情况下扩展支持新的操作系统平台，
    这是开闭原则（OCP）的体现。
    """
    _factory_registry[name] = factory_cls


# ╔══════════════════════════════════════════════════════════════════╗
# ║                         演示代码                                   ║
# ╚══════════════════════════════════════════════════════════════════╝

if __name__ == "__main__":
    print("=" * 60)
    print("抽象工厂模式 — 跨平台 GUI 组件演示")
    print("=" * 60)

    # 演示 1：使用 Windows 工厂
    print("\n>>> 场景一：Windows 平台")
    win_app = Application(WinFactory())
    win_app.build_ui()
    win_app.render_ui()

    # 演示 2：使用 macOS 工厂
    print("\n>>> 场景二：macOS 平台")
    mac_app = Application(MacFactory())
    mac_app.build_ui()
    mac_app.render_ui()

    # 演示 3：使用工厂注册表（Pythonic dict 映射）
    print("\n>>> 场景三：通过注册表选择工厂")
    for os_name in ["windows", "mac"]:
        factory = get_factory(os_name)
        app = Application(factory)
        app.build_ui()
        print(f"平台 [{os_name}]:")
        app.render_ui()

    # 演示 4：运行时动态切换工厂
    print("\n>>> 场景四：运行时动态切换")
    app = Application(WinFactory())
    app.build_ui()
    app.render_ui()
    print("--- 切换到 macOS ---")
    app = Application(MacFactory())  # 只需换工厂，其余代码不变
    app.build_ui()
    app.render_ui()

    print("\n" + "=" * 60)
    print("演示完成：所有产品族均可独立替换，客户端代码无需修改")
    print("=" * 60)
