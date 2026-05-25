"""
装饰器模式 (Decorator Pattern) 实现

意图：动态地给对象添加额外的职责，同时保持同样的接口。
装饰器提供了一种比继承更灵活的扩展功能的方式。

本文件同时展示：
1. 经典的 GOF 装饰器模式（使用组合/包装）
2. Python 的 @ 语法糖装饰器（函数装饰器）
两者的关键区别在末尾说明。
"""

from abc import ABC, abstractmethod


# ═══════════════════════════════════════════════════
# 组件接口 (Component)
# ═══════════════════════════════════════════════════

class Beverage(ABC):
    """
    饮料抽象基类 —— 组件接口。

    所有具体饮料和装饰器都必须实现此接口。
    """

    @abstractmethod
    def cost(self) -> float:
        """返回饮料的价格"""
        pass

    @abstractmethod
    def description(self) -> str:
        """返回饮料的描述"""
        pass


# ═══════════════════════════════════════════════════
# 具体组件 (Concrete Components)
# ═══════════════════════════════════════════════════

class Espresso(Beverage):
    """浓缩咖啡 —— 具体组件，被装饰的原始对象"""

    def cost(self) -> float:
        return 1.99

    def description(self) -> str:
        return "浓缩咖啡"


class HouseBlend(Beverage):
    """综合咖啡 —— 另一种具体组件，演示装饰器复用"""

    def cost(self) -> float:
        return 0.89

    def description(self) -> str:
        return "综合咖啡"


# ═══════════════════════════════════════════════════
# 装饰器基类 (Decorator Base)
# ═══════════════════════════════════════════════════

class CondimentDecorator(Beverage):
    """
    调料装饰器基类 —— 同时继承 Beverage 并组合 Beverage。

    关键设计：
    1. 继承 Beverage —— 保证装饰器和被装饰对象拥有相同接口
    2. 组合 Beverage（self._beverage）—— 持有被包装对象的引用
    3. 这种「继承+组合」的双重关系是实现装饰器模式的核心

    包装机制：
    - 外层 decorator.cost() 调用 → 内层 beverage.cost() 返回基础值
    - 外层在基础值上加上自己的附加值，实现「层层叠加」
    - 每一层只关心自己的附加逻辑，不感知外层或内层的具体类型
    """

    def __init__(self, beverage: Beverage):
        # 保存被包装的 beverage 引用 —— 这是递归包装的关键
        self._beverage = beverage

    @abstractmethod
    def cost(self) -> float:
        pass

    @abstractmethod
    def description(self) -> str:
        pass


# ═══════════════════════════════════════════════════
# 具体装饰器 (Concrete Decorators)
# ═══════════════════════════════════════════════════

class Milk(CondimentDecorator):
    """牛奶 —— 具体装饰器，添加牛奶风味和价格"""

    def cost(self) -> float:
        # 递归调用：先获取内层 beverage 的价格，再加上牛奶的价格
        return self._beverage.cost() + 0.20

    def description(self) -> str:
        # 在内层描述前追加 "牛奶, "，形成「牛奶, 浓缩咖啡」的效果
        return f"牛奶, {self._beverage.description()}"


class Mocha(CondimentDecorator):
    """摩卡 —— 具体装饰器，添加摩卡风味和价格"""

    def cost(self) -> float:
        return self._beverage.cost() + 0.20

    def description(self) -> str:
        return f"摩卡, {self._beverage.description()}"


class Soy(CondimentDecorator):
    """豆浆 —— 具体装饰器，添加豆浆风味和价格"""

    def cost(self) -> float:
        return self._beverage.cost() + 0.15

    def description(self) -> str:
        return f"豆浆, {self._beverage.description()}"


class Whip(CondimentDecorator):
    """奶泡 —— 具体装饰器，添加奶泡风味和价格"""

    def cost(self) -> float:
        return self._beverage.cost() + 0.10

    def description(self) -> str:
        return f"奶泡, {self._beverage.description()}"


# ═══════════════════════════════════════════════════
# Python @ 装饰器语法 vs 装饰器设计模式
# ═══════════════════════════════════════════════════
#
# ┌─────────────────────────────────────────────────────────────┐
# │  Python @语法（函数装饰器）       │  装饰器设计模式（GOF）     │
# ├─────────────────────────────────────────────────────────────┤
# │  作用于函数/方法/类               │  作用于对象实例            │
# │  在定义时静态修改行为             │  在运行时动态组合行为      │
# │  语法糖，本质是高阶函数           │  使用组合+继承的面向对象结构│
# │  例如: @staticmethod, @property   │  例如: io.BufferedReader   │
# │  不可拆分（定义后即固定）          │  可任意组合、可拆分        │
# └─────────────────────────────────────────────────────────────┘
#
# 下面的 demo 函数展示了 Python @ 装饰器语法（函数装饰器）：

def python_decorator_demo():
    """
    演示 Python 的 @ 语法糖（函数装饰器），与上面的装饰器模式对比。

    Python @ 语法：
    - 本质是一个接受函数、返回新函数的高阶函数
    - 在定义时包裹函数，而不是运行时包裹对象
    - 常见用途：日志、计时、权限检查、缓存等横切关注点
    """

    def milk_decorator(fn):
        """这是一个 Python 函数装饰器，不是 GOF 装饰器模式"""
        def wrapper():
            return fn() + 0.20
        return wrapper

    @milk_decorator  # Python @ 语法糖，等价于: espresso_cost = milk_decorator(espresso_cost)
    def espresso_cost():
        return 1.99

    print(f"Python @装饰器结果: {espresso_cost()}")  # 输出: 2.19

    # 对比 GOF 装饰器模式（运行时组合）：
    espresso = Espresso()
    with_milk = Milk(espresso)  # 运行时动态包装对象
    print(f"GOF装饰器模式结果: {with_milk.cost()}")  # 输出: 2.19

    # 核心区别：
    # - @语法在定义时确定行为，无法在运行时改变
    # - GOF装饰器模式可以在运行时任意增减、重排包装层


if __name__ == "__main__":
    # 运行演示
    python_decorator_demo()

    # 演示多层装饰器包装
    print("\n=== 多层装饰器包装演示 ===")
    beverage = Espresso()
    print(f"基础: {beverage.description()}  ¥{beverage.cost():.2f}")

    beverage = Mocha(beverage)
    print(f"加摩卡: {beverage.description()}  ¥{beverage.cost():.2f}")

    beverage = Milk(beverage)
    print(f"再加牛奶: {beverage.description()}  ¥{beverage.cost():.2f}")

    beverage = Whip(beverage)
    print(f"再加奶泡: {beverage.description()}  ¥{beverage.cost():.2f}")
