"""
原型模式 单元测试

测试覆盖：
  1. 浅拷贝克隆：验证 clone() 创建的是新对象且值相同，
     同时验证浅拷贝下嵌套可变对象是共享的。
  2. 深拷贝克隆：验证 deep_clone() 创建完全独立的副本，
     修改嵌套对象不影响原对象。
  3. 原型注册表：验证注册、检索、克隆、注销等操作。
"""

import sys
import os

# 确保 prototype 模块可被导入
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from creational.prototype.prototype import (
    Circle,
    PrototypeRegistry,
    Rectangle,
)


# ---------------------------------------------------------------------------
# 测试类 1：Rectangle 的克隆
# ---------------------------------------------------------------------------

class TestRectangleClone:
    """测试 Rectangle 对象的浅拷贝与深拷贝。"""

    def test_clone_creates_new_object(self):
        """
        测试 clone() 创建的是新对象，而非返回同一引用。

        验证条件：
          - original is not cloned（对象标识不同）
          - 但两者类型相同、值相同
        """
        # ===== 准备 =====
        original = Rectangle("red", (10, 20), 100, 50, tags=["solid", "bold"])

        # ===== 执行浅拷贝 =====
        cloned = original.clone()

        # ===== 验证：引用不同 =====
        assert original is not cloned, "浅拷贝后应产生新对象，而非同一引用"

        # ===== 验证：值相同 =====
        assert original.color == cloned.color
        assert original.position == cloned.position
        assert original.width == cloned.width
        assert original.height == cloned.height
        assert original.tags == cloned.tags

        # ===== 输出对比 =====
        print("\n[测试] clone() 创建新对象:")
        print(f"  原始: {original}")
        print(f"  克隆: {cloned}")
        print(f"  is same? {original is cloned}")

    def test_clone_same_values(self):
        """
        测试克隆对象的属性值与原始对象完全一致。
        """
        original = Rectangle("blue", (0, 0), 200, 100, tags=["dashed"])
        cloned = original.clone()

        print("\n[测试] clone() 值一致性:")
        print(f"  原始 color={original.color}, width={original.width}")
        print(f"  克隆 color={cloned.color}, width={cloned.width}")

        assert cloned.color == "blue"
        assert cloned.position == (0, 0)
        assert cloned.width == 200
        assert cloned.height == 100
        assert cloned.tags == ["dashed"]

    def test_shallow_clone_shared_mutable(self):
        """
        测试浅拷贝下，嵌套可变对象（tags 列表）是共享的。

        浅拷贝的关键特性：
          - 顶层属性被复制（独立）
          - 嵌套的可变对象只复制引用（共享）
          - 修改克隆的 tags 会影响原始的 tags
        """
        original = Rectangle("green", (5, 5), 50, 50, tags=["tag1"])
        cloned = original.clone()

        # ===== 浅拷贝下 tags 指向同一个列表 =====
        assert original.tags is cloned.tags, (
            "浅拷贝下嵌套可变对象应指向同一引用"
        )

        # ===== 通过克隆修改 tags =====
        cloned.tags.append("tag2")

        # ===== 原始对象也会受影响 =====
        assert "tag2" in original.tags, (
            "浅拷贝下修改克隆的嵌套可变对象，原始对象也会被影响"
        )
        assert original.tags == ["tag1", "tag2"]
        assert cloned.tags == ["tag1", "tag2"]

        print("\n[测试] 浅拷贝下嵌套可变对象共享:")
        print(f"  原始 tags (修改后): {original.tags}")
        print(f"  克隆 tags (修改后): {cloned.tags}")
        print(f"  tags 同一引用? {original.tags is cloned.tags}")

    def test_deep_clone_independent_mutable(self):
        """
        测试深拷贝下，嵌套可变对象完全独立。

        深拷贝的关键特性：
          - 所有层级的属性都被递归复制
          - 修改克隆的任何属性都不影响原始对象
        """
        original = Rectangle("yellow", (0, 0), 30, 40, tags=["original"])
        cloned = original.deep_clone()

        # ===== 深拷贝下 tags 指向不同的列表 =====
        assert original.tags is not cloned.tags, (
            "深拷贝后嵌套可变对象应为独立副本"
        )

        # ===== 各自独立修改 =====
        cloned.tags.append("cloned_tag")
        original.tags.append("original_tag")

        # ===== 互不影响 =====
        assert "cloned_tag" in cloned.tags
        assert "cloned_tag" not in original.tags
        assert "original_tag" in original.tags
        assert "original_tag" not in cloned.tags

        print("\n[测试] 深拷贝下嵌套可变对象独立:")
        print(f"  原始 tags: {original.tags}")
        print(f"  克隆 tags: {cloned.tags}")
        print(f"  tags 同一引用? {original.tags is cloned.tags}")


# ---------------------------------------------------------------------------
# 测试类 2：Circle 的克隆
# ---------------------------------------------------------------------------

class TestCircleClone:
    """测试 Circle 对象的浅拷贝与深拷贝。"""

    def test_clone_creates_new_circle(self):
        """
        测试 Circle.clone() 创建的是新对象。
        """
        original = Circle("red", (100, 200), 50, style={"fill": "solid"})
        cloned = original.clone()

        print("\n[测试] Circle clone() 创建新对象:")
        print(f"  原始: {original}")
        print(f"  克隆: {cloned}")

        assert original is not cloned
        assert original.color == cloned.color
        assert original.center == cloned.center
        assert original.radius == cloned.radius

    def test_shallow_clone_shared_style(self):
        """
        测试 Circle 浅拷贝下 style 字典是共享的。
        """
        original = Circle("blue", (0, 0), 10, style={"opacity": 0.5})
        cloned = original.clone()

        # ===== 修改克隆的 style =====
        cloned.style["opacity"] = 1.0

        # ===== 原始的 style 也变了 =====
        assert original.style["opacity"] == 1.0

        print("\n[测试] Circle 浅拷贝下 style 共享:")
        print(f"  原始 style: {original.style}")
        print(f"  克隆 style: {cloned.style}")
        print(f"  style 同一引用? {original.style is cloned.style}")

    def test_deep_clone_independent_style(self):
        """
        测试 Circle 深拷贝下 style 字典完全独立。
        """
        original = Circle("green", (10, 10), 25, style={"opacity": 0.3})
        cloned = original.deep_clone()

        # ===== 各自修改 =====
        cloned.style["opacity"] = 0.8
        cloned.style["stroke"] = "dashed"

        assert original.style["opacity"] == 0.3
        assert "stroke" not in original.style
        assert cloned.style["opacity"] == 0.8
        assert cloned.style["stroke"] == "dashed"

        print("\n[测试] Circle 深拷贝下 style 独立:")
        print(f"  原始 style: {original.style}")
        print(f"  克隆 style: {cloned.style}")


# ---------------------------------------------------------------------------
# 测试类 3：原型注册表
# ---------------------------------------------------------------------------

class TestPrototypeRegistry:
    """测试 PrototypeRegistry 的注册、检索、克隆和注销功能。"""

    def test_register_and_retrieve(self):
        """
        测试注册原型并按 key 检索。
        """
        registry = PrototypeRegistry()
        rect = Rectangle("red", (0, 0), 100, 50)
        circle = Circle("blue", (50, 50), 30)

        # ===== 注册 =====
        registry.register("red_rect", rect)
        registry.register("blue_circle", circle)

        # ===== 验证注册表中的原型数量 =====
        assert len(registry) == 2
        assert "red_rect" in registry.list_keys()
        assert "blue_circle" in registry.list_keys()

        # ===== 获取原型（不克隆） =====
        assert registry.get("red_rect") is rect
        assert registry.get("blue_circle") is circle

        print("\n[测试] 原型注册表 注册与检索:")
        print(f"  注册表: {registry}")
        print(f"  原型数量: {len(registry)}")

    def test_register_duplicate_raises_error(self):
        """
        测试重复注册同一 key 抛出 ValueError。
        """
        import pytest

        registry = PrototypeRegistry()
        rect = Rectangle("red", (0, 0), 100, 50)
        registry.register("my_rect", rect)

        # ===== 重复注册应抛出 ValueError =====
        with pytest.raises(ValueError, match="已存在"):
            registry.register("my_rect", rect)

        print("\n[测试] 重复注册抛出异常: ✓")

    def test_clone_from_registry(self):
        """
        测试从注册表中按 key 克隆原型。
        """
        registry = PrototypeRegistry()
        rect = Rectangle("green", (10, 10), 200, 100)
        registry.register("green_rect", rect)

        # ===== 从注册表克隆 =====
        cloned = registry.clone("green_rect")

        # ===== 验证：不是同一引用 =====
        assert cloned is not rect

        # ===== 验证：值相同 =====
        assert cloned.color == rect.color == "green"
        assert cloned.width == rect.width == 200

        print("\n[测试] 从注册表克隆原型:")
        print(f"  注册表 key: 'green_rect'")
        print(f"  原始: {rect}")
        print(f"  克隆: {cloned}")

    def test_clone_nonexistent_key_raises_error(self):
        """
        测试克隆不存在的 key 抛出 KeyError。
        """
        import pytest

        registry = PrototypeRegistry()

        with pytest.raises(KeyError):
            registry.clone("nonexistent")

        print("\n[测试] 克隆不存在的 key 抛出异常: ✓")

    def test_unregister(self):
        """
        测试注销原型。
        """
        registry = PrototypeRegistry()
        rect = Rectangle("red", (0, 0), 1, 1)
        registry.register("temp", rect)

        assert len(registry) == 1

        # ===== 注销 =====
        registry.unregister("temp")

        assert len(registry) == 0
        assert "temp" not in registry.list_keys()

        # ===== 注销不存在的 key 也不报错 =====
        registry.unregister("nonexistent")  # 静默忽略

        print("\n[测试] 原型注销:")
        print(f"  注销后注册表: {registry}")

    def test_deep_clone_from_registry(self):
        """
        测试从注册表中进行深拷贝克隆。
        """
        registry = PrototypeRegistry()
        original = Circle("purple", (0, 0), 40, style={"fill": "gradient"})
        registry.register("purple_circle", original)

        # ===== 深拷贝克隆 =====
        cloned = registry.deep_clone("purple_circle")

        # ===== 修改克隆的 style =====
        cloned.style["fill"] = "solid"

        # ===== 原始对象不受影响 =====
        assert original.style["fill"] == "gradient"
        assert cloned.style["fill"] == "solid"

        print("\n[测试] 从注册表深拷贝克隆:")
        print(f"  原始 style: {original.style}")
        print(f"  克隆 style: {cloned.style}")
