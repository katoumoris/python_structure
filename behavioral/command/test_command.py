"""
命令模式 (Command Pattern) 测试文件

测试覆盖：
1. LightOnCommand 执行/撤销
2. RemoteControl 调用者切换不同命令
3. undo 撤销最后操作
4. MacroCommand 批量执行子命令
5. 命令历史栈
"""

import pytest
from behavioral.command.command import (
    Light,
    Fan,
    Command,
    LightOnCommand,
    LightOffCommand,
    FanOnCommand,
    FanOffCommand,
    NoCommand,
    MacroCommand,
    RemoteControl,
)


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 Receiver（接收者）
# ═══════════════════════════════════════════════════════════════════════════════

class TestLight:
    """测试 Light 接收者的基本操作"""

    def test_light_on(self):
        """打开灯后 is_on 应为 True"""
        light = Light("测试灯")
        light.on()
        assert light.is_on is True

    def test_light_off(self):
        """关闭灯后 is_on 应为 False"""
        light = Light("测试灯")
        light.on()
        light.off()
        assert light.is_on is False

    def test_light_default_off(self):
        """初始状态灯应该是关闭的"""
        light = Light("测试灯")
        assert light.is_on is False


class TestFan:
    """测试 Fan 接收者的基本操作"""

    def test_fan_on(self):
        fan = Fan("测试风扇")
        fan.on()
        assert fan.is_on is True

    def test_fan_off(self):
        fan = Fan("测试风扇")
        fan.on()
        fan.off()
        assert fan.is_on is False

    def test_fan_default_off(self):
        fan = Fan("测试风扇")
        assert fan.is_on is False


# ═══════════════════════════════════════════════════════════════════════════════
# 测试具体命令的 execute / undo
# ═══════════════════════════════════════════════════════════════════════════════

class TestLightOnCommand:
    """测试 LightOnCommand 的 execute 和 undo"""

    def test_execute_turns_light_on(self):
        """执行开灯命令后，灯应亮起"""
        light = Light("客厅灯")
        cmd = LightOnCommand(light)
        cmd.execute()
        assert light.is_on is True

    def test_undo_turns_light_off(self):
        """撤销开灯命令后，灯应熄灭"""
        light = Light("客厅灯")
        cmd = LightOnCommand(light)
        cmd.execute()
        assert light.is_on is True
        cmd.undo()
        assert light.is_on is False

    def test_str_representation(self):
        """命令的字符串表示应包含灯名称"""
        light = Light("阳台灯")
        cmd = LightOnCommand(light)
        assert "阳台灯" in str(cmd)


class TestLightOffCommand:
    """测试 LightOffCommand 的 execute 和 undo"""

    def test_execute_turns_light_off(self):
        """执行关灯命令后，灯应熄灭"""
        light = Light("卧室灯")
        light.on()
        cmd = LightOffCommand(light)
        cmd.execute()
        assert light.is_on is False

    def test_undo_turns_light_on(self):
        """撤销关灯命令后，灯应亮起"""
        light = Light("卧室灯")
        light.on()
        cmd = LightOffCommand(light)
        cmd.execute()
        cmd.undo()
        assert light.is_on is True

    def test_str_representation(self):
        light = Light("台灯")
        cmd = LightOffCommand(light)
        assert "台灯" in str(cmd)


class TestFanCommands:
    """测试风扇命令的 execute 和 undo"""

    def test_fan_on_execute(self):
        fan = Fan("吊扇")
        cmd = FanOnCommand(fan)
        cmd.execute()
        assert fan.is_on is True

    def test_fan_on_undo(self):
        fan = Fan("吊扇")
        cmd = FanOnCommand(fan)
        cmd.execute()
        cmd.undo()
        assert fan.is_on is False

    def test_fan_off_execute(self):
        fan = Fan("吊扇")
        fan.on()
        cmd = FanOffCommand(fan)
        cmd.execute()
        assert fan.is_on is False

    def test_fan_off_undo(self):
        fan = Fan("吊扇")
        fan.on()
        cmd = FanOffCommand(fan)
        cmd.execute()
        cmd.undo()
        assert fan.is_on is True


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 NoCommand（空命令 / Null Object）
# ═══════════════════════════════════════════════════════════════════════════════

class TestNoCommand:
    """测试空命令 —— 不应引发异常"""

    def test_execute_no_error(self):
        cmd = NoCommand()
        cmd.execute()

    def test_undo_no_error(self):
        cmd = NoCommand()
        cmd.undo()


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 RemoteControl（调用者 / Invoker）
# ═══════════════════════════════════════════════════════════════════════════════

class TestRemoteControl:
    """测试遥控器：设置命令、执行命令、撤销命令"""

    def test_set_and_execute_single_command(self):
        """遥控器设置命令并执行后，接收者状态应改变"""
        light = Light("主灯")
        remote = RemoteControl()

        remote.set_command(LightOnCommand(light))
        remote.press_button()

        assert light.is_on is True

    def test_switch_commands_dynamically(self):
        """遥控器可以动态切换不同命令"""
        light = Light("主灯")
        remote = RemoteControl()

        # 先执行开灯
        remote.set_command(LightOnCommand(light))
        remote.press_button()
        assert light.is_on is True

        # 再切换为关灯命令
        remote.set_command(LightOffCommand(light))
        remote.press_button()
        assert light.is_on is False

    def test_undo_reverses_last_action(self):
        """撤销应恢复上一次操作前的状态"""
        light = Light("主灯")
        fan = Fan("吊扇")
        remote = RemoteControl()

        # 开灯
        remote.set_command(LightOnCommand(light))
        remote.press_button()
        assert light.is_on is True

        # 开风扇
        remote.set_command(FanOnCommand(fan))
        remote.press_button()
        assert fan.is_on is True

        # 撤销开风扇
        remote.press_undo()
        assert fan.is_on is False
        # 灯的状态不受影响
        assert light.is_on is True

        # 撤销开灯
        remote.press_undo()
        assert light.is_on is False

    def test_multiple_undos(self):
        """连续撤销多条命令"""
        light = Light("走廊灯")
        fan = Fan("壁扇")
        remote = RemoteControl()

        # 步骤 1: 开灯
        remote.set_command(LightOnCommand(light))
        remote.press_button()

        # 步骤 2: 开风扇
        remote.set_command(FanOnCommand(fan))
        remote.press_button()

        # 步骤 3: 关灯
        remote.set_command(LightOffCommand(light))
        remote.press_button()

        # 撤销顺序: 3 → 2 → 1（逆序）
        remote.press_undo()  # 撤销关灯 → 开灯
        assert light.is_on is True

        remote.press_undo()  # 撤销开风扇 → 关风扇
        assert fan.is_on is False

        remote.press_undo()  # 撤销开灯 → 关灯
        assert light.is_on is False

    def test_undo_empty_history(self):
        """空历史时撤销不应报错"""
        remote = RemoteControl()
        remote.press_undo()  # 不应抛出异常

    def test_history_records_all_commands(self):
        """历史栈应记录所有已执行的命令"""
        light = Light("测试灯")
        remote = RemoteControl()

        cmd1 = LightOnCommand(light)
        remote.set_command(cmd1)
        remote.press_button()

        cmd2 = LightOffCommand(light)
        remote.set_command(cmd2)
        remote.press_button()

        history = remote.history
        assert len(history) == 2
        assert history[0] is cmd1
        assert history[1] is cmd2

    def test_history_is_readonly_copy(self):
        """history 属性应返回副本，修改不影响原始栈"""
        light = Light("测试灯")
        remote = RemoteControl()

        remote.set_command(LightOnCommand(light))
        remote.press_button()

        history = remote.history
        history.clear()
        assert len(remote.history) == 1  # 原始栈未受影响

    def test_clear_history(self):
        """清空历史后栈应为空"""
        light = Light("测试灯")
        remote = RemoteControl()

        remote.set_command(LightOnCommand(light))
        remote.press_button()

        remote.clear_history()
        assert len(remote.history) == 0

    def test_str_representation(self):
        """遥控器的字符串表示应包含历史摘要"""
        light = Light("主灯")
        remote = RemoteControl()
        remote.set_command(LightOnCommand(light))
        remote.press_button()

        s = str(remote)
        assert "RemoteControl" in s
        assert "主灯" in s


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 MacroCommand（宏命令 / 组合命令）
# ═══════════════════════════════════════════════════════════════════════════════

class TestMacroCommand:
    """测试宏命令：批量执行/撤销多个子命令"""

    def test_execute_all_subcommands(self):
        """宏命令应依次执行所有子命令"""
        living_light = Light("客厅灯")
        kitchen_light = Light("厨房灯")
        fan = Fan("吊扇")

        macro = MacroCommand([
            LightOnCommand(living_light),
            LightOnCommand(kitchen_light),
            FanOnCommand(fan),
        ])
        macro.execute()

        assert living_light.is_on is True
        assert kitchen_light.is_on is True
        assert fan.is_on is True

    def test_undo_all_subcommands_in_reverse(self):
        """宏命令撤销时按逆序撤销每个子命令"""
        living_light = Light("客厅灯")
        kitchen_light = Light("厨房灯")
        fan = Fan("吊扇")

        macro = MacroCommand([
            LightOnCommand(living_light),
            LightOnCommand(kitchen_light),
            FanOnCommand(fan),
        ])
        macro.execute()

        # 逆序撤销: 风扇 → 厨房灯 → 客厅灯
        macro.undo()

        assert fan.is_on is False
        assert kitchen_light.is_on is False
        assert living_light.is_on is False

    def test_via_remote_control(self):
        """通过遥控器执行宏命令并撤销"""
        living_light = Light("客厅灯")
        kitchen_light = Light("厨房灯")
        fan = Fan("吊扇")
        remote = RemoteControl()

        goodnight = MacroCommand([
            LightOffCommand(living_light),
            LightOffCommand(kitchen_light),
            FanOffCommand(fan),
        ])

        # 先全部打开
        living_light.on()
        kitchen_light.on()
        fan.on()

        # 执行"晚安模式"
        remote.set_command(goodnight)
        remote.press_button()

        assert living_light.is_on is False
        assert kitchen_light.is_on is False
        assert fan.is_on is False

        # 撤销晚安模式 → 全部恢复打开
        remote.press_undo()

        assert living_light.is_on is True
        assert kitchen_light.is_on is True
        assert fan.is_on is True

    def test_add_subcommand_dynamically(self):
        """动态添加子命令到宏命令"""
        light = Light("主灯")
        fan = Fan("风扇")

        macro = MacroCommand([LightOnCommand(light)])
        macro.add(FanOnCommand(fan))
        macro.execute()

        assert light.is_on is True
        assert fan.is_on is True

    def test_empty_macro(self):
        """空宏命令不应报错"""
        macro = MacroCommand([])
        macro.execute()
        macro.undo()

    def test_nested_macros(self):
        """宏命令可以嵌套其他宏命令"""
        light = Light("灯1")
        fan = Fan("风扇1")

        inner = MacroCommand([LightOnCommand(light)])
        outer = MacroCommand([inner, FanOnCommand(fan)])
        outer.execute()

        assert light.is_on is True
        assert fan.is_on is True

    def test_str_representation(self):
        """宏命令的字符串表示应包含子命令信息"""
        light = Light("测试灯")
        macro = MacroCommand([LightOnCommand(light)])
        assert "MacroCommand" in str(macro)
        assert "测试灯" in str(macro)


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 undo 历史栈
# ═══════════════════════════════════════════════════════════════════════════════

class TestUndoHistory:
    """测试命令历史栈的完整流程"""

    def test_full_undo_sequence(self):
        """完整的执行-撤销链路测试"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】完整的执行-撤销链路")
        print("═══════════════════════════════════════════════════════════")

        living_light = Light("客厅灯")
        kitchen_light = Light("厨房灯")
        fan = Fan("吊扇")
        remote = RemoteControl()

        # 逐个执行命令
        print("\n--- 执行阶段 ---")
        remote.set_command(LightOnCommand(living_light))
        remote.press_button()

        remote.set_command(LightOnCommand(kitchen_light))
        remote.press_button()

        remote.set_command(FanOnCommand(fan))
        remote.press_button()

        # 状态断言
        assert living_light.is_on is True
        assert kitchen_light.is_on is True
        assert fan.is_on is True
        assert len(remote.history) == 3
        print(f"✅ 历史栈深度: {len(remote.history)}")

        # 逐个撤销
        print("\n--- 撤销阶段（逆序） ---")
        remote.press_undo()
        assert fan.is_on is False
        assert len(remote.history) == 2

        remote.press_undo()
        assert kitchen_light.is_on is False
        assert len(remote.history) == 1

        remote.press_undo()
        assert living_light.is_on is False
        assert len(remote.history) == 0

        # 空栈撤销
        remote.press_undo()
        assert len(remote.history) == 0
        print("✅ 所有操作已完全撤销")

    def test_macro_undo_leaves_single_history_entry(self):
        """宏命令在历史栈中只占一条记录"""
        light = Light("测试灯")
        remote = RemoteControl()

        macro = MacroCommand([
            LightOnCommand(light),
            LightOffCommand(light),
        ])
        remote.set_command(macro)
        remote.press_button()
        remote.press_button()  # 执行两次
        remote.press_button()  # 执行三次

        assert len(remote.history) == 3  # 三条宏命令记录
        remote.press_undo()
        assert len(remote.history) == 2

    def test_redo_after_undo(self):
        """撤销后可以重做"""
        light = Light("测试灯")
        remote = RemoteControl()

        remote.set_command(LightOnCommand(light))
        remote.press_button()
        assert light.is_on is True

        remote.press_undo()
        assert light.is_on is False

        remote.press_redo()
        assert light.is_on is True

    def test_new_command_clears_redo_stack(self):
        """设置新命令后重做栈应被清空"""
        light = Light("测试灯")
        remote = RemoteControl()

        remote.set_command(LightOnCommand(light))
        remote.press_button()
        remote.press_undo()

        # 设置新命令，重做栈应被清空
        remote.set_command(LightOffCommand(light))
        remote.press_redo()  # 重做栈已空，无操作
        assert light.is_on is False  # 灯仍然是关的


# ═══════════════════════════════════════════════════════════════════════════════
# 综合集成测试
# ═══════════════════════════════════════════════════════════════════════════════

class TestIntegration:
    """综合集成测试 —— 模拟真实使用场景"""

    def test_smart_home_scenario(self):
        """模拟智能家居场景：晚安模式 + 早安模式"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【集成测试】智能家居场景")
        print("═══════════════════════════════════════════════════════════")

        living_light = Light("客厅灯")
        kitchen_light = Light("厨房灯")
        bedroom_fan = Fan("卧室风扇")
        remote = RemoteControl()

        # ── 早安模式：一键开启所有设备 ──
        print("\n1. 早安模式 — 一键开启")
        good_morning = MacroCommand([
            LightOnCommand(living_light),
            LightOnCommand(kitchen_light),
            FanOnCommand(bedroom_fan),
        ])
        remote.set_command(good_morning)
        remote.press_button()

        assert living_light.is_on
        assert kitchen_light.is_on
        assert bedroom_fan.is_on
        print("✅ 所有设备已开启")

        # ── 晚安模式：一键关闭所有设备 ──
        print("\n2. 晚安模式 — 一键关闭")
        good_night = MacroCommand([
            LightOffCommand(living_light),
            LightOffCommand(kitchen_light),
            FanOffCommand(bedroom_fan),
        ])
        remote.set_command(good_night)
        remote.press_button()

        assert not living_light.is_on
        assert not kitchen_light.is_on
        assert not bedroom_fan.is_on
        print("✅ 所有设备已关闭")

        # ── 撤销晚安模式（回到早安状态） ──
        print("\n3. 撤销晚安模式 — 恢复早安状态")
        remote.press_undo()

        assert living_light.is_on
        assert kitchen_light.is_on
        assert bedroom_fan.is_on
        print("✅ 已恢复早安状态")

        # ── 历史检查 ──
        print("\n4. 命令历史")
        print(remote)
        assert len(remote.history) == 1  # 晚安模式被撤销，早安模式仍在历史中
        print("✅ 集成测试通过")
