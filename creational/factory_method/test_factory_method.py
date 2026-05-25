"""
工厂方法模式的 pytest 测试。

本测试文件验证：
1. 各具体 Creator 创建正确的具体 Product
2. 工厂方法被模板方法正确调用
3. 子类决定最终创建的产品类型（多态）
4. Python 特有变体（classmethod 工厂、__init_subclass__ 自动注册）的正确性
"""

from creational.factory_method.factory_method import (
    Truck,
    Ship,
    RoadLogistics,
    SeaLogistics,
    Logistics,
    LogisticsClassMethod,
    RoadLogisticsClassMethod,
    SeaLogisticsClassMethod,
    AutoRegistryLogistics,
)


# ═══════════════════════════════════════════════════════════════════════════
# 经典工厂方法模式测试
# ═══════════════════════════════════════════════════════════════════════════

class TestClassicFactoryMethod:
    """经典工厂方法模式 —— 通过抽象基类 + 子类重写实现"""

    def test_road_logistics_creates_truck(self):
        """
        验证 RoadLogistics 的工厂方法 create_transport() 返回 Truck 实例。

        工厂方法模式的核心承诺：RoadLogistics.create_transport()
        必须返回一个符合 Transport 接口的对象，此处为 Truck。
        """
        logistics = RoadLogistics()
        transport = logistics.create_transport()
        assert isinstance(transport, Truck)

    def test_road_logistics_delivers_by_road(self):
        """
        验证 RoadLogistics 通过模板方法 plan_delivery() 执行公路运输。

        plan_delivery() 是模板方法：它调用 create_transport()（工厂方法）
        然后调用 delvier()。此处验证端到端流程产出正确的运输描述。
        """
        logistics = RoadLogistics()
        result = logistics.plan_delivery()
        assert "卡车通过公路运输货物" in result

    def test_sea_logistics_creates_ship(self):
        """
        验证 SeaLogistics 的工厂方法 create_transport() 返回 Ship 实例。

        与 RoadLogistics 对称 —— 不同子类的工厂方法返回不同类型的产品。
        """
        logistics = SeaLogistics()
        transport = logistics.create_transport()
        assert isinstance(transport, Ship)

    def test_sea_logistics_delivers_by_sea(self):
        """
        验证 SeaLogistics 通过模板方法 plan_delivery() 执行海运。

        端到端验证：工厂方法创建 Ship → deliver() 返回海运描述。
        """
        logistics = SeaLogistics()
        result = logistics.plan_delivery()
        assert "轮船通过海路运输货物" in result

    def test_template_method_calls_factory_method(self):
        """
        验证 plan_delivery() 模板方法确实调用了 create_transport() 工厂方法。

        这是工厂方法模式的关键机制：
        1. 模板方法定义业务流程骨架（创建工具 → 使用工具）
        2. 工厂方法由子类决定创建哪种具体工具
        3. 基类只依赖抽象接口，不关心具体类型
        """
        for logistics_cls in [RoadLogistics, SeaLogistics]:
            logistics = logistics_cls()
            # plan_delivery() 内部调用 create_transport()，再调用 deliver()
            result = logistics.plan_delivery()
            assert isinstance(result, str)
            assert len(result) > 0
            assert "规划运输" in result  # 来自基类模板方法的固定前缀

    def test_subclass_determines_product_type(self):
        """
        验证「子类决定产品类型」—— 工厂方法模式的核心价值。

        调用相同的模板方法 plan_delivery()，
        但因子类不同而创建不同类型的产品（Truck vs Ship）。
        这体现了多态：同一接口，不同行为。
        """
        logistics_list: list[Logistics] = [RoadLogistics(), SeaLogistics()]
        results = [log.plan_delivery() for log in logistics_list]

        # 两个结果不同，因为创建了不同的产品
        assert results[0] != results[1]

        # 第一个使用 RoadLogistics → Truck → 公路
        assert "卡车" in results[0]
        assert "公路" in results[0]

        # 第二个使用 SeaLogistics → Ship → 海路
        assert "轮船" in results[1]
        assert "海路" in results[1]


# ═══════════════════════════════════════════════════════════════════════════
# Python 变体: @classmethod 工厂方法测试
# ═══════════════════════════════════════════════════════════════════════════

class TestClassMethodFactory:
    """验证 @classmethod 工厂方法变体的行为"""

    def test_road_logistics_classmethod_creates_truck(self):
        """
        无需实例化 Creator 即可创建 Product —— 类方法工厂的优势。

        经典模式需要 Logistics() 实例，而 classmethod 版本
        可以直接 RoadLogisticsClassMethod.create_transport()。
        """
        transport = RoadLogisticsClassMethod.create_transport()
        assert isinstance(transport, Truck)

    def test_sea_logistics_classmethod_creates_ship(self):
        """classmethod 变体：SeaLogisticsClassMethod.create_transport() → Ship"""
        transport = SeaLogisticsClassMethod.create_transport()
        assert isinstance(transport, Ship)

    def test_classmethod_template_works(self):
        """
        classmethod 版本的 plan_delivery() 同样可用。

        cls.create_transport() 根据 cls 的类型动态分派到正确的工厂方法。
        """
        result = RoadLogisticsClassMethod.plan_delivery()
        assert "卡车" in result
        assert "公路" in result

        result = SeaLogisticsClassMethod.plan_delivery()
        assert "轮船" in result
        assert "海路" in result


# ═══════════════════════════════════════════════════════════════════════════
# Python 变体: __init_subclass__ 自动注册测试
# ═══════════════════════════════════════════════════════════════════════════

class TestAutoRegistryFactory:
    """验证 __init_subclass__ 自动注册变体"""

    def test_auto_registry_creates_correct_product(self):
        """
        通过字符串 logistics_type 创建对应的 Logistics 实例。

        __init_subclass__ 在子类定义时自动注册，
        调用 AutoRegistryLogistics.create("road") 返回 RoadLogisticsRegistered。
        """
        logistics = AutoRegistryLogistics.create("road")
        transport = logistics.create_transport()
        assert isinstance(transport, Truck)

    def test_auto_registry_sea(self):
        """通过 "sea" 创建 SeaLogisticsRegistered → Ship"""
        logistics = AutoRegistryLogistics.create("sea")
        transport = logistics.create_transport()
        assert isinstance(transport, Ship)

    def test_auto_registry_invalid_type_raises_error(self):
        """
        使用未注册的 logistics_type 应抛出 ValueError。

        这提供了清晰的错误反馈，符合「快速失败」原则。
        """
        import pytest
        with pytest.raises(ValueError, match="未知的物流类型"):
            AutoRegistryLogistics.create("air")

    def test_auto_registry_plan_delivery(self):
        """
        验证自动注册版本的端到端流程：
        create("road") → plan_delivery() → deliver() 完整链路。
        """
        logistics = AutoRegistryLogistics.create("road")
        result = logistics.plan_delivery()
        assert "卡车通过公路运输货物" in result

        logistics = AutoRegistryLogistics.create("sea")
        result = logistics.plan_delivery()
        assert "轮船通过海路运输货物" in result
