"""
状态模式 (State Pattern) 实现

允许一个对象在其内部状态改变时改变它的行为，对象看起来似乎修改了它的类。
核心思想：将与特定状态相关的行为封装到一个独立的状态对象中，
         Context 将请求委托给当前的状态对象来处理。

结构: Context(VendingMachine) → State(VendingMachineState) → ConcreteStates
"""

from __future__ import annotations

from abc import ABC, abstractmethod


# ═══════════════════════════════════════════════════════════════════════════════
# State（状态接口）—— 所有具体状态必须实现的抽象基类
# ═══════════════════════════════════════════════════════════════════════════════

class VendingMachineState(ABC):
    """
    自动售货机状态接口

    每种状态定义了在该状态下对用户操作（投币、退币、选择商品、出货）的响应行为。
    状态对象持有对 Context（VendingMachine）的引用，可以在执行动作后切换机器状态。
    """

    def __init__(self, machine: "VendingMachine"):
        """
        Args:
            machine: 所属的售货机实例（Context），用于状态切换时访问机器属性和其他状态
        """
        self._machine = machine

    @abstractmethod
    def insert_coin(self) -> str:
        """投币操作 —— 不同状态下投币的行为不同"""
        pass

    @abstractmethod
    def eject_coin(self) -> str:
        """退币操作 —— 返回用户已投入的硬币"""
        pass

    @abstractmethod
    def select_item(self) -> str:
        """选择商品操作 —— 用户按下商品按钮"""
        pass

    @abstractmethod
    def dispense(self) -> str:
        """出货操作 —— 机器释放商品"""
        pass

    def __str__(self) -> str:
        return self.__class__.__name__


# ═══════════════════════════════════════════════════════════════════════════════
# Concrete States（具体状态）—— 每种状态实现自身的行为逻辑
# ═══════════════════════════════════════════════════════════════════════════════

class NoCoinState(VendingMachineState):
    """
    无币状态 —— 售货机等待用户投币

    此时售货机没有任何钱币，用户可以投币、选择商品（但会提示先投币），
    退币和出货操作在此状态下无效。
    """

    def insert_coin(self) -> str:
        """投币：从 NoCoinState → HasCoinState"""
        self._machine.set_state(self._machine.has_coin_state)
        return "✅ 硬币已投入，请选择商品"

    def eject_coin(self) -> str:
        """退币：无币可退"""
        return "❌ 尚未投入硬币，无法退币"

    def select_item(self) -> str:
        """选择商品：需要先投币"""
        return "❌ 请先投入硬币"

    def dispense(self) -> str:
        """出货：需要先投币并选择商品"""
        return "❌ 请先投入硬币并选择商品"


class HasCoinState(VendingMachineState):
    """
    有币状态 —— 售货机已收到硬币，等待用户选择商品

    此时用户可以退币（回到 NoCoinState）或选择商品（进入 SoldState 或 SoldOutState），
    但不允许重复投币。
    """

    def insert_coin(self) -> str:
        """投币：已有硬币，不允许重复投币"""
        return "❌ 已投入硬币，请选择商品或退币"

    def eject_coin(self) -> str:
        """退币：从 HasCoinState → NoCoinState"""
        self._machine.set_state(self._machine.no_coin_state)
        return "✅ 硬币已退还"

    def select_item(self) -> str:
        """选择商品：检查库存后决定进入 SoldState 还是 SoldOutState"""
        if self._machine.inventory > 0:
            self._machine.set_state(self._machine.sold_state)
            return "✅ 已选择商品，正在出货..."
        else:
            self._machine.set_state(self._machine.sold_out_state)
            return "❌ 商品已售罄"

    def dispense(self) -> str:
        """出货：需要先选择商品"""
        return "❌ 请先选择商品"


class SoldState(VendingMachineState):
    """
    售出状态 —— 售货机正在出货

    这是一个瞬时状态：出货完成后，根据剩余库存自动切换到 NoCoinState
    （还有库存）或 SoldOutState（库存耗尽）。此状态下忽略所有用户操作。
    """

    def insert_coin(self) -> str:
        """投币：出货中，请稍候"""
        return "⏳ 正在出货，请稍候..."

    def eject_coin(self) -> str:
        """退币：出货中，无法退币"""
        return "⏳ 正在出货，无法退币"

    def select_item(self) -> str:
        """选择商品：出货中，无法重新选择"""
        return "⏳ 正在出货，请稍候..."

    def dispense(self) -> str:
        """出货：减少库存，并根据剩余库存切换状态"""
        self._machine.release_item()
        if self._machine.inventory > 0:
            self._machine.set_state(self._machine.no_coin_state)
            return "🎁 商品已出货！请取走商品"
        else:
            self._machine.set_state(self._machine.sold_out_state)
            return "🎁 商品已出货！商品已售罄，欢迎下次光临"


class SoldOutState(VendingMachineState):
    """
    售罄状态 —— 售货机库存为空

    此状态下不接受任何用户操作，所有操作均返回提示信息。
    需要管理员补充库存后才能恢复服务。
    """

    def insert_coin(self) -> str:
        """投币：已售罄"""
        return "❌ 商品已售罄，无法投币"

    def eject_coin(self) -> str:
        """退币：已售罄且无币"""
        return "❌ 商品已售罄，且未投入硬币"

    def select_item(self) -> str:
        """选择商品：无货可选"""
        return "❌ 商品已售罄，无法选择"

    def dispense(self) -> str:
        """出货：无货可出"""
        return "❌ 商品已售罄，无法出货"


# ═══════════════════════════════════════════════════════════════════════════════
# Context（上下文）—— 持有当前状态，将请求委托给状态对象处理
# ═══════════════════════════════════════════════════════════════════════════════

class VendingMachine:
    """
    自动售货机 —— 状态模式的 Context（上下文）

    职责：
    1. 持有当前状态对象的引用
    2. 将用户操作委托给当前状态对象处理
    3. 维护售货机的内部数据（如库存数量）
    4. 提供状态切换接口供状态对象调用

    状态模式的核心优势在这里体现：VendingMachine 不需要用大量 if-else
    来判断当前状态，而是将行为委托给当前的状态对象，每个状态自己决定
    如何响应请求以及是否切换状态。
    """

    def __init__(self, inventory: int = 5):
        """
        Args:
            inventory: 初始库存数量，默认 5 个商品
        """
        self._inventory = inventory
        self._total_sold = 0  # 累计售出数量

        # 创建所有状态实例 —— 每个状态持有对该机器的引用
        self.no_coin_state: VendingMachineState = NoCoinState(self)
        self.has_coin_state: VendingMachineState = HasCoinState(self)
        self.sold_state: VendingMachineState = SoldState(self)
        self.sold_out_state: VendingMachineState = SoldOutState(self)

        # 初始状态：有库存则等待投币，否则售罄
        if self._inventory > 0:
            self._state: VendingMachineState = self.no_coin_state
        else:
            self._state: VendingMachineState = self.sold_out_state

    @property
    def inventory(self) -> int:
        """当前库存数量"""
        return self._inventory

    @property
    def total_sold(self) -> int:
        """累计售出数量"""
        return self._total_sold

    @property
    def state(self) -> VendingMachineState:
        """当前状态（只读）"""
        return self._state

    def set_state(self, state: VendingMachineState):
        """
        切换状态 —— 供具体状态类调用，实现状态自转移

        这是状态模式的核心机制：状态对象在执行操作后，通过调用此方法
        来改变 Context 的当前状态，从而实现"操作 + 状态迁移"的原子性。
        """
        old_state = self._state
        self._state = state
        print(f"  🔄 状态迁移: {old_state} → {state}")

    def release_item(self):
        """释放一个商品（减少库存，增加售出计数）"""
        if self._inventory > 0:
            self._inventory -= 1
            self._total_sold += 1

    def refill(self, count: int):
        """
        补充库存 —— 管理员操作

        当售货机处于 SoldOutState 时，补充库存可以恢复服务。
        """
        self._inventory += count
        if isinstance(self._state, SoldOutState) and self._inventory > 0:
            self.set_state(self.no_coin_state)
        print(f"📦 已补充 {count} 件商品，当前库存: {self._inventory}")

    # ── 委托方法：将操作委托给当前状态对象 ──

    def insert_coin(self) -> str:
        """投币 —— 委托给当前状态处理"""
        result = self._state.insert_coin()
        print(f"  [{self._state}] insert_coin() → {result}")
        return result

    def eject_coin(self) -> str:
        """退币 —— 委托给当前状态处理"""
        result = self._state.eject_coin()
        print(f"  [{self._state}] eject_coin() → {result}")
        return result

    def select_item(self) -> str:
        """选择商品 —— 委托给当前状态处理"""
        result = self._state.select_item()
        print(f"  [{self._state}] select_item() → {result}")
        return result

    def dispense(self) -> str:
        """出货 —— 委托给当前状态处理"""
        result = self._state.dispense()
        print(f"  [{self._state}] dispense() → {result}")
        return result

    def __str__(self) -> str:
        return (
            f"VendingMachine(状态={self._state}, "
            f"库存={self._inventory}, 已售={self._total_sold})"
        )


# ═══════════════════════════════════════════════════════════════════════════════
# 实践案例：交通信号灯
# ═══════════════════════════════════════════════════════════════════════════════

class TrafficLightState(ABC):
    """
    交通灯状态接口

    交通灯的状态转换是典型的有限状态机（FSM）：
    Red(红) → Green(绿) → Yellow(黄) → Red(红) → ...
    每个状态持续一定时间后自动切换到下一个状态。
    """

    def __init__(self, light: "TrafficLight"):
        self._light = light

    @abstractmethod
    def handle(self) -> str:
        """处理当前状态（亮灯 + 自动切换到下一状态）"""
        pass

    @abstractmethod
    def get_color(self) -> str:
        """返回当前灯光颜色名称"""
        pass

    def __str__(self) -> str:
        return self.get_color()


class RedLight(TrafficLightState):
    """红灯状态 —— 持续 5 秒后切换到绿灯"""

    def handle(self) -> str:
        result = "🔴 红灯亮起 —— 请停车等待"
        # 自动状态切换：红灯 → 绿灯
        self._light.set_state(self._light.green_light)
        return result

    def get_color(self) -> str:
        return "红色"


class GreenLight(TrafficLightState):
    """绿灯状态 —— 持续 4 秒后切换到黄灯"""

    def handle(self) -> str:
        result = "🟢 绿灯亮起 —— 请通行"
        # 自动状态切换：绿灯 → 黄灯
        self._light.set_state(self._light.yellow_light)
        return result

    def get_color(self) -> str:
        return "绿色"


class YellowLight(TrafficLightState):
    """黄灯状态 —— 持续 2 秒后切换到红灯"""

    def handle(self) -> str:
        result = "🟡 黄灯亮起 —— 请注意减速"
        # 自动状态切换：黄灯 → 红灯
        self._light.set_state(self._light.red_light)
        return result

    def get_color(self) -> str:
        return "黄色"


class TrafficLight:
    """
    交通信号灯 —— 状态模式的 Context

    信号灯按 红→绿→黄→红 的顺序自动循环，
    每个状态知道自己的下一个状态是什么。
    """

    def __init__(self):
        # 创建所有状态实例
        self.red_light: TrafficLightState = RedLight(self)
        self.green_light: TrafficLightState = GreenLight(self)
        self.yellow_light: TrafficLightState = YellowLight(self)

        # 初始状态：红灯（模拟现实中的信号灯上电默认状态）
        self._state: TrafficLightState = self.red_light
        self._cycle_count = 0

    @property
    def current_color(self) -> str:
        """当前灯光颜色"""
        return self._state.get_color()

    @property
    def cycle_count(self) -> int:
        """已完成的状态循环次数"""
        return self._cycle_count

    def set_state(self, state: TrafficLightState):
        """切换状态 —— 供具体状态类调用"""
        self._state = state

    def tick(self) -> str:
        """
        信号灯每走一个 tick 就执行当前状态的 handle()，
        handle() 内部会自动完成状态切换。
        """
        self._cycle_count += 1
        result = self._state.handle()
        print(f"  [Tick {self._cycle_count}] {result}")
        return result

    def __str__(self) -> str:
        return f"TrafficLight(当前={self._state}, 周期={self._cycle_count})"


# ═══════════════════════════════════════════════════════════════════════════════
# 演示入口
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # ── 自动售货机演示 ──
    print("=" * 60)
    print("1. 自动售货机 —— 状态模式演示")
    print("=" * 60)

    machine = VendingMachine(inventory=2)
    print(f"初始状态: {machine}\n")

    # 场景1: 正常购买流程
    print("--- 场景1: 正常购买 ---")
    machine.insert_coin()   # NoCoin → HasCoin
    machine.select_item()   # HasCoin → Sold
    machine.dispense()      # Sold → NoCoin（还有库存）
    print(f"当前状态: {machine}\n")

    # 场景2: 投币后退币
    print("--- 场景2: 投币后退币 ---")
    machine.insert_coin()   # NoCoin → HasCoin
    machine.eject_coin()    # HasCoin → NoCoin
    print(f"当前状态: {machine}\n")

    # 场景3: 最后一个商品（触发售罄）
    print("--- 场景3: 购买最后一个商品 ---")
    machine.insert_coin()   # NoCoin → HasCoin
    machine.select_item()   # HasCoin → Sold
    machine.dispense()      # Sold → SoldOut（库存耗尽）
    print(f"当前状态: {machine}\n")

    # 场景4: 售罄后投币
    print("--- 场景4: 售罄后尝试投币 ---")
    machine.insert_coin()   # 售罄状态，拒绝
    print(f"当前状态: {machine}\n")

    # 场景5: 补货后恢复
    print("--- 场景5: 管理员补货 ---")
    machine.refill(3)
    print(f"当前状态: {machine}\n")

    # ── 交通信号灯演示 ──
    print("\n" + "=" * 60)
    print("2. 交通信号灯 —— 状态模式演示")
    print("=" * 60)

    light = TrafficLight()
    print(f"初始状态: {light}\n")

    print("--- 信号灯循环 6 个 tick ---")
    for _ in range(6):
        light.tick()
    print(f"最终状态: {light}")
