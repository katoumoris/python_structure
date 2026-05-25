"""
工厂方法模式 (Factory Method Pattern) 实现

意图：定义一个用于创建对象的接口，让子类决定实例化哪一个类。
工厂方法使一个类的实例化延迟到其子类。

本示例：物流系统 —— 不同运输方式（公路 / 海运）使用不同的交通工具（卡车 / 轮船）。
"""

from abc import ABC, abstractmethod


# =============================================================================
# Product 接口 —— 所有具体产品（交通工具）必须实现的抽象
# =============================================================================

class Transport(ABC):
    """产品接口：定义所有交通工具必须实现的 deliver() 方法"""

    @abstractmethod
    def deliver(self) -> str:
        """执行运输任务，返回运输描述"""
        ...


# =============================================================================
# Concrete Products —— 具体产品
# =============================================================================

class Truck(Transport):
    """具体产品：卡车 —— 公路运输工具"""

    def deliver(self) -> str:
        return "卡车通过公路运输货物"


class Ship(Transport):
    """具体产品：轮船 —— 海运运输工具"""

    def deliver(self) -> str:
        return "轮船通过海路运输货物"


# =============================================================================
# Creator 基类 —— 定义工厂方法和模板方法
# =============================================================================

class Logistics(ABC):
    """
    创建者基类：声明工厂方法（create_transport），并提供模板方法（plan_delivery）。

    关键设计：
    - create_transport() 是「工厂方法」—— 返回一个 Transport 产品，由子类实现
    - plan_delivery() 是「模板方法」—— 调用工厂方法获取产品，然后执行业务逻辑
    - 基类不关心具体返回哪种 Transport，它只依赖 Transport 接口
    """

    @abstractmethod
    def create_transport(self) -> Transport:
        """
        工厂方法：创建并返回一个 Transport 实例。

        子类必须重写此方法，返回具体的交通工具类型。
        基类通过此方法将「创建哪种对象」的决策下放给子类。
        """
        ...

    def plan_delivery(self) -> str:
        """
        模板方法：规划并执行一次运输。

        工作流程：
        1. 调用工厂方法 create_transport() 创建交通工具
        2. 调用交通工具的 deliver() 执行运输
        3. 返回完整的运输描述

        此方法展示了工厂方法模式的核心优势：
        基类定义了业务骨架，但「创建什么对象」由子类决定。
        """
        transport = self.create_transport()  # <-- 工厂方法调用点
        result = transport.deliver()
        return f"[{self.__class__.__name__}] 规划运输: {result}"


# =============================================================================
# Concrete Creators —— 具体创建者
# =============================================================================

class RoadLogistics(Logistics):
    """具体创建者：公路物流 —— 工厂方法返回 Truck"""

    def create_transport(self) -> Transport:
        return Truck()


class SeaLogistics(Logistics):
    """具体创建者：海运物流 —— 工厂方法返回 Ship"""

    def create_transport(self) -> Transport:
        return Ship()


# =============================================================================
# Python 特有变体 1: 使用 @classmethod 作为工厂方法
# =============================================================================

class LogisticsClassMethod(ABC):
    """
    Python 工厂方法变体：使用类方法作为工厂。

    与经典模式的区别：
    - 无需实例化 Creator 即可创建 Product
    - 工厂方法与具体类型绑定在类上而非实例上
    - 适合创建逻辑不依赖实例状态的场景
    """

    @classmethod
    @abstractmethod
    def create_transport(cls) -> Transport:
        """类级别的工厂方法 —— 子类必须提供具体实现"""
        ...

    @classmethod
    def plan_delivery(cls) -> str:
        """模板方法同样绑定为类方法"""
        transport = cls.create_transport()
        result = transport.deliver()
        return f"[{cls.__name__}] 规划运输: {result}"


class RoadLogisticsClassMethod(LogisticsClassMethod):
    """公路物流 —— classmethod 版本"""

    @classmethod
    def create_transport(cls) -> Transport:
        return Truck()


class SeaLogisticsClassMethod(LogisticsClassMethod):
    """海运物流 —— classmethod 版本"""

    @classmethod
    def create_transport(cls) -> Transport:
        return Ship()


# =============================================================================
# Python 特有变体 2: __init_subclass__ 自动注册
# =============================================================================

class AutoRegistryLogistics(ABC):
    """
    Python 工厂方法变体：利用 __init_subclass__ 实现子类自动注册。

    当任何类继承 AutoRegistryLogistics 时，会自动注册到工厂注册表中。
    通过 logistics_type 字符串即可创建对应的 Logistics 实例，无需修改工厂代码。

    这体现了「开闭原则」—— 对扩展开放、对修改关闭。
    """

    _registry: dict[str, type["AutoRegistryLogistics"]] = {}

    def __init_subclass__(cls, logistics_type: str | None = None, **kwargs):
        """
        当子类被定义时自动调用，将子类注册到 _registry 中。

        Python 在类定义完成时自动调用 __init_subclass__，
        这使得子类「声明即注册」，无需手动维护映射表。
        """
        super().__init_subclass__(**kwargs)
        if logistics_type is not None:
            cls._registry[logistics_type] = cls

    @abstractmethod
    def create_transport(self) -> Transport:
        ...

    def plan_delivery(self) -> str:
        transport = self.create_transport()
        result = transport.deliver()
        return f"[{self.__class__.__name__}] 规划运输: {result}"

    @classmethod
    def create(cls, logistics_type: str) -> "AutoRegistryLogistics":
        """
        工厂方法：根据 logistics_type 字符串从注册表中查找并实例化对应的子类。

        这是工厂方法模式的另一种 Python 化实现：
        不是通过继承链的多态，而是通过注册表查找。
        """
        subclass = cls._registry.get(logistics_type)
        if subclass is None:
            raise ValueError(
                f"未知的物流类型: {logistics_type}，"
                f"已注册: {list(cls._registry.keys())}"
            )
        return subclass()


class RoadLogisticsRegistered(
    AutoRegistryLogistics, logistics_type="road"
):
    """公路物流 —— 自动注册版本，通过 logistics_type="road" 自动注册"""

    def create_transport(self) -> Transport:
        return Truck()


class SeaLogisticsRegistered(
    AutoRegistryLogistics, logistics_type="sea"
):
    """海运物流 —— 自动注册版本，通过 logistics_type="sea" 自动注册"""

    def create_transport(self) -> Transport:
        return Ship()
