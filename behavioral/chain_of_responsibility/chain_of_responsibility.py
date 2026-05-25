# -*- coding: utf-8 -*-
"""
责任链模式（Chain of Responsibility Pattern）实现

使多个对象都有机会处理请求，从而避免请求的发送者和接收者之间的耦合。
将这些对象连成一条链，并沿着这条链传递请求，直到有一个对象处理它为止。

本示例以"费用审批"为场景：
  - Approver:        抽象审批者（Handler）
  - TeamLeader:      组长，可审批 <=1000 元的费用
  - Manager:         经理，可审批 <=5000 元的费用
  - Director:        总监，可审批 <=20000 元的费用
  - CEO:             首席执行官，可审批任意金额的费用

提供两种实现方式：
  1. 经典 OOP 链表方式
  2. Pythonic 协程（coroutine）方式
"""

from abc import ABC, abstractmethod
from typing import Optional
from functools import wraps


# ══════════════════════════════════════════════════════════════════════════════
# 方式一：经典 OOP 链表实现
# ══════════════════════════════════════════════════════════════════════════════

class Approver(ABC):
    """
    抽象审批者（Handler）

    定义处理请求的接口，并维护一个指向后继审批者的引用。
    通过 set_next() 将多个审批者连接成一条链。
    """

    def __init__(self, name: str):
        """
        初始化审批者

        Args:
            name: 审批者姓名/职位标识
        """
        self._name = name
        self._next: Optional["Approver"] = None  # 后继审批者

    @property
    def name(self) -> str:
        """返回审批者名称"""
        return self._name

    def set_next(self, handler: "Approver") -> "Approver":
        """
        设置链中的下一个审批者

        返回 handler 以支持链式调用：
            team_leader.set_next(manager).set_next(director).set_next(ceo)

        Args:
            handler: 下一个审批者

        Returns:
            返回传入的 handler，便于链式构建
        """
        self._next = handler
        return handler

    def handle(self, request: "PurchaseRequest") -> Optional[str]:
        """
        处理请求的入口方法

        先尝试由当前审批者处理，如果不能处理，
        则将请求传递给下一个审批者。

        Args:
            request: 采购请求

        Returns:
            处理结果字符串，若链中无人能处理则返回 None
        """
        if self._handle_internal(request):
            return f"{self._name} 审批通过：{request.description}（金额 ¥{request.amount}）"
        elif self._next is not None:
            print(f"    ↪ {self._name} 无权审批，转交上级...")
            return self._next.handle(request)
        else:
            print(f"    ✗ {self._name} 无法审批，且无上级可转交！")
            return None

    @abstractmethod
    def _handle_internal(self, request: "PurchaseRequest") -> bool:
        """
        内部处理逻辑（子类必须实现）

        判断当前审批者是否有权处理该请求。

        Args:
            request: 采购请求

        Returns:
            True 表示可以处理，False 表示无法处理
        """
        pass


class TeamLeader(Approver):
    """
    组长（ConcreteHandler）

    可以审批金额不超过 1000 元的费用。
    """

    def _handle_internal(self, request: "PurchaseRequest") -> bool:
        """组长可审批 <=1000 元的请求"""
        return request.amount <= 1000


class Manager(Approver):
    """
    经理（ConcreteHandler）

    可以审批金额不超过 5000 元的费用。
    """

    def _handle_internal(self, request: "PurchaseRequest") -> bool:
        """经理可审批 <=5000 元的请求"""
        return request.amount <= 5000


class Director(Approver):
    """
    总监（ConcreteHandler）

    可以审批金额不超过 20000 元的费用。
    """

    def _handle_internal(self, request: "PurchaseRequest") -> bool:
        """总监可审批 <=20000 元的请求"""
        return request.amount <= 20000


class CEO(Approver):
    """
    首席执行官（ConcreteHandler — 终点）

    可以审批任意金额的费用。
    作为链的末端，确保所有合法请求最终都能被处理。
    """

    def _handle_internal(self, request: "PurchaseRequest") -> bool:
        """CEO 可审批任意金额的请求"""
        return True


# ══════════════════════════════════════════════════════════════════════════════
# 方式二：Pythonic 协程（coroutine）实现
# ══════════════════════════════════════════════════════════════════════════════

def coroutine_approver(max_amount: float, name: str):
    """
    基于协程的审批者

    使用 Python 生成器的 yield 语法实现责任链模式。
    协程在 yield 处暂停，等待外部发送请求，处理完后
    将请求原样返回给调用方继续传递给下一个协程。

    这是一种更 Pythonic 的实现方式，避免了类的继承层次。

    Args:
        max_amount: 该审批者可审批的最高金额
        name: 审批者名称

    Yields:
        接收 PurchaseRequest，若可审批则返回结果字符串，
        否则返回 False 表示需要继续传递。
    """
    while True:
        request = yield
        if request.amount <= max_amount:
            yield f"{name}（协程）审批通过：{request.description}（金额 ¥{request.amount}）"
        else:
            yield False


def build_coroutine_chain(*approvers):
    """
    将多个协程审批者连接成链

    每个协程先启动（prime），然后链式传递请求。
    任一审批者处理成功则终止传递。

    Args:
        *approvers: 协程审批者列表

    Returns:
        一个可调用的函数，接受 PurchaseRequest 并返回处理结果
    """
    # 启动（prime）所有协程：执行到第一个 yield 处
    coroutines = []
    for coro in approvers:
        next(coro)  # 启动协程，使其在 yield 处暂停
        coroutines.append(coro)

    def process(request: "PurchaseRequest") -> Optional[str]:
        """将请求沿协程链传递"""
        for coro in coroutines:
            result = coro.send(request)  # 将请求发送给当前审批者并获取结果
            next(coro)  # 将协程推进到下一个 yield，准备接收下一次请求
            if result is not False:
                print(f"    ✓ 协程链处理成功：{result}")
                return result
            else:
                print(f"    ↪ 协程链：当前审批者无法处理，继续传递...")
        print(f"    ✗ 协程链：无人能处理该请求！")
        return None

    return process


# ══════════════════════════════════════════════════════════════════════════════
# 请求类
# ══════════════════════════════════════════════════════════════════════════════

class PurchaseRequest:
    """
    采购请求

    封装了需要被审批的费用信息。

    Attributes:
        amount: 费用金额
        description: 费用描述
    """

    def __init__(self, amount: float, description: str):
        """
        初始化采购请求

        Args:
            amount: 费用金额（元）
            description: 费用描述
        """
        self.amount = amount
        self.description = description


# ══════════════════════════════════════════════════════════════════════════════
# 演示入口
# ══════════════════════════════════════════════════════════════════════════════

def demo_oop_chain():
    """
    演示经典 OOP 链表方式的责任链模式

    构建链：TeamLeader → Manager → Director → CEO
    """
    print("=" * 60)
    print("  经典 OOP 链表方式")
    print("=" * 60)

    # 构建责任链
    team_leader = TeamLeader("王组长")
    manager = Manager("李经理")
    director = Director("张总监")
    ceo = CEO("陈总")

    # 连接链：TeamLeader → Manager → Director → CEO
    team_leader.set_next(manager).set_next(director).set_next(ceo)

    print("\n审批链：王组长 → 李经理 → 张总监 → 陈总\n")

    # 测试不同金额的请求
    requests = [
        PurchaseRequest(800, "办公用品采购"),
        PurchaseRequest(3000, "部门团建费用"),
        PurchaseRequest(15000, "服务器采购"),
        PurchaseRequest(50000, "办公室装修"),
    ]

    for req in requests:
        print(f">>> 提交审批：{req.description}（¥{req.amount}）")
        result = team_leader.handle(req)
        if result:
            print(f"    ✓ {result}\n")
        else:
            print(f"    ✗ 请求未被处理\n")


def demo_coroutine_chain():
    """
    演示 Pythonic 协程方式的责任链模式
    """
    print("\n" + "=" * 60)
    print("  Pythonic 协程（coroutine）方式")
    print("=" * 60)

    # 创建协程审批者
    tl = coroutine_approver(1000, "王组长")
    mgr = coroutine_approver(5000, "李经理")
    dir_ = coroutine_approver(20000, "张总监")
    ceo_ = coroutine_approver(float("inf"), "陈总")

    # 构建协程链
    chain = build_coroutine_chain(tl, mgr, dir_, ceo_)

    print("\n协程审批链：王组长 → 李经理 → 张总监 → 陈总\n")

    requests = [
        PurchaseRequest(800, "办公用品采购"),
        PurchaseRequest(3000, "部门团建费用"),
        PurchaseRequest(15000, "服务器采购"),
        PurchaseRequest(50000, "办公室装修"),
    ]

    for req in requests:
        print(f">>> 提交审批（协程）：{req.description}（¥{req.amount}）")
        result = chain(req)
        if result:
            print(f"    ✓ 最终结果：{result}\n")
        else:
            print(f"    ✗ 请求未被处理\n")


def demo_dynamic_chain():
    """
    演示动态修改责任链

    展示运行时可以自由调整链的顺序和组成，
    这是责任链模式的重要特性。
    """
    print("=" * 60)
    print("  动态修改责任链")
    print("=" * 60)

    team_leader = TeamLeader("王组长")
    manager = Manager("李经理")
    director = Director("张总监")
    ceo = CEO("陈总")

    # 默认链：TeamLeader → Manager → Director → CEO
    team_leader.set_next(manager).set_next(director).set_next(ceo)

    # 模拟特殊场景：组长请假，直接将请求交给经理
    print("\n场景一：组长请假，链变为 Manager → Director → CEO")
    manager.set_next(director).set_next(ceo)

    req = PurchaseRequest(800, "办公用品采购")
    print(f">>> 提交审批：{req.description}（¥{req.amount}）")
    result = manager.handle(req)
    print(f"    ✓ {result}\n")

    # 场景二：紧急审批，直接提交给 CEO
    print("场景二：紧急审批，直接提交给 CEO")
    req = PurchaseRequest(3000, "紧急设备维修")
    print(f">>> 提交审批：{req.description}（¥{req.amount}）")
    result = ceo.handle(req)
    print(f"    ✓ {result}\n")


if __name__ == "__main__":
    demo_oop_chain()
    demo_coroutine_chain()
    demo_dynamic_chain()
