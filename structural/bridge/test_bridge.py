"""
桥接模式测试用例

测试场景覆盖：
  1. 基础遥控器控制电视
  2. 同一遥控器控制收音机（复用抽象层）
  3. 高级遥控器静音功能
  4. 运行时热切换设备

运行方式：
    cd /Users/katoumori/code/Learn_py/python_structure
    pytest structural/bridge/test_bridge.py -v
"""

from structural.bridge.bridge import TV, Radio, RemoteControl, AdvancedRemote


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 1：基础遥控器控制电视
# ═══════════════════════════════════════════════════════════════════════════════

class TestBasicRemoteWithTV:
    """验证 RemoteControl 与 TV 组合：电源控制和音量调节"""

    def test_turn_on_tv(self, capsys):
        tv = TV()
        remote = RemoteControl(tv)

        remote.toggle_power()  # 开

        assert tv.is_enabled() is True
        captured = capsys.readouterr()
        assert "电视已开启" in captured.out

    def test_turn_off_tv(self, capsys):
        tv = TV()
        tv.enable()  # 先手动开启
        remote = RemoteControl(tv)

        remote.toggle_power()  # 关

        assert tv.is_enabled() is False
        captured = capsys.readouterr()
        assert "电视已关闭" in captured.out

    def test_volume_up(self, capsys):
        tv = TV()
        remote = RemoteControl(tv)
        initial = tv.get_volume()

        remote.volume_up()

        assert tv.get_volume() == initial + 10
        captured = capsys.readouterr()
        assert f"电视音量 → {initial + 10}" in captured.out

    def test_volume_down(self, capsys):
        tv = TV()
        remote = RemoteControl(tv)
        initial = tv.get_volume()

        remote.volume_down()

        assert tv.get_volume() == initial - 10
        captured = capsys.readouterr()
        assert f"电视音量 → {initial - 10}" in captured.out

    def test_volume_clamped_at_zero(self):
        """音量下限裁剪：不应低于 0"""
        tv = TV()
        tv.set_volume(5)
        remote = RemoteControl(tv)

        remote.volume_down()  # 5 → 0

        assert tv.get_volume() == 0

    def test_volume_clamped_at_100(self):
        """音量上限裁剪：不应超过 100"""
        tv = TV()
        tv.set_volume(95)
        remote = RemoteControl(tv)

        remote.volume_up()  # 95 → 100（裁剪）

        assert tv.get_volume() == 100


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 2：同一遥控器控制收音机 —— 证明抽象层可复用于不同设备
# ═══════════════════════════════════════════════════════════════════════════════

class TestBasicRemoteWithRadio:
    """验证 RemoteControl 与 Radio 组合：与 TV 完全相同的控制逻辑"""

    def test_turn_on_radio(self, capsys):
        radio = Radio()
        remote = RemoteControl(radio)

        remote.toggle_power()

        assert radio.is_enabled() is True
        captured = capsys.readouterr()
        assert "收音机已开启" in captured.out

    def test_volume_control_on_radio(self, capsys):
        radio = Radio()
        remote = RemoteControl(radio)
        initial = radio.get_volume()

        remote.volume_up()

        assert radio.get_volume() == initial + 10
        captured = capsys.readouterr()
        assert f"收音机音量 → {initial + 10}" in captured.out


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 3：高级遥控器静音功能 —— 精化抽象在不修改实现层的前提下扩展功能
# ═══════════════════════════════════════════════════════════════════════════════

class TestAdvancedRemoteMute:
    """验证 AdvancedRemote 的静音开关功能"""

    def test_mute_tv(self, capsys):
        tv = TV()
        tv.enable()
        tv.set_volume(50)
        adv_remote = AdvancedRemote(tv)

        adv_remote.mute()

        assert tv.get_volume() == 0
        captured = capsys.readouterr()
        assert "已静音" in captured.out

    def test_unmute_tv(self, capsys):
        tv = TV()
        tv.enable()
        tv.set_volume(50)
        adv_remote = AdvancedRemote(tv)

        adv_remote.mute()   # 静音
        adv_remote.mute()   # 取消静音

        assert tv.get_volume() == 50
        captured = capsys.readouterr()
        assert "取消静音" in captured.out
        assert "恢复音量 → 50" in captured.out

    def test_mute_radio(self, capsys):
        """静音功能同样适用于 Radio —— 精化抽象对任何 Device 实现都有效"""
        radio = Radio()
        radio.enable()
        radio.set_volume(30)
        adv_remote = AdvancedRemote(radio)

        adv_remote.mute()

        assert radio.get_volume() == 0
        captured = capsys.readouterr()
        assert "已静音" in captured.out


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 4：运行时热切换设备 —— 桥接模式的核心优势
# ═══════════════════════════════════════════════════════════════════════════════

class TestHotSwapDevice:
    """验证同一遥控器实例可在运行时切换控制不同设备"""

    def test_switch_from_tv_to_radio(self, capsys):
        tv = TV()
        radio = Radio()
        remote = RemoteControl(tv)

        # 先操作电视
        remote.toggle_power()
        assert tv.is_enabled() is True

        # 热切换到收音机
        remote.device = radio

        # 现在再按开关键，操作的是收音机而非电视
        remote.toggle_power()
        assert radio.is_enabled() is True
        assert tv.is_enabled() is True  # 电视状态不受影响

        captured = capsys.readouterr()
        assert "切换设备 → Radio" in captured.out

    def test_advanced_remote_hot_swap(self, capsys):
        """高级遥控器同样支持热切换"""
        tv = TV()
        radio = Radio()
        adv_remote = AdvancedRemote(tv)

        # 用电视测试静音
        tv.enable()
        tv.set_volume(40)
        adv_remote.mute()
        assert tv.get_volume() == 0

        # 热切换到收音机
        adv_remote.device = radio
        radio.enable()
        radio.set_volume(60)
        adv_remote.mute()
        assert radio.get_volume() == 0

        captured = capsys.readouterr()
        assert "切换设备 → Radio" in captured.out
