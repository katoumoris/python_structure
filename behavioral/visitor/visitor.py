"""
访问者模式 (Visitor Pattern) 实现

对一组稳定的元素结构，在不修改元素类的前提下定义新的操作。
核心机制：双重分派 (Double Dispatch)

方案一：经典面向对象实现（双重分派）
方案二：functools.singledispatch 简化实现
方案三：字典分发（dict dispatch）实现
"""

import math
from abc import ABC, abstractmethod
from functools import singledispatch
from typing import Union


# ═══════════════════════════════════════════════════════════════════════════════
# 方案一：经典面向对象双重分派
# ═══════════════════════════════════════════════════════════════════════════════

class Shape(ABC):
    """元素接口 —— 所有几何图形的抽象基类

    每个具体元素必须实现 accept(visitor) 方法，
    这是双重分派的第一层分发：根据元素的具体类型选择调用哪个 accept。
    """

    @abstractmethod
    def accept(self, visitor: "ShapeVisitor"):
        """接受访问者 —— 双重分派的入口

        调用流程（双重分派）：
        第 1 次分派：Python 根据 self 的实际类型，调用对应的 accept() 实现
        第 2 次分派：在 accept() 内部，根据 visitor 的类型调用对应的 visit_xxx() 方法

        例如：circle.accept(area_calc)
         → Circle.accept(area_calc)          # 第 1 次分派：确定是 Circle
         → area_calc.visit_circle(self)      # 第 2 次分派：确定操作是计算面积
        """
        pass


class Circle(Shape):
    """圆形 —— 具体元素"""

    def __init__(self, radius: float):
        if radius <= 0:
            raise ValueError("圆半径必须大于零")
        self.radius = radius

    def accept(self, visitor: "ShapeVisitor"):
        # 第 1 次分派到此，然后触发第 2 次分派到 visitor 的具体方法
        return visitor.visit_circle(self)


class Rectangle(Shape):
    """矩形 —— 具体元素"""

    def __init__(self, width: float, height: float):
        if width <= 0 or height <= 0:
            raise ValueError("矩形宽高必须大于零")
        self.width = width
        self.height = height

    def accept(self, visitor: "ShapeVisitor"):
        return visitor.visit_rectangle(self)


class Triangle(Shape):
    """三角形 —— 具体元素"""

    def __init__(self, base: float, height: float):
        if base <= 0 or height <= 0:
            raise ValueError("三角形底边和高必须大于零")
        self.base = base
        self.height = height

    def accept(self, visitor: "ShapeVisitor"):
        return visitor.visit_triangle(self)


class ShapeVisitor(ABC):
    """访问者接口 —— 定义对每种元素的访问方法

    对于每种具体元素，声明一个 visit_xxx() 方法。
    新增操作时，只需新增一个 Visitor 子类，无需修改任何元素类。
    这就是访问者模式的核心价值：操作可扩展，元素结构稳定。
    """

    @abstractmethod
    def visit_circle(self, circle: Circle):
        """访问圆形"""
        pass

    @abstractmethod
    def visit_rectangle(self, rectangle: Rectangle):
        """访问矩形"""
        pass

    @abstractmethod
    def visit_triangle(self, triangle: Triangle):
        """访问三角形"""
        pass


# ── 具体访问者：面积计算器 ───────────────────────────────────────────────────

class AreaCalculator(ShapeVisitor):
    """面积计算器 —— 计算各形状的面积

    公式：
    - 圆面积 = π × r²
    - 矩形面积 = 宽 × 高
    - 三角形面积 = 底 × 高 ÷ 2
    """

    def visit_circle(self, circle: Circle):
        area = math.pi * circle.radius ** 2
        print(f"  🔵 圆面积计算: π × {circle.radius}² = {area:.4f}")
        return area

    def visit_rectangle(self, rectangle: Rectangle):
        area = rectangle.width * rectangle.height
        print(f"  🟩 矩形面积计算: {rectangle.width} × {rectangle.height} = {area}")
        return area

    def visit_triangle(self, triangle: Triangle):
        area = 0.5 * triangle.base * triangle.height
        print(f"  🔺 三角形面积计算: ½ × {triangle.base} × {triangle.height} = {area}")
        return area


# ── 具体访问者：周长计算器 ───────────────────────────────────────────────────

class PerimeterCalculator(ShapeVisitor):
    """周长计算器 —— 计算各形状的周长

    公式：
    - 圆周长 = 2 × π × r
    - 矩形周长 = 2 × (宽 + 高)
    - 三角形周长 = 底边 + 两斜边（此简化模型取等腰三角形，斜边 = √(h² + (b/2)²)）
    """

    def visit_circle(self, circle: Circle):
        perimeter = 2 * math.pi * circle.radius
        print(f"  🔵 圆周长计算: 2π × {circle.radius} = {perimeter:.4f}")
        return perimeter

    def visit_rectangle(self, rectangle: Rectangle):
        perimeter = 2 * (rectangle.width + rectangle.height)
        print(f"  🟩 矩形周长计算: 2 × ({rectangle.width} + {rectangle.height}) = {perimeter}")
        return perimeter

    def visit_triangle(self, triangle: Triangle):
        half_base = triangle.base / 2
        side = math.sqrt(triangle.height ** 2 + half_base ** 2)
        perimeter = triangle.base + 2 * side
        print(f"  🔺 三角形周长计算: {triangle.base} + 2 × {side:.4f} = {perimeter:.4f}")
        return perimeter


# ── 具体访问者：XML 导出器 ───────────────────────────────────────────────────

class XMLExportVisitor(ShapeVisitor):
    """XML 导出器 —— 将各形状导出为 XML 格式的字符串

    适用于需要将图形数据导出为标准化格式的场景，
    如文件交换、跨平台数据传递等。
    """

    def visit_circle(self, circle: Circle):
        xml = f'<circle radius="{circle.radius}" area="{math.pi * circle.radius ** 2:.4f}" />'
        print(f"  📄 导出圆形为 XML: {xml}")
        return xml

    def visit_rectangle(self, rectangle: Rectangle):
        xml = f'<rectangle width="{rectangle.width}" height="{rectangle.height}" area="{rectangle.width * rectangle.height}" />'
        print(f"  📄 导出矩形为 XML: {xml}")
        return xml

    def visit_triangle(self, triangle: Triangle):
        xml = f'<triangle base="{triangle.base}" height="{triangle.height}" area="{0.5 * triangle.base * triangle.height}" />'
        print(f"  📄 导出三角形为 XML: {xml}")
        return xml


# ═══════════════════════════════════════════════════════════════════════════════
# 方案二：functools.singledispatch 简化实现
# ═══════════════════════════════════════════════════════════════════════════════
#
# singledispatch 是 Python 标准库提供的一种基于单参数的函数重载机制。
# 它将"选择哪个实现"的逻辑从类层次结构中抽离出来，
# 使得添加新操作无需修改原始类，效果类似于访问者模式但更简洁。
#
# 优点：无需定义 Visitor 基类和双重分派结构，代码量大幅减少。
# 缺点：基于函数而非类，无法携带状态（但可以通过闭包或类包装解决）。


@singledispatch
def compute_area_sd(shape):
    """singledispatch 版本的面积计算 —— 单分派版本

    使用 @singledispatch 装饰的函数作为"默认入口"，
    通过 @compute_area_sd.register(Type) 逐类型注册实现。

    对比经典访问者模式：
    - 经典：元素拥有 accept()，访问者拥有 visit_xxx()
    - singledispatch：一个被装饰的函数 + 多个 register 的实现

    本质：singledispatch 把"类型→操作"的分发从 OOP 多态转移到了函数重载。
    """
    raise NotImplementedError(f"面积计算不支持类型: {type(shape).__name__}")


@compute_area_sd.register(Circle)
def _(shape: Circle):
    """注册 Circle 的面积计算"""
    return math.pi * shape.radius ** 2


@compute_area_sd.register(Rectangle)
def _(shape: Rectangle):
    """注册 Rectangle 的面积计算"""
    return shape.width * shape.height


@compute_area_sd.register(Triangle)
def _(shape: Triangle):
    """注册 Triangle 的面积计算"""
    return 0.5 * shape.base * shape.height


@singledispatch
def compute_perimeter_sd(shape):
    """singledispatch 版本的周长计算"""
    raise NotImplementedError(f"周长计算不支持类型: {type(shape).__name__}")


@compute_perimeter_sd.register(Circle)
def _(shape: Circle):
    return 2 * math.pi * shape.radius


@compute_perimeter_sd.register(Rectangle)
def _(shape: Rectangle):
    return 2 * (shape.width + shape.height)


@compute_perimeter_sd.register(Triangle)
def _(shape: Triangle):
    half_base = shape.base / 2
    side = math.sqrt(shape.height ** 2 + half_base ** 2)
    return shape.base + 2 * side


@singledispatch
def export_xml_sd(shape):
    """singledispatch 版本的 XML 导出"""
    raise NotImplementedError(f"XML 导出不支持类型: {type(shape).__name__}")


@export_xml_sd.register(Circle)
def _(shape: Circle):
    return f'<circle radius="{shape.radius}" area="{math.pi * shape.radius ** 2:.4f}" />'


@export_xml_sd.register(Rectangle)
def _(shape: Rectangle):
    return f'<rectangle width="{shape.width}" height="{shape.height}" area="{shape.width * shape.height}" />'


@export_xml_sd.register(Triangle)
def _(shape: Triangle):
    return f'<triangle base="{shape.base}" height="{shape.height}" area="{0.5 * shape.base * shape.height}" />'


# ═══════════════════════════════════════════════════════════════════════════════
# 方案三：字典分发（dict dispatch）实现
# ═══════════════════════════════════════════════════════════════════════════════
#
# 这是最轻量级的访问者模式替代方案：
# 用一个字典维护"元素类型 → 处理函数"的映射关系。
#
# 优点：
# - 极简代码，无需继承体系
# - 运行时可以动态注册 / 注销处理函数
# - Pythonic：充分利用一等函数（first-class function）特性
#
# 缺点：
# - 类型安全性弱，编译器无法检查是否遗漏类型
# - 缺乏结构化约束，大型项目中维护性不如经典模式


class DictDispatchVisitor:
    """基于字典分发的轻量访问者

    核心思想：用 dict 存储 {类型: 处理函数} 的映射，
    添加新操作时只需更新字典，无需修改元素类。

    适用场景：元素类型少且稳定，操作逻辑简单，追求代码简洁。
    """

    def __init__(self):
        self._handlers: dict[type, callable] = {}

    def register(self, shape_type: type, handler: callable):
        """注册类型对应的处理函数

        可以动态添加新的类型-处理函数对，实现运行时的灵活扩展。
        """
        self._handlers[shape_type] = handler

    def visit(self, shape: Shape):
        """访问元素 —— 根据 shape 的实际类型查找处理函数并调用

        这是一个单分派 + 字典查找的方式，比双重分派更简单直接。
        """
        handler = self._handlers.get(type(shape))
        if handler is None:
            raise NotImplementedError(
                f"未注册 {type(shape).__name__} 的处理函数"
            )
        return handler(shape)


def create_area_dict_visitor() -> DictDispatchVisitor:
    """工厂函数：创建注册了面积计算处理的字典分发访问者"""
    visitor = DictDispatchVisitor()
    visitor.register(Circle, lambda c: math.pi * c.radius ** 2)
    visitor.register(Rectangle, lambda r: r.width * r.height)
    visitor.register(Triangle, lambda t: 0.5 * t.base * t.height)
    return visitor


def create_perimeter_dict_visitor() -> DictDispatchVisitor:
    """工厂函数：创建注册了周长计算处理的字典分发访问者"""
    visitor = DictDispatchVisitor()
    visitor.register(Circle, lambda c: 2 * math.pi * c.radius)
    visitor.register(Rectangle, lambda r: 2 * (r.width + r.height))
    visitor.register(
        Triangle,
        lambda t: t.base + 2 * math.sqrt(t.height ** 2 + (t.base / 2) ** 2),
    )
    return visitor


def create_xml_export_dict_visitor() -> DictDispatchVisitor:
    """工厂函数：创建注册了 XML 导出的字典分发访问者"""
    visitor = DictDispatchVisitor()
    visitor.register(
        Circle,
        lambda c: f'<circle radius="{c.radius}" area="{math.pi * c.radius ** 2:.4f}" />',
    )
    visitor.register(
        Rectangle,
        lambda r: f'<rectangle width="{r.width}" height="{r.height}" area="{r.width * r.height}" />',
    )
    visitor.register(
        Triangle,
        lambda t: f'<triangle base="{t.base}" height="{t.height}" area="{0.5 * t.base * t.height}" />',
    )
    return visitor


# ═══════════════════════════════════════════════════════════════════════════════
# 演示入口
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    circle = Circle(5)
    rectangle = Rectangle(4, 3)
    triangle = Triangle(6, 4)
    shapes = [circle, rectangle, triangle]

    # ── 方案一：经典双重分派 ──
    print("=" * 60)
    print("方案一：经典面向对象双重分派")
    print("=" * 60)

    area_calc = AreaCalculator()
    perimeter_calc = PerimeterCalculator()
    xml_export = XMLExportVisitor()

    print("\n--- 面积计算 ---")
    for shape in shapes:
        shape.accept(area_calc)

    print("\n--- 周长计算 ---")
    for shape in shapes:
        shape.accept(perimeter_calc)

    print("\n--- XML 导出 ---")
    for shape in shapes:
        shape.accept(xml_export)

    # ── 方案二：singledispatch ──
    print("\n" + "=" * 60)
    print("方案二：functools.singledispatch 简化实现")
    print("=" * 60)

    print("\n--- 面积计算 (singledispatch) ---")
    for shape in shapes:
        area = compute_area_sd(shape)
        print(f"  {type(shape).__name__} 面积 = {area:.4f}")

    print("\n--- 周长计算 (singledispatch) ---")
    for shape in shapes:
        perimeter = compute_perimeter_sd(shape)
        print(f"  {type(shape).__name__} 周长 = {perimeter:.4f}")

    print("\n--- XML 导出 (singledispatch) ---")
    for shape in shapes:
        xml = export_xml_sd(shape)
        print(f"  {xml}")

    # ── 方案三：字典分发 ──
    print("\n" + "=" * 60)
    print("方案三：字典分发 (dict dispatch) 实现")
    print("=" * 60)

    dict_area = create_area_dict_visitor()
    dict_perimeter = create_perimeter_dict_visitor()
    dict_xml = create_xml_export_dict_visitor()

    print("\n--- 面积计算 (dict dispatch) ---")
    for shape in shapes:
        area = dict_area.visit(shape)
        print(f"  {type(shape).__name__} 面积 = {area:.4f}")

    print("\n--- 周长计算 (dict dispatch) ---")
    for shape in shapes:
        perimeter = dict_perimeter.visit(shape)
        print(f"  {type(shape).__name__} 周长 = {perimeter:.4f}")

    print("\n--- XML 导出 (dict dispatch) ---")
    for shape in shapes:
        xml = dict_xml.visit(shape)
        print(f"  {xml}")
