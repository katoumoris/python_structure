"""
装饰器模式 测试文件

测试覆盖：
- 基础组件：Espresso、HouseBlend 的 cost 和 description
- 单层装饰：Espresso + Milk
- 多层装饰：Espresso + Milk + Mocha
- 装饰器复用：HouseBlend + Soy + Whip
- 同类型多层包装：Espresso + Mocha + Mocha（双倍摩卡）
- 嵌套描述字符串验证
"""

import pytest
from structural.decorator.decorator import (
    Beverage, Espresso, HouseBlend,
    CondimentDecorator,
    Milk, Mocha, Soy, Whip,
)


class TestBaseComponents:
    """测试基础饮料组件"""

    def test_espresso_cost(self):
        """浓缩咖啡价格应为 1.99"""
        espresso = Espresso()
        assert espresso.cost() == 1.99

    def test_espresso_description(self):
        """浓缩咖啡描述应为 '浓缩咖啡'"""
        espresso = Espresso()
        assert espresso.description() == "浓缩咖啡"

    def test_house_blend_cost(self):
        """综合咖啡价格应为 0.89"""
        house_blend = HouseBlend()
        assert house_blend.cost() == 0.89

    def test_house_blend_description(self):
        """综合咖啡描述应为 '综合咖啡'"""
        house_blend = HouseBlend()
        assert house_blend.description() == "综合咖啡"


class TestSingleDecorator:
    """测试单层装饰器"""

    def test_espresso_with_milk_cost(self):
        """浓缩咖啡 + 牛奶 = 1.99 + 0.20 = 2.19"""
        beverage = Milk(Espresso())
        assert beverage.cost() == pytest.approx(2.19)

    def test_espresso_with_milk_description(self):
        """描述应包含牛奶前缀"""
        beverage = Milk(Espresso())
        assert beverage.description() == "牛奶, 浓缩咖啡"

    def test_espresso_with_mocha_cost(self):
        """浓缩咖啡 + 摩卡 = 1.99 + 0.20 = 2.19"""
        beverage = Mocha(Espresso())
        assert beverage.cost() == pytest.approx(2.19)

    def test_espresso_with_soy_cost(self):
        """浓缩咖啡 + 豆浆 = 1.99 + 0.15 = 2.14"""
        beverage = Soy(Espresso())
        assert beverage.cost() == pytest.approx(2.14)

    def test_espresso_with_whip_cost(self):
        """浓缩咖啡 + 奶泡 = 1.99 + 0.10 = 2.09"""
        beverage = Whip(Espresso())
        assert beverage.cost() == pytest.approx(2.09)


class TestMultipleDecorators:
    """测试多层装饰器叠加"""

    def test_espresso_milk_mocha_cost(self):
        """浓缩咖啡 + 牛奶 + 摩卡 = 1.99 + 0.20 + 0.20 = 2.39"""
        beverage = Mocha(Milk(Espresso()))
        assert beverage.cost() == pytest.approx(2.39)

    def test_espresso_milk_mocha_description(self):
        """嵌套描述验证：摩卡, 牛奶, 浓缩咖啡"""
        beverage = Mocha(Milk(Espresso()))
        assert beverage.description() == "摩卡, 牛奶, 浓缩咖啡"

    def test_house_blend_soy_whip_cost(self):
        """综合咖啡 + 豆浆 + 奶泡 = 0.89 + 0.15 + 0.10 = 1.14"""
        beverage = Whip(Soy(HouseBlend()))
        assert beverage.cost() == pytest.approx(1.14)

    def test_house_blend_soy_whip_description(self):
        """综合咖啡嵌套描述验证"""
        beverage = Whip(Soy(HouseBlend()))
        assert beverage.description() == "奶泡, 豆浆, 综合咖啡"


class TestDoubleDecorator:
    """测试同类型装饰器叠加（双倍）"""

    def test_double_mocha_cost(self):
        """浓缩咖啡 + 双倍摩卡 = 1.99 + 0.20 + 0.20 = 2.39"""
        beverage = Mocha(Mocha(Espresso()))
        assert beverage.cost() == pytest.approx(2.39)

    def test_double_mocha_description(self):
        """双倍摩卡描述：摩卡, 摩卡, 浓缩咖啡"""
        beverage = Mocha(Mocha(Espresso()))
        assert beverage.description() == "摩卡, 摩卡, 浓缩咖啡"

    def test_triple_milk_cost(self):
        """浓缩咖啡 + 三倍牛奶 = 1.99 + 0.20 * 3 = 2.59"""
        beverage = Milk(Milk(Milk(Espresso())))
        assert beverage.cost() == pytest.approx(2.59)


class TestDecoratorComposition:
    """测试装饰器组合灵活性"""

    def test_different_order_same_cost(self):
        """不同添加顺序价格相同（加法交换律）"""
        order1 = Milk(Mocha(Espresso()))
        order2 = Mocha(Milk(Espresso()))
        assert order1.cost() == order2.cost()

    def test_different_order_different_description(self):
        """不同添加顺序描述不同（顺序反映在字符串中）"""
        order1 = Milk(Mocha(Espresso()))
        order2 = Mocha(Milk(Espresso()))
        assert order1.description() != order2.description()
        assert order1.description() == "牛奶, 摩卡, 浓缩咖啡"
        assert order2.description() == "摩卡, 牛奶, 浓缩咖啡"

    def test_complex_combo_cost(self):
        """浓缩咖啡 + 摩卡 + 豆浆 + 奶泡 + 牛奶 = 1.99 + 0.20 + 0.15 + 0.10 + 0.20 = 2.64"""
        beverage = Milk(Whip(Soy(Mocha(Espresso()))))
        assert beverage.cost() == pytest.approx(2.64)


class TestPrintNestedDescription:
    """验证嵌套包装描述的打印输出"""

    def test_print_description_chain(self, capsys):
        """打印完整的嵌套描述链"""
        beverage = Whip(Mocha(Soy(Milk(Espresso()))))
        print(beverage.description())
        captured = capsys.readouterr()
        assert captured.out.strip() == "奶泡, 摩卡, 豆浆, 牛奶, 浓缩咖啡"

    def test_print_double_same_decorator(self, capsys):
        """打印同类型双层装饰器的描述"""
        beverage = Mocha(Mocha(Espresso()))
        print(beverage.description())
        captured = capsys.readouterr()
        assert captured.out.strip() == "摩卡, 摩卡, 浓缩咖啡"
