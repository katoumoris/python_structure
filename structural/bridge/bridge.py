"""
桥接模式（Bridge Pattern）—— 结构型设计模式

意图：将抽象部分与它的实现部分分离，使它们都可以独立地变化。

本示例以"遥控器 × 设备"为场景：
  - 抽象层：RemoteControl（基础遥控器）、AdvancedRemote（高级遥控器）
  - 实现层：Device 接口、TV（电视）、Radio（收音机）
  - 遥控器通过组合持有 Device 引用，而非通过继承绑定到具体设备

这样新增设备类型或新增遥控器类型时，无需修改现有代码，两者可独立扩展。
"""

from abc import ABC, abstractmethod


# ═══════════════════════════════════════════════════════════════════════════════
# 实现层接口（Implementor）
# ═══════════════════════════════════════════════════════════════════════════════

class Device(ABC):
    """
    设备接口 —— 桥接模式中的"实现"角色（Implementor）。

    所有具体设备（TV、Radio 等）都必须实现此接口。
    抽象层（遥控器）仅依赖此接口，不关心底层具体设备是什么。
    """

    @abstractmethod
    def is_enabled(self) -> bool:
        """返回设备当前是否已开启"""

    @abstractmethod
    def enable(self) -> None:
        """开启设备"""

    @abstractmethod
    def disable(self) -> None:
        """关闭设备"""

    @abstractmethod
    def get_volume(self) -> int:
        """获取当前音量（0-100）"""

    @abstractmethod
    def set_volume(self, percent: int) -> None:
        """设置音量（0-100），越界值会被自动裁剪"""


# ═══════════════════════════════════════════════════════════════════════════════
# 具体实现类（Concrete Implementor）
# ═══════════════════════════════════════════════════════════════════════════════

class TV(Device):
    """电视 —— 具体实现类 A"""

    def __init__(self) -> None:
        self._enabled = False
        self._volume = 30

    def is_enabled(self) -> bool:
        return self._enabled

    def enable(self) -> None:
        self._enabled = True
        print("📺 电视已开启")

    def disable(self) -> None:
        self._enabled = False
        print("📺 电视已关闭")

    def get_volume(self) -> int:
        return self._volume

    def set_volume(self, percent: int) -> None:
        self._volume = max(0, min(100, percent))
        print(f"📺 电视音量 → {self._volume}")


class Radio(Device):
    """收音机 —— 具体实现类 B"""

    def __init__(self) -> None:
        self._enabled = False
        self._volume = 20

    def is_enabled(self) -> bool:
        return self._enabled

    def enable(self) -> None:
        self._enabled = True
        print("📻 收音机已开启")

    def disable(self) -> None:
        self._enabled = False
        print("📻 收音机关闭")

    def get_volume(self) -> int:
        return self._volume

    def set_volume(self, percent: int) -> None:
        self._volume = max(0, min(100, percent))
        print(f"📻 收音机音量 → {self._volume}")


# ═══════════════════════════════════════════════════════════════════════════════
# 抽象层（Abstraction）
# ═══════════════════════════════════════════════════════════════════════════════

class RemoteControl:
    """
    遥控器基类 —— 桥接模式中的"抽象"角色（Abstraction）。

    通过组合持有一个 Device 引用，将"遥控操作"与"具体设备实现"解耦。
    子类可以扩展更多操作（如 AdvancedRemote 增加静音功能）。
    """

    def __init__(self, device: Device) -> None:
        """
        构造时传入一个 Device 实例 —— 这是桥接模式的核心：组合替代继承。
        遥控器不关心 device 是 TV 还是 Radio，只依赖 Device 接口。
        """
        self._device = device

    @property
    def device(self) -> Device:
        """获取当前绑定的设备（允许外部读取，便于运行时热切换）"""
        return self._device

    @device.setter
    def device(self, new_device: Device) -> None:
        """
        运行时热切换设备 —— 桥接模式的关键优势之一。
        无需创建新的遥控器实例，即可控制另一台设备。
        """
        print(f"🔄 遥控器切换设备 → {new_device.__class__.__name__}")
        self._device = new_device

    def toggle_power(self) -> None:
        """切换电源状态"""
        if self._device.is_enabled():
            self._device.disable()
        else:
            self._device.enable()

    def volume_up(self) -> None:
        """音量 +10"""
        current = self._device.get_volume()
        self._device.set_volume(current + 10)

    def volume_down(self) -> None:
        """音量 -10"""
        current = self._device.get_volume()
        self._device.set_volume(current - 10)


# ═══════════════════════════════════════════════════════════════════════════════
# 精化抽象（Refined Abstraction）
# ═══════════════════════════════════════════════════════════════════════════════

class AdvancedRemote(RemoteControl):
    """
    高级遥控器 —— 桥接模式中的"精化抽象"角色（Refined Abstraction）。

    在基础遥控器之上扩展了静音功能。
    由于继承自 RemoteControl，自动复用 device 组合机制，
    无需关心具体设备类型即可执行静音操作。
    """

    def __init__(self, device: Device) -> None:
        super().__init__(device)
        self._muted_volume: int | None = None  # 记录静音前的音量，用于恢复

    @RemoteControl.device.setter
    def device(self, new_device: Device) -> None:
        """
        热切换设备时重置静音状态。
        因为旧设备的静音记录对新设备毫无意义，必须清除。
        """
        self._muted_volume = None
        RemoteControl.device.fset(self, new_device)

    def mute(self) -> None:
        """
        静音开关 —— 精化抽象新增的操作。

        按下静音时将音量设为 0 并记住原音量；再次按下则恢复。
        此逻辑完全基于 Device 接口，对任何设备类型（TV/Radio/未来新设备）通用。
        """
        if self._muted_volume is None:
            # 进入静音：记录当前音量后归零
            self._muted_volume = self._device.get_volume()
            self._device.set_volume(0)
            print("🔇 已静音")
        else:
            # 取消静音：恢复之前的音量
            self._device.set_volume(self._muted_volume)
            print(f"🔊 已取消静音，恢复音量 → {self._muted_volume}")
            self._muted_volume = None  # 清除记录，表示当前不在静音状态
