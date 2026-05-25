"""
命令模式 (Command Pattern) 实现

将请求封装为对象，从而可以用不同的请求对客户进行参数化、
支持请求的排队/日志记录，以及可撤销操作。

结构: Invoker → Command → Receiver
"""

from abc import ABC, abstractmethod


# ═══════════════════════════════════════════════════════════════════════════════
# Receiver（接收者）—— 实际执行业务逻辑的类
# ═══════════════════════════════════════════════════════════════════════════════

class Light:
    """电灯 —— 接收者，知道如何执行具体操作"""

    def __init__(self, name: str = "客厅灯"):
        self._name = name
        self._is_on = False

    def on(self):
        """打开电灯"""
        self._is_on = True
        print(f"💡 {self._name} 已打开")

    def off(self):
        """关闭电灯"""
        self._is_on = False
        print(f"💡 {self._name} 已关闭")

    @property
    def is_on(self) -> bool:
        return self._is_on

    def __str__(self):
        return self._name


class Fan:
    """风扇 —— 接收者，知道如何执行具体操作"""

    def __init__(self, name: str = "卧室风扇"):
        self._name = name
        self._is_on = False

    def on(self):
        """打开风扇"""
        self._is_on = True
        print(f"🌀 {self._name} 已打开")

    def off(self):
        """关闭风扇"""
        self._is_on = False
        print(f"🌀 {self._name} 已关闭")

    @property
    def is_on(self) -> bool:
        return self._is_on

    def __str__(self):
        return self._name


# ═══════════════════════════════════════════════════════════════════════════════
# Command（命令接口）—— 所有命令对象必须实现的方法
# ═══════════════════════════════════════════════════════════════════════════════

class Command(ABC):
    """命令抽象基类 —— 定义统一的执行与撤销接口"""

    @abstractmethod
    def execute(self):
        """执行命令"""
        pass

    @abstractmethod
    def undo(self):
        """撤销命令 —— 恢复到执行前的状态"""
        pass


# ═══════════════════════════════════════════════════════════════════════════════
# Concrete Commands（具体命令）—— 将请求绑定到特定的接收者操作
# ═══════════════════════════════════════════════════════════════════════════════

class LightOnCommand(Command):
    """打开电灯命令 —— 将 Light.on() 封装为命令对象"""

    def __init__(self, light: Light):
        self._light = light

    def execute(self):
        self._light.on()

    def undo(self):
        """撤销打开 → 关闭"""
        self._light.off()

    def __str__(self):
        return f"LightOnCommand({self._light})"


class LightOffCommand(Command):
    """关闭电灯命令 —— 将 Light.off() 封装为命令对象"""

    def __init__(self, light: Light):
        self._light = light

    def execute(self):
        self._light.off()

    def undo(self):
        """撤销关闭 → 打开"""
        self._light.on()

    def __str__(self):
        return f"LightOffCommand({self._light})"


class FanOnCommand(Command):
    """打开风扇命令 —— 将 Fan.on() 封装为命令对象"""

    def __init__(self, fan: Fan):
        self._fan = fan

    def execute(self):
        self._fan.on()

    def undo(self):
        """撤销打开 → 关闭"""
        self._fan.off()

    def __str__(self):
        return f"FanOnCommand({self._fan})"


class FanOffCommand(Command):
    """关闭风扇命令 —— 将 Fan.off() 封装为命令对象"""

    def __init__(self, fan: Fan):
        self._fan = fan

    def execute(self):
        self._fan.off()

    def undo(self):
        """撤销关闭 → 打开"""
        self._fan.on()

    def __str__(self):
        return f"FanOffCommand({self._fan})"


class NoCommand(Command):
    """空命令（Null Object 模式）—— 避免空指针检查，充当默认占位"""

    def execute(self):
        print("⚠️ 未绑定任何命令")

    def undo(self):
        print("⚠️ 无可撤销的命令")


# ═══════════════════════════════════════════════════════════════════════════════
# MacroCommand（宏命令）—— 组合模式，将多个命令合并为一个命令执行
# ═══════════════════════════════════════════════════════════════════════════════

class MacroCommand(Command):
    """宏命令 —— 将多个子命令组合在一起，批量执行/撤销

    宏命令本身也是一个 Command，因此可以嵌套使用（命令组合）。
    撤销时按逆序（后进先出）撤销每个子命令，保证状态一致性。
    """

    def __init__(self, commands: list[Command]):
        self._commands = list(commands)

    def execute(self):
        """按顺序执行所有子命令"""
        for cmd in self._commands:
            cmd.execute()

    def undo(self):
        """按逆序撤销所有子命令（最后执行的先撤销）"""
        for cmd in reversed(self._commands):
            cmd.undo()

    def add(self, command: Command):
        """动态添加子命令"""
        self._commands.append(command)

    def __str__(self):
        names = ", ".join(str(c) for c in self._commands)
        return f"MacroCommand([{names}])"


# ═══════════════════════════════════════════════════════════════════════════════
# Invoker（调用者）—— 持有命令对象并在需要时触发执行
# ═══════════════════════════════════════════════════════════════════════════════

class RemoteControl:
    """遥控器 —— 命令的调用者（Invoker）

    职责：
    1. 持有并触发命令对象
    2. 维护命令历史栈，支持撤销
    3. 与具体的 Receiver 解耦 —— 遥控器不知道灯/风扇的存在
    """

    def __init__(self):
        # 历史栈：记录所有已执行的命令，用于撤销
        self._history: list[Command] = []
        # 当前待执行的命令
        self._command: Command = NoCommand()
        # 撤销后临时存放，用于重做（可选扩展）
        self._redo_stack: list[Command] = []

    def set_command(self, command: Command):
        """设置当前要执行的命令（可动态切换）"""
        self._command = command
        # 设置新命令时清空重做栈（新操作使旧的重做失效）
        self._redo_stack.clear()

    def press_button(self):
        """按下按钮 —— 执行当前命令并记录到历史栈"""
        print(f"▶ 执行: {self._command}")
        self._command.execute()
        self._history.append(self._command)

    def press_undo(self):
        """按下撤销按钮 —— 撤销最后一次执行的命令"""
        if not self._history:
            print("⚠️ 没有可撤销的操作")
            return
        last_command = self._history.pop()
        print(f"↩ 撤销: {last_command}")
        last_command.undo()
        self._redo_stack.append(last_command)

    def press_redo(self):
        """按下重做按钮 —— 重做最近被撤销的命令"""
        if not self._redo_stack:
            print("⚠️ 没有可重做的操作")
            return
        cmd = self._redo_stack.pop()
        print(f"↪ 重做: {cmd}")
        cmd.execute()
        self._history.append(cmd)

    @property
    def history(self) -> list[Command]:
        """返回命令执行历史的只读副本"""
        return list(self._history)

    def clear_history(self):
        """清空历史记录"""
        self._history.clear()
        self._redo_stack.clear()

    def __str__(self):
        if not self._history:
            return "RemoteControl（命令历史为空）"
        lines = [f"RemoteControl（共 {len(self._history)} 条历史记录）:"]
        for i, cmd in enumerate(self._history, 1):
            lines.append(f"  {i}. {cmd}")
        return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════════════════
# 演示入口
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # 创建接收者
    living_room_light = Light("客厅灯")
    kitchen_light = Light("厨房灯")
    ceiling_fan = Fan("吊扇")

    # 创建遥控器（Invoker）
    remote = RemoteControl()

    # ---- 基本命令演示 ----
    print("=" * 60)
    print("1. 基本命令演示")
    print("=" * 60)
    remote.set_command(LightOnCommand(living_room_light))
    remote.press_button()       # 开客厅灯

    remote.set_command(LightOffCommand(living_room_light))
    remote.press_button()       # 关客厅灯

    remote.press_undo()         # 撤销关灯 → 开灯
    remote.press_undo()         # 撤销开灯 → 关灯

    # ---- 多设备命令演示 ----
    print("\n" + "=" * 60)
    print("2. 多设备命令演示")
    print("=" * 60)
    remote.set_command(FanOnCommand(ceiling_fan))
    remote.press_button()       # 开风扇

    remote.set_command(LightOnCommand(kitchen_light))
    remote.press_button()       # 开厨房灯

    remote.set_command(FanOffCommand(ceiling_fan))
    remote.press_button()       # 关风扇

    remote.press_undo()         # 撤销关风扇 → 开风扇
    remote.press_undo()         # 撤销开厨房灯 → 关厨房灯

    # ---- 宏命令演示 ----
    print("\n" + "=" * 60)
    print("3. 宏命令（批量执行）演示")
    print("=" * 60)
    # 创建一个"晚安模式"宏命令：关闭所有设备
    goodnight_macro = MacroCommand([
        LightOffCommand(living_room_light),
        LightOffCommand(kitchen_light),
        FanOffCommand(ceiling_fan),
    ])
    remote.set_command(goodnight_macro)
    remote.press_button()       # 一键关闭所有

    remote.press_undo()         # 撤销宏命令 → 按逆序恢复所有设备

    # ---- 命令历史 ----
    print("\n" + "=" * 60)
    print("4. 命令历史")
    print("=" * 60)
    print(remote)
