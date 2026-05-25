"""
中介者模式 (Mediator Pattern) 实现

用一个中介对象来封装一系列对象之间的交互。
中介者使各对象之间不需要显式地相互引用，从而使其耦合松散，
并且可以独立地改变它们之间的交互。

结构: Colleague ←→ Mediator ←→ Colleague
      各同事对象只知道中介者，不知道其他同事
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional


# ═══════════════════════════════════════════════════════════════════════════════
# 聊天室场景 —— 中介者模式标准示例
# ═══════════════════════════════════════════════════════════════════════════════

class ChatRoom(ABC):
    """中介者接口 —— 定义消息传递的契约

    所有具体中介者必须实现 send_message 方法，
    各同事对象通过此方法与中介者交互。
    """

    @abstractmethod
    def send_message(self, sender: User, message: str, receiver_name: Optional[str] = None):
        """发送消息 —— 由中介者负责路由到目标用户

        Args:
            sender: 发送消息的用户
            message: 消息内容
            receiver_name: 目标用户名（None 表示广播给所有人）
        """
        pass


class ChatRoomImpl(ChatRoom):
    """具体中介者 —— 聊天室实现

    负责管理所有注册用户，并在用户之间路由消息。
    用户之间从不直接引用彼此，所有通信都通过本中介者完成。
    """

    def __init__(self, name: str = "#general"):
        self._name = name
        self._users: dict[str, User] = {}  # 用户名 → User 对象的映射

    # ── 用户管理 ─────────────────────────────────────────────────────────────

    def register(self, user: User):
        """注册用户到聊天室（建立同事→中介者的关联）"""
        if user.name in self._users:
            raise ValueError(f"用户名 '{user.name}' 已被占用")
        self._users[user.name] = user
        print(f"  → {user.name} 加入了聊天室 [{self._name}]")

    def unregister(self, user: User):
        """用户离开聊天室"""
        if user.name in self._users:
            del self._users[user.name]
            print(f"  → {user.name} 离开了聊天室 [{self._name}]")

    def get_user(self, name: str) -> Optional[User]:
        """按名字查找用户"""
        return self._users.get(name)

    @property
    def online_users(self) -> list[str]:
        """当前在线用户列表（只读）"""
        return list(self._users.keys())

    # ── 消息路由（核心逻辑）──────────────────────────────────────────────────

    def send_message(self, sender: User, message: str, receiver_name: Optional[str] = None):
        """将消息从发送者路由到目标接收者

        路由逻辑：
        - 如果指定了 receiver_name → 点对点私聊
        - 如果 receiver_name 为 None → 广播给所有人
        """
        sender_name = sender.name

        if receiver_name is not None:
            # ── 私聊：仅发送给指定用户 ──
            receiver = self._users.get(receiver_name)
            if receiver is None:
                print(f"❌ 用户 '{receiver_name}' 不在聊天室中")
                return
            print(f"[{sender_name}] → [{receiver_name}]: {message}")
            receiver.receive(sender_name, message)
        else:
            # ── 广播：发送给除发送者外的所有人 ──
            print(f"[{sender_name}] → [所有人]: {message}")
            for name, user in self._users.items():
                if name != sender_name:
                    user.receive(sender_name, message)

    def __str__(self):
        return f"ChatRoom({self._name}, 在线: {len(self._users)}人)"


# ═══════════════════════════════════════════════════════════════════════════════
# Colleague（同事类）—— 通过中介者相互通信
# ═══════════════════════════════════════════════════════════════════════════════

class User(ABC):
    """同事基类 —— 所有通过中介者通信的对象

    关键约束：同事对象之间永远不直接引用对方，
    只持有中介者的引用，通信完全委托给中介者。
    """

    def __init__(self, name: str):
        self._name = name

    @property
    def name(self) -> str:
        return self._name

    @abstractmethod
    def send(self, message: str, receiver_name: Optional[str] = None):
        """发送消息 —— 委托中介者处理"""
        pass

    @abstractmethod
    def receive(self, sender_name: str, message: str):
        """接收消息 —— 由中介者回调"""
        pass


class ChatUser(User):
    """具体同事 —— 聊天室用户

    每个 ChatUser 知道自己所属的聊天室（中介者），
    但完全不知道聊天室中有哪些其他用户。
    发送消息时只告诉中介者"我要发什么、发给谁"，
    由中介者负责找到目标并传递。
    """

    def __init__(self, name: str, chat_room: ChatRoomImpl):
        super().__init__(name)
        self._chat_room = chat_room
        self._received_messages: list[str] = []  # 收到的消息记录

    def send(self, message: str, receiver_name: Optional[str] = None):
        """发送消息 —— 将请求委托给聊天室（中介者）"""
        self._chat_room.send_message(self, message, receiver_name)

    def receive(self, sender_name: str, message: str):
        """接收消息 —— 由聊天室回调，记录并打印"""
        formatted = f"[{self._name} 收到] 来自 {sender_name}: {message}"
        self._received_messages.append(formatted)
        print(f"    {formatted}")

    @property
    def received_messages(self) -> list[str]:
        """返回已接收消息的只读副本"""
        return list(self._received_messages)

    def __str__(self):
        return f"ChatUser({self._name})"


# ═══════════════════════════════════════════════════════════════════════════════
# 空中交通管制场景 —— 中介者模式的实际应用
# ═══════════════════════════════════════════════════════════════════════════════

class AirTrafficControl(ABC):
    """空中交通管制塔台接口 —— 中介者

    飞机之间不直接通信，所有起降请求必须通过塔台协调。
    塔台统一管理跑道资源，防止碰撞。
    """

    @abstractmethod
    def request_landing(self, aircraft: Aircraft):
        """飞机请求降落 —— 塔台判断是否可以降落

        Args:
            aircraft: 请求降落的飞机
        """
        pass

    @abstractmethod
    def request_takeoff(self, aircraft: Aircraft):
        """飞机请求起飞 —— 塔台安排起飞顺序

        Args:
            aircraft: 请求起飞的飞机
        """
        pass

    @abstractmethod
    def notify_landed(self, aircraft: Aircraft):
        """飞机降落完成通知 —— 释放跑道"""
        pass

    @abstractmethod
    def notify_departed(self, aircraft: Aircraft):
        """飞机起飞完成通知 —— 释放跑道"""
        pass


class ControlTower(AirTrafficControl):
    """具体塔台实现 —— 跑道资源协调

    核心规则：
    - 同一时刻只能有一架飞机在跑道上
    - 飞机之间不知道彼此的存在，只与塔台交互
    - 塔台维护等待队列，按先到先服务调度
    """

    def __init__(self):
        self._aircrafts: dict[str, Aircraft] = {}  # 航班号 → 飞机对象
        self._runway_busy: bool = False             # 跑道是否被占用
        self._landing_queue: list[Aircraft] = []     # 降落等待队列
        self._takeoff_queue: list[Aircraft] = []     # 起飞等待队列
        self._log: list[str] = []                    # 运行日志

    # ── 飞机注册 ─────────────────────────────────────────────────────────────

    def register(self, aircraft: Aircraft):
        """飞机进入管制空域"""
        self._aircrafts[aircraft.flight_id] = aircraft
        self._log.append(f"  ✈  {aircraft.flight_id} 进入管制空域")

    # ── 降落流程 ─────────────────────────────────────────────────────────────

    def request_landing(self, aircraft: Aircraft):
        """飞机请求降落 —— 有空位则降落，否则进入等待队列"""
        self._log.append(f"  ⬇ {aircraft.flight_id} 请求降落")

        if not self._runway_busy:
            # 跑道空闲 → 立即允许降落
            self._runway_busy = True
            aircraft.receive_clearance("允许降落")
        else:
            # 跑道被占用 → 进入等待队列
            self._landing_queue.append(aircraft)
            aircraft.receive_clearance("等待降落（跑道被占用）")

    def notify_landed(self, aircraft: Aircraft):
        """降落完成 → 释放跑道，处理等待队列"""
        self._log.append(f"  ✓ {aircraft.flight_id} 降落完成")
        self._runway_busy = False
        self._process_next()

    # ── 起飞流程 ─────────────────────────────────────────────────────────────

    def request_takeoff(self, aircraft: Aircraft):
        """飞机请求起飞 —— 有空位则起飞，否则进入等待队列"""
        self._log.append(f"  ⬆ {aircraft.flight_id} 请求起飞")

        if not self._runway_busy:
            self._runway_busy = True
            aircraft.receive_clearance("允许起飞")
        else:
            self._takeoff_queue.append(aircraft)
            aircraft.receive_clearance("等待起飞（跑道被占用）")

    def notify_departed(self, aircraft: Aircraft):
        """起飞完成 → 释放跑道，处理等待队列"""
        self._log.append(f"  ✓ {aircraft.flight_id} 起飞完成")
        self._runway_busy = False
        self._aircrafts.pop(aircraft.flight_id, None)
        self._process_next()

    # ── 调度器 ───────────────────────────────────────────────────────────────

    def _process_next(self):
        """处理下一个等待的飞机 —— 降落优先于起飞"""
        if self._landing_queue:
            # 降落优先（安全策略）
            next_aircraft = self._landing_queue.pop(0)
            self._runway_busy = True
            self._log.append(f"  ▶ 从降落队列调度 {next_aircraft.flight_id}")
            next_aircraft.receive_clearance("允许降落")
        elif self._takeoff_queue:
            next_aircraft = self._takeoff_queue.pop(0)
            self._runway_busy = True
            self._log.append(f"  ▶ 从起飞队列调度 {next_aircraft.flight_id}")
            next_aircraft.receive_clearance("允许起飞")

    @property
    def runway_busy(self) -> bool:
        return self._runway_busy

    @property
    def log(self) -> list[str]:
        return list(self._log)

    def __str__(self):
        return (
            f"ControlTower("
            f"飞机数={len(self._aircrafts)}, "
            f"跑道={'占用' if self._runway_busy else '空闲'}, "
            f"降落队列={len(self._landing_queue)}, "
            f"起飞队列={len(self._takeoff_queue)})"
        )


class Aircraft(ABC):
    """飞机基类 —— 同事

    每架飞机只知道塔台（中介者），不知道其他飞机的存在。
    所有飞行动作需向塔台申请，从不与其他飞机直接协调。
    """

    def __init__(self, flight_id: str, tower: ControlTower):
        self._flight_id = flight_id
        self._tower = tower
        self._status: str = "巡航中"

    @property
    def flight_id(self) -> str:
        return self._flight_id

    @property
    def status(self) -> str:
        return self._status

    @abstractmethod
    def request_landing(self):
        """向塔台请求降落"""
        pass

    @abstractmethod
    def complete_landing(self):
        """降落完成，通知塔台"""
        pass


class CommercialAircraft(Aircraft):
    """商用客机 —— 具体同事实现

    演示完整的降落流程：请求 → 等待许可 → 执行降落 → 通知完成
    """

    def __init__(self, flight_id: str, tower: ControlTower, airline: str = "未知航空"):
        super().__init__(flight_id, tower)
        self._airline = airline

    def request_landing(self):
        """向塔台请求降落许可 —— 通过中介者"""
        print(f"  ✈ [{self._airline} {self._flight_id}] 请求降落")
        self._tower.request_landing(self)

    def request_takeoff(self):
        """向塔台请求起飞许可"""
        print(f"  ✈ [{self._airline} {self._flight_id}] 请求起飞")
        self._tower.request_takeoff(self)

    def receive_clearance(self, permission: str):
        """收到塔台指令 —— 由中介者回调"""
        self._status = permission
        print(f"    [{self._flight_id}] 收到指令: {permission}")

        if permission == "允许降落":
            # 模拟降落过程，完成后通知塔台
            self.complete_landing()
        elif permission == "允许起飞":
            self.complete_takeoff()

    def complete_landing(self):
        """降落完成 → 通知塔台跑道已释放"""
        self._status = "已降落"
        self._tower.notify_landed(self)

    def complete_takeoff(self):
        """起飞完成 → 通知塔台跑道已释放"""
        self._status = "已起飞"
        self._tower.notify_departed(self)

    def __str__(self):
        return f"{self._airline} {self._flight_id} ({self._status})"


# ═══════════════════════════════════════════════════════════════════════════════
# 演示入口
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # ── 场景一：聊天室 ───────────────────────────────────────────────────────
    print("=" * 60)
    print("场景一：聊天室 —— 中介者模式演示")
    print("=" * 60)

    # 创建聊天室（中介者）
    chat_room = ChatRoomImpl("Python学习小组")

    # 创建用户并注册到聊天室
    alice = ChatUser("Alice", chat_room)
    bob = ChatUser("Bob", chat_room)
    charlie = ChatUser("Charlie", chat_room)

    chat_room.register(alice)
    chat_room.register(bob)
    chat_room.register(charlie)
    print(f"  → 在线用户: {chat_room.online_users}\n")

    # ── 广播消息：Alice 向所有人发送消息 ──
    print("--- 广播消息 ---")
    alice.send("大家好！今天一起学习设计模式吗？")

    # ── 私聊消息：Bob 私聊 Charlie ──
    print("\n--- 私聊消息 ---")
    bob.send("Charlie，待会帮我看看中介者模式的实现", receiver_name="Charlie")

    # ── 私聊消息：Charlie 回复 Bob ──
    print("\n--- 私聊回复 ---")
    charlie.send("没问题！先看看 demo 输出", receiver_name="Bob")

    # ── 广播：Charlie 对所有人 ──
    print("\n--- 广播 ---")
    charlie.send("好的，我们开始吧！")

    print(f"\n{chat_room}")

    # ── 场景二：空中交通管制 ────────────────────────────────────────────────
    print("\n\n" + "=" * 60)
    print("场景二：空中交通管制 —— 中介者模式实际应用")
    print("=" * 60)

    # 创建塔台（中介者）
    tower = ControlTower()

    # 创建飞机并注册
    ca101 = CommercialAircraft("CA101", tower, "中国国航")
    mu202 = CommercialAircraft("MU202", tower, "东方航空")
    cz303 = CommercialAircraft("CZ303", tower, "南方航空")

    tower.register(ca101)
    tower.register(mu202)
    tower.register(cz303)

    # ── 模拟飞行场景 ──
    print("\n--- 第一架请求降落 ---")
    ca101.request_landing()      # 跑道空闲 → 立即降落

    print(f"\n  {tower}")

    print("\n--- 第二架请求降落（跑道被占用） ---")
    mu202.request_landing()      # 跑道被占 → 进入等待队列

    print(f"\n  {tower}")

    print("\n--- 第三架请求降落 ---")
    cz303.request_landing()      # 跑道仍被占 → 也进入队列

    print(f"\n  {tower}")

    # 此时 ca101 降落完成自动释放跑道 → mu202 获准降落
    # → mu202 降落完成 → cz303 获准降落

    print(f"\n  {tower}")
