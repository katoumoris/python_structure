"""
访问者模式 (Visitor Pattern) 测试文件

测试覆盖：
1. AreaCalculator 面积计算正确性（圆、矩形、三角形）
2. PerimeterCalculator 周长计算正确性
3. XMLExportVisitor XML 导出正确性
4. 新增访问者无需修改 Shape 类（开闭原则验证）
5. 双重分派机制验证
6. singledispatch 替代方案
7. dict dispatch 替代方案
"""

import math
import re

import pytest
from behavioral.visitor.visitor import (
    Circle,
    Rectangle,
    Triangle,
    Shape,
    ShapeVisitor,
    AreaCalculator,
    PerimeterCalculator,
    XMLExportVisitor,
    compute_area_sd,
    compute_perimeter_sd,
    export_xml_sd,
    DictDispatchVisitor,
    create_area_dict_visitor,
    create_perimeter_dict_visitor,
    create_xml_export_dict_visitor,
)


# ═══════════════════════════════════════════════════════════════════════════════
# 辅助工具：自定义访问者（用于测试可扩展性）
# ═══════════════════════════════════════════════════════════════════════════════

class ShapeCounter(ShapeVisitor):
    """计数访问者 —— 统计各形状的数量

    这是一个"新增操作"的演示：
    在不修改 Circle/Rectangle/Triangle 任何一行代码的前提下，
    添加了全新的形状计数功能。
    完美体现了访问者模式的开闭原则（对扩展开放，对修改关闭）。
    """

    def __init__(self):
        self.circle_count = 0
        self.rectangle_count = 0
        self.triangle_count = 0

    def visit_circle(self, circle: Circle):
        self.circle_count += 1
        print(f"  📊 计数: 圆形 #{self.circle_count}")
        return self.circle_count

    def visit_rectangle(self, rectangle: Rectangle):
        self.rectangle_count += 1
        print(f"  📊 计数: 矩形 #{self.rectangle_count}")
        return self.rectangle_count

    def visit_triangle(self, triangle: Triangle):
        self.triangle_count += 1
        print(f"  📊 计数: 三角形 #{self.triangle_count}")
        return self.triangle_count

    @property
    def total(self) -> int:
        """返回统计到的形状总数"""
        return self.circle_count + self.rectangle_count + self.triangle_count


class ShapeDescription(ShapeVisitor):
    """描述访问者 —— 生成形状的文本描述

    演示访问者可以返回非数值类型（字符串）的结果。
    """

    def visit_circle(self, circle: Circle):
        return f"圆形（半径: {circle.radius}）"

    def visit_rectangle(self, rectangle: Rectangle):
        return f"矩形（宽: {rectangle.width}, 高: {rectangle.height}）"

    def visit_triangle(self, triangle: Triangle):
        return f"三角形（底边: {triangle.base}, 高: {triangle.height}）"


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 Shape 元素类
# ═══════════════════════════════════════════════════════════════════════════════

class TestCircle:
    """测试 Circle 元素的创建与属性"""

    def test_create_circle(self):
        """正常创建圆形"""
        c = Circle(5)
        assert c.radius == 5

    def test_circle_invalid_radius_raises_error(self):
        """半径为 0 或负数时应抛出 ValueError"""
        with pytest.raises(ValueError, match="半径必须大于零"):
            Circle(0)
        with pytest.raises(ValueError, match="半径必须大于零"):
            Circle(-3)

    def test_circle_is_shape(self):
        """Circle 是 Shape 的子类"""
        c = Circle(1)
        assert isinstance(c, Shape)


class TestRectangle:
    """测试 Rectangle 元素的创建与属性"""

    def test_create_rectangle(self):
        r = Rectangle(4, 3)
        assert r.width == 4
        assert r.height == 3

    def test_rectangle_invalid_dimensions_raises_error(self):
        with pytest.raises(ValueError, match="宽高必须大于零"):
            Rectangle(0, 5)
        with pytest.raises(ValueError, match="宽高必须大于零"):
            Rectangle(4, -1)

    def test_rectangle_is_shape(self):
        r = Rectangle(1, 1)
        assert isinstance(r, Shape)


class TestTriangle:
    """测试 Triangle 元素的创建与属性"""

    def test_create_triangle(self):
        t = Triangle(6, 4)
        assert t.base == 6
        assert t.height == 4

    def test_triangle_invalid_dimensions_raises_error(self):
        with pytest.raises(ValueError, match="底边和高必须大于零"):
            Triangle(-1, 4)
        with pytest.raises(ValueError, match="底边和高必须大于零"):
            Triangle(6, 0)

    def test_triangle_is_shape(self):
        t = Triangle(1, 1)
        assert isinstance(t, Shape)


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 AreaCalculator（面积计算器）
# ═══════════════════════════════════════════════════════════════════════════════

class TestAreaCalculator:
    """测试面积计算器对所有形状的面积计算"""

    def test_circle_area(self):
        """圆面积 = π × r²"""
        calc = AreaCalculator()
        circle = Circle(5)
        result = circle.accept(calc)
        expected = math.pi * 25
        assert result == pytest.approx(expected)

    def test_circle_area_unit(self):
        """单位圆面积 = π"""
        calc = AreaCalculator()
        circle = Circle(1)
        result = circle.accept(calc)
        assert result == pytest.approx(math.pi)

    def test_rectangle_area(self):
        """矩形面积 = 宽 × 高"""
        calc = AreaCalculator()
        rect = Rectangle(4, 3)
        result = rect.accept(calc)
        assert result == 12

    def test_rectangle_square(self):
        """正方形面积 = 边长²"""
        calc = AreaCalculator()
        rect = Rectangle(5, 5)
        result = rect.accept(calc)
        assert result == 25

    def test_triangle_area(self):
        """三角形面积 = ½ × 底 × 高"""
        calc = AreaCalculator()
        tri = Triangle(6, 4)
        result = tri.accept(calc)
        assert result == 12

    def test_triangle_area_decimal(self):
        """三角形面积为小数值时的精度"""
        calc = AreaCalculator()
        tri = Triangle(3, 0.5)
        result = tri.accept(calc)
        assert result == pytest.approx(0.75)

    def test_all_shapes_have_positive_area(self):
        """所有有效形状的面积应大于零"""
        calc = AreaCalculator()
        shapes = [Circle(2.5), Rectangle(3, 4), Triangle(5, 3)]
        for shape in shapes:
            area = shape.accept(calc)
            assert area > 0, f"{type(shape).__name__} 面积应为正数，实际: {area}"


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 PerimeterCalculator（周长计算器）
# ═══════════════════════════════════════════════════════════════════════════════

class TestPerimeterCalculator:
    """测试周长计算器对所有形状的周长计算"""

    def test_circle_perimeter(self):
        """圆周长 = 2 × π × r"""
        calc = PerimeterCalculator()
        circle = Circle(5)
        result = circle.accept(calc)
        expected = 2 * math.pi * 5
        assert result == pytest.approx(expected)

    def test_circle_perimeter_unit(self):
        """单位圆周长 = 2π"""
        calc = PerimeterCalculator()
        result = Circle(1).accept(calc)
        assert result == pytest.approx(2 * math.pi)

    def test_rectangle_perimeter(self):
        """矩形周长 = 2 × (宽 + 高)"""
        calc = PerimeterCalculator()
        rect = Rectangle(4, 3)
        result = rect.accept(calc)
        assert result == 14

    def test_rectangle_perimeter_square(self):
        """正方形周长 = 4 × 边长"""
        calc = PerimeterCalculator()
        rect = Rectangle(5, 5)
        result = rect.accept(calc)
        assert result == 20

    def test_triangle_perimeter(self):
        """等腰三角形周长 = 底边 + 2 × √(h² + (b/2)²)"""
        calc = PerimeterCalculator()
        tri = Triangle(6, 4)
        result = tri.accept(calc)
        # 斜边 = √(4² + 3²) = √25 = 5，周长 = 6 + 2×5 = 16
        assert result == pytest.approx(16)

    def test_triangle_perimeter_right_angled(self):
        """底边=3, 高=4 的等腰三角形，半底=1.5，斜边 = √(4²+1.5²) = √18.25 ≈ 4.272"""
        calc = PerimeterCalculator()
        tri = Triangle(3, 4)
        result = tri.accept(calc)
        expected_side = math.sqrt(16 + 2.25)
        expected = 3 + 2 * expected_side
        assert result == pytest.approx(expected)

    def test_all_perimeters_positive(self):
        """所有有效形状的周长应大于零"""
        calc = PerimeterCalculator()
        shapes = [Circle(0.5), Rectangle(2, 1), Triangle(1, 1)]
        for shape in shapes:
            p = shape.accept(calc)
            assert p > 0, f"{type(shape).__name__} 周长应为正数，实际: {p}"


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 XMLExportVisitor（XML 导出器）
# ═══════════════════════════════════════════════════════════════════════════════

class TestXMLExportVisitor:
    """测试 XML 导出器生成的 XML 字符串"""

    def test_circle_xml_export(self):
        """圆形导出为 <circle> 元素"""
        exporter = XMLExportVisitor()
        circle = Circle(5)
        xml = circle.accept(exporter)
        assert "<circle" in xml
        assert 'radius="5"' in xml
        assert "area=" in xml
        assert "/>" in xml

    def test_rectangle_xml_export(self):
        """矩形导出为 <rectangle> 元素"""
        exporter = XMLExportVisitor()
        rect = Rectangle(4, 3)
        xml = rect.accept(exporter)
        assert "<rectangle" in xml
        assert 'width="4"' in xml
        assert 'height="3"' in xml
        assert 'area="12"' in xml

    def test_triangle_xml_export(self):
        """三角形导出为 <triangle> 元素"""
        exporter = XMLExportVisitor()
        tri = Triangle(6, 4)
        xml = tri.accept(exporter)
        assert "<triangle" in xml
        assert 'base="6"' in xml
        assert 'height="4"' in xml
        assert 'area="12.0"' in xml

    def test_xml_export_returns_string(self):
        """XML 导出应返回字符串类型"""
        exporter = XMLExportVisitor()
        for shape in [Circle(1), Rectangle(1, 1), Triangle(1, 1)]:
            xml = shape.accept(exporter)
            assert isinstance(xml, str)

    def test_xml_format_is_well_formed(self):
        """XML 格式检查：以 <tag 开头、以 /> 结尾"""
        exporter = XMLExportVisitor()
        shapes = [Circle(3), Rectangle(5, 2), Triangle(4, 3)]
        for shape in shapes:
            xml = shape.accept(exporter)
            assert xml.startswith("<")
            assert xml.endswith("/>")


# ═══════════════════════════════════════════════════════════════════════════════
# 测试新增访问者无需修改 Shape 类（开闭原则）
# ═══════════════════════════════════════════════════════════════════════════════

class TestOpenClosedPrinciple:
    """验证访问者模式的开闭原则：对扩展开放，对修改关闭"""

    def test_add_new_visitor_without_modifying_shapes(self):
        """新增 ShapeCounter 访问者，完全不需要修改 Circle/Rectangle/Triangle"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】新增 ShapeCounter 访问者（不修改任何 Shape 类）")
        print("═══════════════════════════════════════════════════════════")

        shapes = [
            Circle(3),
            Rectangle(2, 4),
            Circle(1),
            Triangle(5, 3),
            Rectangle(6, 7),
            Circle(2),
            Triangle(4, 5),
        ]
        counter = ShapeCounter()
        for shape in shapes:
            shape.accept(counter)

        print(f"统计结果: 圆形 {counter.circle_count}, "
              f"矩形 {counter.rectangle_count}, "
              f"三角形 {counter.triangle_count}")
        print(f"总计: {counter.total} 个形状")

        assert counter.circle_count == 3
        assert counter.rectangle_count == 2
        assert counter.triangle_count == 2
        assert counter.total == 7
        print("✅ ShapeCounter 正常运行，未修改任何 Shape 类")

    def test_multiple_new_visitors_coexist(self):
        """多个新增访问者可以同时存在，互不干扰"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】多个访问者同时工作")
        print("═══════════════════════════════════════════════════════════")

        shapes = [Circle(3), Rectangle(4, 5), Triangle(6, 8)]

        area_calc = AreaCalculator()
        perim_calc = PerimeterCalculator()
        desc = ShapeDescription()
        xml_exp = XMLExportVisitor()

        area_results = [s.accept(area_calc) for s in shapes]
        perim_results = [s.accept(perim_calc) for s in shapes]
        desc_results = [s.accept(desc) for s in shapes]
        xml_results = [s.accept(xml_exp) for s in shapes]

        assert all(isinstance(a, (int, float)) for a in area_results)
        assert all(isinstance(p, (int, float)) for p in perim_results)
        assert all(isinstance(d, str) for d in desc_results)
        assert all(isinstance(x, str) for x in xml_results)
        print("✅ 所有访问者独立运行正常")

    def test_new_visitor_can_return_any_type(self):
        """访问者的 visit 方法可以返回任意类型"""
        desc = ShapeDescription()
        assert isinstance(Circle(5).accept(desc), str)
        assert "半径" in Circle(5).accept(desc)
        assert "宽" in Rectangle(3, 2).accept(desc)
        assert "高" in Rectangle(3, 2).accept(desc)


# ═══════════════════════════════════════════════════════════════════════════════
# 测试双重分派机制
# ═══════════════════════════════════════════════════════════════════════════════

class TestDoubleDispatch:
    """测试双重分派的正确性：element.accept(visitor) → visitor.visit_xxx(self)"""

    def test_dispatch_calls_correct_method(self):
        """双重分派应确保每个具体元素调用访问者中对应的方法"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】双重分派机制验证")
        print("═══════════════════════════════════════════════════════════")

        calc = AreaCalculator()
        circle = Circle(5)
        rect = Rectangle(4, 3)
        tri = Triangle(6, 4)

        print(f"\n第 1 次分派 → Circle.accept(calc)")
        print(f"第 2 次分派 → calc.visit_circle(circle)")
        area_c = circle.accept(calc)
        assert area_c == pytest.approx(math.pi * 25)

        print(f"\n第 1 次分派 → Rectangle.accept(calc)")
        print(f"第 2 次分派 → calc.visit_rectangle(rect)")
        area_r = rect.accept(calc)
        assert area_r == 12

        print(f"\n第 1 次分派 → Triangle.accept(calc)")
        print(f"第 2 次分派 → calc.visit_triangle(tri)")
        area_t = tri.accept(calc)
        assert area_t == 12
        print("✅ 双重分派链路验证通过")

    def test_same_visitor_different_elements(self):
        """同一个访问者，对不同元素产生不同结果"""
        calc = AreaCalculator()
        # 圆面积 (r=3): π×9 ≈ 28.274
        # 矩形面积 (3×3): 9
        # 三角形面积: ½×3×3 = 4.5
        results = {
            Circle(3).accept(calc): "circle",
            Rectangle(3, 3).accept(calc): "square",
            Triangle(3, 3).accept(calc): "triangle",
        }
        assert len(results) == 3  # 三个不同的值，说明分派到了不同的方法
        print("✅ 同一访问者正确分派到不同元素的方法")

    def test_same_element_different_visitors(self):
        """同一个元素，接受不同访问者产生不同结果"""
        circle = Circle(3)
        area = circle.accept(AreaCalculator())
        perimeter = circle.accept(PerimeterCalculator())
        xml = circle.accept(XMLExportVisitor())

        assert area != perimeter
        assert isinstance(xml, str)
        print(f"同个圆 (r=3): 面积={area:.4f}, 周长={perimeter:.4f}, XML={xml}")
        print("✅ 同一元素正确分派到不同访问者")


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 singledispatch 替代方案
# ═══════════════════════════════════════════════════════════════════════════════

class TestSingledispatchAlternative:
    """测试 functools.singledispatch 作为访问者模式的轻量替代"""

    def test_compute_area_sd_circle(self):
        assert compute_area_sd(Circle(5)) == pytest.approx(math.pi * 25)

    def test_compute_area_sd_rectangle(self):
        assert compute_area_sd(Rectangle(4, 3)) == 12

    def test_compute_area_sd_triangle(self):
        assert compute_area_sd(Triangle(6, 4)) == 12

    def test_compute_perimeter_sd_circle(self):
        assert compute_perimeter_sd(Circle(5)) == pytest.approx(2 * math.pi * 5)

    def test_compute_perimeter_sd_rectangle(self):
        assert compute_perimeter_sd(Rectangle(4, 3)) == 14

    def test_compute_perimeter_sd_triangle(self):
        assert compute_perimeter_sd(Triangle(6, 4)) == pytest.approx(16)

    def test_export_xml_sd_circle(self):
        xml = export_xml_sd(Circle(3))
        assert "<circle" in xml

    def test_export_xml_sd_rectangle(self):
        xml = export_xml_sd(Rectangle(5, 2))
        assert "<rectangle" in xml

    def test_export_xml_sd_triangle(self):
        xml = export_xml_sd(Triangle(4, 3))
        assert "<triangle" in xml

    def test_singledispatch_unknown_type_raises(self):
        """singledispatch 对未注册的类型应抛出 NotImplementedError"""
        class Pentagon:
            pass

        with pytest.raises(NotImplementedError, match="Pentagon"):
            compute_area_sd(Pentagon())

    def test_singledispatch_results_match_classic_visitor(self):
        """singledispatch 的结果应与经典 OOP 访问者一致"""
        shapes = [Circle(5), Rectangle(4, 3), Triangle(6, 4)]

        classic_calc = AreaCalculator()
        classic_perim = PerimeterCalculator()
        classic_xml = XMLExportVisitor()

        for shape in shapes:
            assert shape.accept(classic_calc) == pytest.approx(compute_area_sd(shape))
            assert shape.accept(classic_perim) == pytest.approx(compute_perimeter_sd(shape))
            assert shape.accept(classic_xml) == export_xml_sd(shape)


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 dict dispatch 替代方案
# ═══════════════════════════════════════════════════════════════════════════════

class TestDictDispatchAlternative:
    """测试字典分发作为访问者模式的最轻量替代方案"""

    def test_area_calculation(self):
        visitor = create_area_dict_visitor()
        assert visitor.visit(Circle(5)) == pytest.approx(math.pi * 25)
        assert visitor.visit(Rectangle(4, 3)) == 12
        assert visitor.visit(Triangle(6, 4)) == 12

    def test_perimeter_calculation(self):
        visitor = create_perimeter_dict_visitor()
        assert visitor.visit(Circle(5)) == pytest.approx(2 * math.pi * 5)
        assert visitor.visit(Rectangle(4, 3)) == 14
        assert visitor.visit(Triangle(6, 4)) == pytest.approx(16)

    def test_xml_export(self):
        visitor = create_xml_export_dict_visitor()
        xml = visitor.visit(Circle(3))
        assert "<circle" in xml
        xml = visitor.visit(Rectangle(5, 2))
        assert "<rectangle" in xml
        xml = visitor.visit(Triangle(4, 3))
        assert "<triangle" in xml

    def test_dynamic_registration(self):
        """测试运行时动态注册新类型"""
        visitor = DictDispatchVisitor()
        visitor.register(Circle, lambda c: f"Circle r={c.radius}")
        visitor.register(Rectangle, lambda r: f"Rect {r.width}x{r.height}")

        assert visitor.visit(Circle(5)) == "Circle r=5"
        assert visitor.visit(Rectangle(4, 3)) == "Rect 4x3"

    def test_unregistered_type_raises_error(self):
        """未注册的类型应抛出 NotImplementedError"""
        visitor = DictDispatchVisitor()
        with pytest.raises(NotImplementedError, match="Circle"):
            visitor.visit(Circle(1))

    def test_results_match_classic_visitor(self):
        """字典分发的结果应与经典 OOP 访问者一致"""
        shapes = [Circle(5), Rectangle(4, 3), Triangle(6, 4)]

        classic_calc = AreaCalculator()
        classic_perim = PerimeterCalculator()
        classic_xml = XMLExportVisitor()

        dict_area = create_area_dict_visitor()
        dict_perim = create_perimeter_dict_visitor()
        dict_xml = create_xml_export_dict_visitor()

        for shape in shapes:
            assert shape.accept(classic_calc) == pytest.approx(dict_area.visit(shape))
            assert shape.accept(classic_perim) == pytest.approx(dict_perim.visit(shape))
            assert shape.accept(classic_xml) == dict_xml.visit(shape)


# ═══════════════════════════════════════════════════════════════════════════════
# 综合集成测试
# ═══════════════════════════════════════════════════════════════════════════════

class TestIntegration:
    """综合集成测试 —— 模拟完整使用场景"""

    def test_complete_workflow(self):
        """完整的工作流：创建形状 → 多种访问者处理 → 验证结果"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【集成测试】访问者模式完整工作流")
        print("═══════════════════════════════════════════════════════════")

        shapes = [
            Circle(3),
            Rectangle(4, 5),
            Triangle(6, 8),
            Circle(1.5),
            Rectangle(2, 2),
        ]

        print("\n--- 面积计算 ---")
        area_calc = AreaCalculator()
        total_area = 0
        for shape in shapes:
            area = shape.accept(area_calc)
            total_area += area
        print(f"  总面积: {total_area:.4f}")
        assert total_area > 0

        print("\n--- 周长计算 ---")
        perim_calc = PerimeterCalculator()
        for shape in shapes:
            shape.accept(perim_calc)

        print("\n--- XML 导出 ---")
        xml_exp = XMLExportVisitor()
        xml_docs = [shape.accept(xml_exp) for shape in shapes]
        assert len(xml_docs) == 5
        for xml in xml_docs:
            assert xml.endswith("/>")
        print(f"  共导出 {len(xml_docs)} 个 XML 文档")

        print("\n--- 形状统计 ---")
        counter = ShapeCounter()
        for shape in shapes:
            shape.accept(counter)
        assert counter.circle_count == 2
        assert counter.rectangle_count == 2
        assert counter.triangle_count == 1
        assert counter.total == 5

        print("✅ 集成测试通过")

    def test_three_implementations_equivalence(self):
        """验证三种实现（经典OOP、singledispatch、dict dispatch）结果一致"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【集成测试】三种实现方案结果一致性验证")
        print("═══════════════════════════════════════════════════════════")

        shapes = [Circle(5), Rectangle(4, 3), Triangle(6, 4)]

        # 方案一：经典 OOP
        classic_area = AreaCalculator()
        classic_perim = PerimeterCalculator()
        classic_xml = XMLExportVisitor()

        # 方案三：dict dispatch
        dict_area = create_area_dict_visitor()
        dict_perim = create_perimeter_dict_visitor()
        dict_xml = create_xml_export_dict_visitor()

        all_match = True
        for shape in shapes:
            name = type(shape).__name__
            a1 = shape.accept(classic_area)
            a2 = compute_area_sd(shape)
            a3 = dict_area.visit(shape)
            assert a1 == pytest.approx(a2) == pytest.approx(a3), f"{name} 面积不一致"

            p1 = shape.accept(classic_perim)
            p2 = compute_perimeter_sd(shape)
            p3 = dict_perim.visit(shape)
            assert p1 == pytest.approx(p2) == pytest.approx(p3), f"{name} 周长不一致"

            x1 = shape.accept(classic_xml)
            x2 = export_xml_sd(shape)
            x3 = dict_xml.visit(shape)
            assert x1 == x2 == x3, f"{name} XML 不一致"

            print(f"  {name}: 面积={a1:.4f}, 周长={p1:.4f}, XML一致 ✅")

        print("✅ 三种实现方案结果完全一致")
