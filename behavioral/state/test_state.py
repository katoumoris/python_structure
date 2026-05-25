"""
状态模式 (State Pattern) 测试文件

测试覆盖：
1. VendingMachine 初始状态为 NoCoinState
2. 投币后切换到 HasCoinState
3. 选择商品后进入 SoldState 再回到 NoCoinState
4. 退币后回到 NoCoinState
5. SoldOutState 拒绝所有操作
6. TrafficLight 循环切换红/绿/黄
7. 补货后从 SoldOutState 恢复
"""

import pytest
from behavioral.state.state import (
    VendingMachine,
    TrafficLight,
    NoCoinState,
    HasCoinState,
    SoldState,
    SoldOutState,
)


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 VendingMachine 初始状态
# ═══════════════════════════════════════════════════════════════════════════════

class TestVendingMachineInitialState:
    """测试自动售货机的初始化行为"""

    def test_initial_state_is_no_coin_when_has_inventory(self):
        """有库存时，初始状态应为 NoCoinState"""
        print("\n【测试】有库存时初始状态为 NoCoinState")
        machine = VendingMachine(inventory=3)
        assert isinstance(machine.state, NoCoinState)
        print(f"  ✅ 初始状态: {machine.state}")

    def test_initial_state_is_sold_out_when_no_inventory(self):
        """无库存时，初始状态应为 SoldOutState"""
        print("\n【测试】无库存时初始状态为 SoldOutState")
        machine = VendingMachine(inventory=0)
        assert isinstance(machine.state, SoldOutState)
        print(f"  ✅ 初始状态: {machine.state}")

    def test_default_inventory_is_5(self):
        """默认库存应为 5"""
        machine = VendingMachine()
        assert machine.inventory == 5
        assert machine.total_sold == 0


# ═══════════════════════════════════════════════════════════════════════════════
# 测试投币操作
# ═══════════════════════════════════════════════════════════════════════════════

class TestInsertCoin:
    """测试投币操作的状态转移"""

    def test_insert_coin_transitions_to_has_coin(self):
        """投币后应从 NoCoinState 切换到 HasCoinState"""
        print("\n【测试】投币后状态: NoCoin → HasCoin")
        machine = VendingMachine(inventory=3)
        print(f"  投币前状态: {machine.state}")

        result = machine.insert_coin()

        assert isinstance(machine.state, HasCoinState)
        assert "硬币已投入" in result
        print(f"  投币后状态: {machine.state}")

    def test_insert_coin_twice_rejected(self):
        """重复投币应被拒绝"""
        print("\n【测试】重复投币被拒绝")
        machine = VendingMachine(inventory=3)
        machine.insert_coin()
        assert isinstance(machine.state, HasCoinState)

        result = machine.insert_coin()

        assert "已投入硬币" in result
        assert isinstance(machine.state, HasCoinState)  # 状态不变
        print(f"  重复投币结果: {result}")

    def test_insert_coin_when_sold_out_rejected(self):
        """售罄状态下投币应被拒绝"""
        print("\n【测试】售罄状态下投币被拒绝")
        machine = VendingMachine(inventory=0)

        result = machine.insert_coin()

        assert "已售罄" in result
        assert isinstance(machine.state, SoldOutState)  # 状态不变


# ═══════════════════════════════════════════════════════════════════════════════
# 测试退币操作
# ═══════════════════════════════════════════════════════════════════════════════

class TestEjectCoin:
    """测试退币操作的状态转移"""

    def test_eject_coin_from_has_coin_state(self):
        """有币状态下退币应回到 NoCoinState"""
        print("\n【测试】退币: HasCoin → NoCoin")
        machine = VendingMachine(inventory=3)
        print(f"  退币前状态: {machine.state}")

        machine.insert_coin()
        print(f"  投币后状态: {machine.state}")
        result = machine.eject_coin()

        assert isinstance(machine.state, NoCoinState)
        assert "硬币已退还" in result
        print(f"  退币后状态: {machine.state}")

    def test_eject_coin_when_no_coin_rejected(self):
        """无币状态下退币应被拒绝"""
        print("\n【测试】无币状态下退币被拒绝")
        machine = VendingMachine(inventory=3)

        result = machine.eject_coin()

        assert "无法退币" in result
        assert isinstance(machine.state, NoCoinState)  # 状态不变


# ═══════════════════════════════════════════════════════════════════════════════
# 测试选择商品与出货流程
# ═══════════════════════════════════════════════════════════════════════════════

class TestSelectAndDispense:
    """测试选择商品与出货的完整流程"""

    def test_normal_purchase_flow(self):
        """正常购买流程: NoCoin → HasCoin → Sold → NoCoin"""
        print("\n" + "=" * 60)
        print("【测试】正常购买流程: NoCoin → HasCoin → Sold → NoCoin")
        print("=" * 60)
        machine = VendingMachine(inventory=3)
        print(f"  初始: {machine}")

        # 步骤1: 投币
        machine.insert_coin()
        assert isinstance(machine.state, HasCoinState)
        assert machine.inventory == 3
        print(f"  步骤1 - 投币后: {machine}")

        # 步骤2: 选择商品
        result = machine.select_item()
        assert isinstance(machine.state, SoldState)
        assert "已选择商品" in result
        print(f"  步骤2 - 选择后: {machine}")

        # 步骤3: 出货
        result = machine.dispense()
        assert isinstance(machine.state, NoCoinState)
        assert machine.inventory == 2
        assert machine.total_sold == 1
        assert "请取走商品" in result
        print(f"  步骤3 - 出货后: {machine}")
        print("  ✅ 正常购买流程通过")

    def test_select_item_without_coin_rejected(self):
        """无币状态下选择商品应被拒绝"""
        print("\n【测试】无币状态下选择商品被拒绝")
        machine = VendingMachine(inventory=3)

        result = machine.select_item()

        assert "请先投入硬币" in result
        assert isinstance(machine.state, NoCoinState)

    def test_dispense_without_selection_rejected(self):
        """有币但未选择商品时出货应被拒绝"""
        print("\n【测试】有币但未选择商品时出货被拒绝")
        machine = VendingMachine(inventory=3)
        machine.insert_coin()

        result = machine.dispense()

        assert "请先选择商品" in result
        assert isinstance(machine.state, HasCoinState)

    def test_last_item_triggers_sold_out(self):
        """购买最后一个商品后应切换到 SoldOutState"""
        print("\n" + "=" * 60)
        print("【测试】最后一件商品触发售罄: Sold → SoldOut")
        print("=" * 60)
        machine = VendingMachine(inventory=1)
        print(f"  初始: {machine}")

        machine.insert_coin()
        machine.select_item()
        result = machine.dispense()

        assert isinstance(machine.state, SoldOutState)
        assert machine.inventory == 0
        assert machine.total_sold == 1
        assert "已售罄" in result
        print(f"  最终: {machine}")
        print("  ✅ 售罄流程通过")

    def test_select_item_when_inventory_empty_goes_sold_out(self):
        """库存为0时选择商品应直接进入 SoldOutState"""
        print("\n【测试】库存为0时选择商品直接售罄")
        machine = VendingMachine(inventory=0)
        machine._state = machine.has_coin_state  # 模拟投币后库存被清空

        result = machine.select_item()

        assert isinstance(machine.state, SoldOutState)
        assert "已售罄" in result


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 SoldOutState 拒绝所有操作
# ═══════════════════════════════════════════════════════════════════════════════

class TestSoldOutState:
    """测试售罄状态下所有操作都被拒绝"""

    def test_sold_out_rejects_all_operations(self):
        """售罄状态下投币、退币、选择、出货全部被拒绝"""
        print("\n" + "=" * 60)
        print("【测试】售罄状态下拒绝所有操作")
        print("=" * 60)
        machine = VendingMachine(inventory=0)

        operations = [
            ("insert_coin", machine.insert_coin, "投币"),
            ("eject_coin", machine.eject_coin, "退币"),
            ("select_item", machine.select_item, "选择商品"),
            ("dispense", machine.dispense, "出货"),
        ]

        for method_name, method, desc in operations:
            result = method()
            assert "已售罄" in result, f"{desc} 应提示已售罄，实际: {result}"
            assert isinstance(machine.state, SoldOutState), (
                f"{desc} 后状态不应改变，实际: {machine.state}"
            )
            print(f"  ✅ {desc}: {result}")

        print("  ✅ 售罄状态拒绝所有操作测试通过")


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 SoldState 下的操作
# ═══════════════════════════════════════════════════════════════════════════════

class TestSoldState:
    """测试出货中的状态行为"""

    def test_operations_during_dispensing(self):
        """出货中投币、退币、选择商品都应被阻塞"""
        print("\n【测试】出货中的操作阻塞")
        machine = VendingMachine(inventory=3)
        machine.insert_coin()
        machine.select_item()
        assert isinstance(machine.state, SoldState)

        # 出货中尝试投币
        r1 = machine.insert_coin()
        assert "请稍候" in r1
        assert isinstance(machine.state, SoldState)

        # 出货中尝试退币
        r2 = machine.eject_coin()
        assert "无法退币" in r2
        assert isinstance(machine.state, SoldState)

        # 出货中尝试重新选择
        r3 = machine.select_item()
        assert "请稍候" in r3
        assert isinstance(machine.state, SoldState)


# ═══════════════════════════════════════════════════════════════════════════════
# 测试补货功能
# ═══════════════════════════════════════════════════════════════════════════════

class TestRefill:
    """测试管理员补货功能"""

    def test_refill_from_sold_out_restores_service(self):
        """售罄状态下补货应恢复到 NoCoinState"""
        print("\n" + "=" * 60)
        print("【测试】补货后从 SoldOut 恢复到 NoCoin")
        print("=" * 60)
        machine = VendingMachine(inventory=0)
        assert isinstance(machine.state, SoldOutState)
        print(f"  补货前: {machine}")

        machine.refill(5)

        assert isinstance(machine.state, NoCoinState)
        assert machine.inventory == 5
        print(f"  补货后: {machine}")
        print("  ✅ 补货恢复测试通过")

    def test_refill_when_not_sold_out_keeps_state(self):
        """非售罄状态下补货不应改变状态"""
        print("\n【测试】非售罄状态下补货不改变状态")
        machine = VendingMachine(inventory=3)
        assert isinstance(machine.state, NoCoinState)

        machine.refill(2)

        assert isinstance(machine.state, NoCoinState)
        assert machine.inventory == 5

    def test_refill_increments_inventory(self):
        """补货应正确增加库存"""
        machine = VendingMachine(inventory=3)
        machine.refill(10)
        assert machine.inventory == 13


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 TrafficLight 信号灯循环
# ═══════════════════════════════════════════════════════════════════════════════

class TestTrafficLight:
    """测试交通信号灯的状态循环"""

    def test_initial_state_is_red(self):
        """信号灯初始状态应为红色"""
        print("\n【测试】信号灯初始状态")
        light = TrafficLight()
        assert light.current_color == "红色"
        print(f"  ✅ 初始颜色: {light.current_color}")

    def test_cycles_through_colors_correctly(self):
        """信号灯应按 红→绿→黄→红 顺序循环"""
        print("\n" + "=" * 60)
        print("【测试】信号灯状态循环: 红→绿→黄→红→绿→黄")
        print("=" * 60)

        light = TrafficLight()
        # 注意：tick() 内部会执行当前状态的 handle() 并自动切换到下一状态，
        # 所以 tick 之后 current_color 是下一状态的颜色
        expected_sequence = ["绿色", "黄色", "红色", "绿色", "黄色", "红色"]

        for i, expected_color in enumerate(expected_sequence, 1):
            light.tick()
            actual_color = light.current_color
            assert actual_color == expected_color, (
                f"Tick {i}: 期望 {expected_color}，实际 {actual_color}"
            )
            print(f"  Tick {i}: {actual_color}")

        assert light.cycle_count == 6
        print("  ✅ 信号灯循环测试通过")

    def test_two_full_cycles(self):
        """两个完整周期（6 个 tick）后回到红色"""
        print("\n【测试】两个完整周期")
        light = TrafficLight()

        # 第一个周期
        for i in range(3):
            light.tick()

        # 第二个周期
        for i in range(3):
            light.tick()

        assert light.current_color == "红色"
        assert light.cycle_count == 6
        print(f"  ✅ 2 个周期后颜色: {light.current_color}")

    def test_str_representation(self):
        """信号灯字符串表示应包含当前颜色"""
        light = TrafficLight()
        light.tick()
        s = str(light)
        assert "TrafficLight" in s
        assert light.current_color in s


# ═══════════════════════════════════════════════════════════════════════════════
# 测试状态对象字符串表示
# ═══════════════════════════════════════════════════════════════════════════════

class TestStateStrRepresentation:
    """测试状态对象的字符串表示"""

    def test_state_str_is_class_name(self):
        """状态对象的 __str__ 返回类名"""
        machine = VendingMachine(inventory=3)

        assert str(machine.no_coin_state) == "NoCoinState"
        assert str(machine.has_coin_state) == "HasCoinState"
        assert str(machine.sold_state) == "SoldState"
        assert str(machine.sold_out_state) == "SoldOutState"


# ═══════════════════════════════════════════════════════════════════════════════
# 综合集成测试 —— 打印完整的状态转移过程
# ═══════════════════════════════════════════════════════════════════════════════

class TestIntegration:
    """综合集成测试 —— 模拟完整的售货机使用场景"""

    def test_full_vending_machine_lifecycle(self):
        """完整的售货机生命周期测试"""
        print("\n" + "=" * 70)
        print("【集成测试】自动售货机完整生命周期")
        print("=" * 70)

        print("\n>>> 阶段1: 初始化（库存=2）")
        machine = VendingMachine(inventory=2)
        print(f"  初始: {machine}")

        print("\n>>> 阶段2: 第一位顾客 - 投币 → 退币（改变主意）")
        machine.insert_coin()
        assert isinstance(machine.state, HasCoinState)
        machine.eject_coin()
        assert isinstance(machine.state, NoCoinState)

        print("\n>>> 阶段3: 第二位顾客 - 正常购买")
        machine.insert_coin()
        assert isinstance(machine.state, HasCoinState)
        machine.select_item()
        assert isinstance(machine.state, SoldState)
        machine.dispense()
        assert isinstance(machine.state, NoCoinState)
        assert machine.inventory == 1
        assert machine.total_sold == 1

        print("\n>>> 阶段4: 第三位顾客 - 购买最后一件（触发售罄）")
        machine.insert_coin()
        machine.select_item()
        machine.dispense()
        assert isinstance(machine.state, SoldOutState)
        assert machine.inventory == 0
        assert machine.total_sold == 2

        print("\n>>> 阶段5: 售罄后尝试操作（全被拒绝）")
        results = [
            machine.insert_coin(),
            machine.eject_coin(),
            machine.select_item(),
            machine.dispense(),
        ]
        for r in results:
            assert "已售罄" in r

        print("\n>>> 阶段6: 管理员补货")
        machine.refill(10)
        assert isinstance(machine.state, NoCoinState)
        assert machine.inventory == 10

        print("\n>>> 阶段7: 补货后正常购买")
        machine.insert_coin()
        machine.select_item()
        machine.dispense()
        assert isinstance(machine.state, NoCoinState)
        assert machine.inventory == 9
        assert machine.total_sold == 3

        print("\n" + "=" * 70)
        print(f"最终状态: {machine}")
        print("✅ 售货机完整生命周期测试通过")
        print("=" * 70)
