"""
原型模式（Prototype Pattern）—— 创建型设计模式

用原型实例指定创建对象的种类，并通过拷贝这些原型来创建新的对象。

核心思想：
  当直接创建对象的代价较大时（如需要复杂的数据库查询、网络请求或大量计算），
  可以先用一个已存在的对象作为"原型"，然后通过复制（克隆）来创建新对象，
  再对新对象进行微调，从而避免重复的初始化开销。

Python 实现要点：
  1. 使用 copy.copy() 实现浅拷贝（shallow copy）
  2. 使用 copy.deepcopy() 实现深拷贝（deep copy）
  3. 原型注册表用于管理和缓存可复用的原型实例
"""

import copy
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Tuple


# ---------------------------------------------------------------------------
# 1. 原型抽象接口
# ---------------------------------------------------------------------------

class Prototype(ABC):
    """
    原型抽象基类 —— 定义 clone() 接口。

    所有需要支持克隆功能的具体原型类都应继承此类，
    并实现 clone() 方法。
    """

    @abstractmethod
    def clone(self) -> "Prototype":
        """
        创建并返回当前对象的一个副本。

        子类应决定使用浅拷贝还是深拷贝策略。
        """
        ...


# ---------------------------------------------------------------------------
# 2. 具体原型类 —— Rectangle（矩形）
# ---------------------------------------------------------------------------

class Rectangle(Prototype):
    """
    矩形原型类。

    属性:
        color:  颜色（不可变类型 str）
        position: 左上角坐标 (x, y)，使用 [list] 以展示浅/深拷贝区别
        width:  宽度（数字）
        height: 高度（数字）
        tags:   标签列表，作为嵌套可变对象用于展示深拷贝的必要性
    """

    def __init__(
        self,
        color: str,
        position: Tuple[float, float],
        width: float,
        height: float,
        tags: Optional[list] = None,
    ) -> None:
        self.color = color
        # position 使用 tuple（不可变），浅拷贝时安全
        self.position = position
        self.width = width
        self.height = height
        # tags 使用 list（可变对象），浅拷贝时两个对象会共享同一个 list
        self.tags = tags if tags is not None else []

    def clone(self) -> "Rectangle":
        """
        浅拷贝克隆 —— 使用 copy.copy()。

        浅拷贝的特点：
          - 不可变属性（color, position, width, height）会被安全复制
          - 可变属性（tags）仍然指向原对象的同一个列表
          - 这意味着修改 clone 的 tags，也会影响原对象的 tags

        Returns:
            Rectangle: 当前对象的浅拷贝副本
        """
        return copy.copy(self)

    def deep_clone(self) -> "Rectangle":
        """
        深拷贝克隆 —— 使用 copy.deepcopy()。

        深拷贝的特点：
          - 所有属性都会被递归复制，完全独立于原对象
          - 修改 clone 的任何属性都不会影响原对象

        Returns:
            Rectangle: 当前对象的深拷贝副本
        """
        return copy.deepcopy(self)

    def __repr__(self) -> str:
        return (
            f"Rectangle(color={self.color!r}, position={self.position!r}, "
            f"width={self.width}, height={self.height}, "
            f"tags={self.tags!r}, id={id(self)})"
        )


# ---------------------------------------------------------------------------
# 3. 具体原型类 —— Circle（圆形）
# ---------------------------------------------------------------------------

class Circle(Prototype):
    """
    圆形原型类。

    属性:
        color:  颜色（不可变类型 str）
        center: 圆心坐标 (x, y)
        radius: 半径
        style:  样式信息（dict），作为嵌套可变对象用于展示深拷贝的必要性
    """

    def __init__(
        self,
        color: str,
        center: Tuple[float, float],
        radius: float,
        style: Optional[dict] = None,
    ) -> None:
        self.color = color
        self.center = center
        self.radius = radius
        # style 使用 dict（可变对象），浅拷贝时两个对象会共享同一个 dict
        self.style = style if style is not None else {}

    def clone(self) -> "Circle":
        """
        浅拷贝克隆 —— 使用 copy.copy()。

        浅拷贝时：
          - style 字典引用会被共享
          - 修改克隆对象的 style 会影响原对象

        Returns:
            Circle: 当前对象的浅拷贝副本
        """
        return copy.copy(self)

    def deep_clone(self) -> "Circle":
        """
        深拷贝克隆 —— 使用 copy.deepcopy()。

        Returns:
            Circle: 当前对象的深拷贝副本
        """
        return copy.deepcopy(self)

    def __repr__(self) -> str:
        return (
            f"Circle(color={self.color!r}, center={self.center!r}, "
            f"radius={self.radius}, style={self.style!r}, id={id(self)})"
        )


# ---------------------------------------------------------------------------
# 4. 原型注册表（Prototype Registry）
# ---------------------------------------------------------------------------

class PrototypeRegistry:
    """
    原型注册表 —— 管理已注册的原型实例。

    提供按 key 存储和检索原型的功能。
    客户端无需维护原型的引用，只需从注册表中按 key 获取并克隆即可。

    使用方式：
        registry = PrototypeRegistry()
        registry.register("red_rect", Rectangle("red", (0, 0), 100, 50))
        cloned_rect = registry.clone("red_rect")
    """

    def __init__(self) -> None:
        # _prototypes: 存储 {key: 原型实例} 的字典
        self._prototypes: Dict[str, Prototype] = {}

    def register(self, key: str, prototype: Prototype) -> None:
        """
        注册一个原型实例。

        Args:
            key: 原型标识符（如 "red_rect", "small_circle"）
            prototype: 原型实例对象

        Raises:
            ValueError: 如果 key 已存在
        """
        if key in self._prototypes:
            raise ValueError(f"原型 key '{key}' 已存在，请使用不同的 key")
        self._prototypes[key] = prototype

    def unregister(self, key: str) -> None:
        """从注册表中移除指定 key 的原型。"""
        if key in self._prototypes:
            del self._prototypes[key]

    def clone(self, key: str) -> Prototype:
        """
        获取指定 key 的原型并返回其克隆副本。

        实际的克隆策略由原型实例的 clone() 方法决定（浅拷贝/深拷贝）。

        Args:
            key: 要克隆的原型的标识符

        Returns:
            Prototype: 克隆后的新对象

        Raises:
            KeyError: 如果 key 不存在
        """
        prototype = self.get(key)
        return prototype.clone()

    def deep_clone(self, key: str) -> Prototype:
        """
        获取指定 key 的原型并返回其深拷贝副本。

        强制使用深拷贝策略（需要原型对象提供 deep_clone() 方法）。

        Args:
            key: 要克隆的原型的标识符

        Returns:
            Prototype: 深拷贝后的新对象

        Raises:
            KeyError: 如果 key 不存在
            AttributeError: 如果原型对象没有 deep_clone() 方法
        """
        prototype = self.get(key)
        if hasattr(prototype, "deep_clone"):
            return prototype.deep_clone()
        return copy.deepcopy(prototype)

    def get(self, key: str) -> Prototype:
        """
        获取指定 key 的原型实例（不克隆）。

        Args:
            key: 原型标识符

        Returns:
            Prototype: 原型实例

        Raises:
            KeyError: 如果 key 不存在
        """
        if key not in self._prototypes:
            raise KeyError(f"原型 '{key}' 未在注册表中找到")
        return self._prototypes[key]

    def list_keys(self) -> list:
        """返回注册表中所有可用的 key。"""
        return list(self._prototypes.keys())

    def __len__(self) -> int:
        return len(self._prototypes)

    def __repr__(self) -> str:
        return f"PrototypeRegistry(keys={self.list_keys()!r})"
