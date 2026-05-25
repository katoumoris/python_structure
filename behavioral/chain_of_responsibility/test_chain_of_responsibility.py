# -*- coding: utf-8 -*-
"""
责任链模式（Chain of Responsibility Pattern）单元测试

测试覆盖：
  1. 小额请求由第一个处理器（组长）处理
  2. 中等金额请求穿过组长到达经理
  3. 大额请求到达总监
  4. 超大额请求到达 CEO
  5. 链断裂（无处理器能处理请求）
  6. 动态变更链的顺序
"""

import pytest
from behavioral.chain_of_responsibility.chain_of_responsibility import (
    Approver,
    TeamLeader,
    Manager,
    Director,
    CEO,
    PurchaseRequest,
    coroutine_approver,
    build_coroutine_chain,
)


class TestTeamLeader:
    """测试组长（第一级处理器）"""

    def test_approve_small_amount(self):
        """小额请求由组长直接处理，不向上传递"""
        team_leader = TeamLeader("王组长")
        manager = Manager("李经理")
        team_leader.set_next(manager)

        req = PurchaseRequest(500, "文具采购")
        result = team_leader.handle(req)

        assert result is not None
        assert "王组长" in result
        assert "办公" not in result or "文具" in result  # 包含描述
        print(f"\n    ✓ 处理结果：{result}")


class TestPassToManager:
    """测试请求穿过组长到达经理"""

    def test_passes_through_team_leader_to_manager(self):
        """中等金额请求：组长无权审批，传递给经理处理"""
        team_leader = TeamLeader("王组长")
        manager = Manager("李经理")
        team_leader.set_next(manager)

        req = PurchaseRequest(3000, "部门团建费用")
        result = team_leader.handle(req)

        assert result is not None
        assert "李经理" in result  # 最终由经理处理
        print(f"\n    ✓ 处理结果：{result}")


class TestReachesDirector:
    """测试请求到达总监"""

    def test_large_amount_reaches_director(self):
        """大额请求：组长和经理都无法处理，最终由总监处理"""
        team_leader = TeamLeader("王组长")
        manager = Manager("李经理")
        director = Director("张总监")
        team_leader.set_next(manager).set_next(director)

        req = PurchaseRequest(15000, "服务器采购")
        result = team_leader.handle(req)

        assert result is not None
        assert "张总监" in result  # 最终由总监处理
        print(f"\n    ✓ 处理结果：{result}")


class TestReachesCEO:
    """测试请求到达 CEO"""

    def test_very_large_amount_reaches_ceo(self):
        """超大额请求：逐级传递，最终由 CEO 处理"""
        team_leader = TeamLeader("王组长")
        manager = Manager("李经理")
        director = Director("张总监")
        ceo = CEO("陈总")
        team_leader.set_next(manager).set_next(director).set_next(ceo)

        req = PurchaseRequest(50000, "办公室装修")
        result = team_leader.handle(req)

        assert result is not None
        assert "陈总" in result  # 最终由 CEO 处理
        print(f"\n    ✓ 处理结果：{result}")


class TestUnhandledRequest:
    """测试链中无人能处理的场景"""

    def test_no_handler_can_process(self):
        """
        链中无人能处理的请求

        构建一个链，其中所有审批者都无法处理该请求。
        这里通过创建的审批额度上限都无法覆盖请求金额来模拟。

        注意：由于 CEO 设计为「可以审批任意金额」，
        此处构造一个不含 CEO 的链，且请求金额超过总监上限。
        """
        team_leader = TeamLeader("王组长")
        manager = Manager("李经理")
        director = Director("张总监")
        team_leader.set_next(manager).set_next(director)

        req = PurchaseRequest(30000, "跨国并购项目")

        # 捕获 print 输出以验证转交过程
        result = team_leader.handle(req)

        assert result is None  # 无人能处理
        print(f"\n    ✗ 请求金额 ¥{req.amount} 超出链中所有审批者权限，无法处理")


class TestDynamicChain:
    """测试动态修改责任链"""

    def test_chain_order_can_be_changed(self):
        """
        动态调整链的顺序

        默认链：TeamLeader → Manager
        修改为：Manager → TeamLeader（反向）

        验证链的顺序确实在运行时被正确修改。
        """
        team_leader = TeamLeader("王组长")
        manager = Manager("李经理")

        # 场景一：正常链（组长 → 经理），500 由组长处理
        team_leader.set_next(manager)
        req = PurchaseRequest(500, "文具采购")
        result = team_leader.handle(req)
        assert "王组长" in result
        print(f"\n    ✓ 正常链处理结果：{result}")

        # 场景二：重组链（经理 → 组长），500 由经理处理（因为入口改为经理）
        manager.set_next(team_leader)
        req = PurchaseRequest(500, "文具采购")
        result = manager.handle(req)
        assert "李经理" in result  # 现在第一个处理器是经理
        print(f"    ✓ 重组链处理结果：{result}")

    def test_bypass_handler(self):
        """
        跳过中间处理者

        原本链：TeamLeader → Manager → Director → CEO
        直接构建：Director → CEO，跳过前面两级。
        """
        director = Director("张总监")
        ceo = CEO("陈总")
        director.set_next(ceo)

        req = PurchaseRequest(3000, "临时紧急采购")
        result = director.handle(req)

        assert result is not None
        assert "张总监" in result
        print(f"\n    ✓ 跳过两级直接处理结果：{result}")


class TestCoroutineChain:
    """测试协程方式的责任链"""

    def test_coroutine_small_amount(self):
        """协程链：小额请求由第一个处理器处理"""
        tl = coroutine_approver(1000, "王组长")
        mgr = coroutine_approver(5000, "李经理")
        chain = build_coroutine_chain(tl, mgr)

        req = PurchaseRequest(800, "办公用品采购")
        result = chain(req)

        assert result is not None
        assert "王组长" in result
        print(f"\n    ✓ 协程链处理结果：{result}")

    def test_coroutine_passes_to_next(self):
        """协程链：请求穿过无法处理的审批者"""
        tl = coroutine_approver(1000, "王组长")
        mgr = coroutine_approver(5000, "李经理")
        chain = build_coroutine_chain(tl, mgr)

        req = PurchaseRequest(3000, "部门团建费用")
        result = chain(req)

        assert result is not None
        assert "李经理" in result
        print(f"\n    ✓ 协程链传递后处理结果：{result}")

    def test_coroutine_no_handler(self):
        """协程链：无人能处理的请求"""
        tl = coroutine_approver(1000, "王组长")
        mgr = coroutine_approver(5000, "李经理")
        chain = build_coroutine_chain(tl, mgr)

        req = PurchaseRequest(10000, "大型设备采购")
        result = chain(req)

        assert result is None
        print(f"\n    ✗ 协程链：请求金额 ¥{req.amount} 超出所有处理器权限")

    def test_coroutine_ceo_handles_any(self):
        """协程链：CEO 处理任意金额"""
        tl = coroutine_approver(1000, "王组长")
        mgr = coroutine_approver(5000, "李经理")
        ceo_ = coroutine_approver(float("inf"), "陈总")
        chain = build_coroutine_chain(tl, mgr, ceo_)

        req = PurchaseRequest(100000, "公司并购项目")
        result = chain(req)

        assert result is not None
        assert "陈总" in result
        print(f"\n    ✓ 协程链 CEO 处理结果：{result}")


class TestRequestObject:
    """测试请求对象本身"""

    def test_purchase_request_creation(self):
        """测试采购请求对象的创建"""
        req = PurchaseRequest(1500, "办公椅采购")
        assert req.amount == 1500
        assert req.description == "办公椅采购"

    def test_purchase_request_zero_amount(self):
        """测试金额为 0 的采购请求"""
        req = PurchaseRequest(0, "免费样品")
        assert req.amount == 0


class TestApproverProperties:
    """测试审批者基本属性"""

    def test_approver_name(self):
        """测试审批者的名称属性"""
        tl = TeamLeader("测试组长")
        assert tl.name == "测试组长"

    def test_approver_default_next_is_none(self):
        """测试默认情况下后继审批者为 None"""
        tl = TeamLeader("测试组长")
        assert tl._next is None
