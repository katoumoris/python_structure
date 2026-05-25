"""
享元模式 (Flyweight Pattern) — 森林渲染示例

核心思想：将对象的状态分为「内部状态」和「外部状态」。
  - 内部状态（Intrinsic State）：可共享的、不随上下文变化的属性。由享元对象持有。
  - 外部状态（Extrinsic State）：随上下文变化的、不可共享的属性。由客户端在调用时传入。

本例模拟一个森林渲染系统：
  - 树有成千上万棵，但树种（TreeType）只有有限的几种。
  - TreeType 是享元（Flyweight），包含 name、color、texture 这些内部状态。
  - Tree 是上下文（Context），包含 x、y 坐标这些外部状态。
  - TreeFactory 是享元工厂，负责缓存和复用 TreeType 实例。
  - Forest 管理所有 Tree 实例并执行"渲染"。
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from typing import Dict


# ──────────────────────────────────────────────
# 享元（Flyweight）— 可共享的内部状态
# ──────────────────────────────────────────────
@dataclass(frozen=True)
class TreeType:
    """
    树种类型 —— 享元对象。

    这里使用 @dataclass(frozen=True) 是为了让实例成为不可变对象，
    从而安全地在多处共享而不会互相影响。

    属性说明（均为内部状态 / Intrinsic State）：
      - name:   树种名称，如 "橡树"、"松树"
      - color:  树叶颜色，如 "深绿"、"浅绿"
      - texture: 树皮纹理，如 "粗糙"、"光滑"
    """
    name: str
    color: str
    texture: str

    def render(self, x: int, y: int) -> str:
        """
        渲染一棵树。

        参数 x, y 是外部状态（Extrinsic State），
        每次渲染时由调用方传入，不在 TreeType 内部存储。
        """
        return f"渲染 [{self.name}] 颜色={self.color} 纹理={self.texture} 位于 ({x}, {y})"


# ──────────────────────────────────────────────
# 享元工厂（Flyweight Factory）
# ──────────────────────────────────────────────
class TreeFactory:
    """
    树种工厂 —— 享元工厂。

    职责：
      - 维护一个缓存字典，键为 (name, color, texture) 元组，值为 TreeType 实例。
      - 当客户端请求某个树种时，先检查缓存中是否已存在：
          - 存在 → 直接返回已有实例（复用 / 共享）
          - 不存在 → 创建新实例，放入缓存，再返回

    通过这种方式，无论森林中有多少棵"橡树"，它们都共享同一个 TreeType 实例，
    大幅节省内存。
    """

    def __init__(self) -> None:
        self._tree_types: Dict[tuple, TreeType] = {}
        self._create_count = 0  # 记录实际创建了多少个 TreeType

    def get_tree_type(self, name: str, color: str, texture: str) -> TreeType:
        """
        获取（或创建）一个 TreeType 享元实例。

        如果请求的 (name, color, texture) 组合已存在，直接返回缓存中的实例；
        否则创建新实例并缓存。
        """
        key = (name, color, texture)
        if key not in self._tree_types:
            self._tree_types[key] = TreeType(name, color, texture)
            self._create_count += 1
        return self._tree_types[key]

    @property
    def tree_type_count(self) -> int:
        """返回当前缓存中 TreeType 的数量（即唯一树种的个数）。"""
        return len(self._tree_types)

    @property
    def create_count(self) -> int:
        """返回 TreeType 实际被创建的总次数（与 tree_type_count 对比可看出复用效果）。"""
        return self._create_count


# ──────────────────────────────────────────────
# 上下文（Context）— 不可共享的外部状态
# ──────────────────────────────────────────────
@dataclass
class Tree:
    """
    树 —— 上下文对象。

    持有外部状态（Extrinsic State）：
      - x: 横坐标，表示树在森林中的水平位置
      - y: 纵坐标，表示树在森林中的垂直位置

    同时持有一个到享元 TreeType 的引用，用于渲染。
    注意：Tree 本身很小（仅两个 int + 一个引用），内存开销远低于重复持有完整属性。
    """
    x: int
    y: int
    tree_type: TreeType

    def render(self) -> str:
        """委托给 TreeType 完成渲染，自身仅提供坐标。"""
        return self.tree_type.render(self.x, self.y)


# ──────────────────────────────────────────────
# 客户端（Client）— 管理所有 Tree
# ──────────────────────────────────────────────
class Forest:
    """
    森林 —— 管理所有树的集合。

    提供方法：
      - plant_tree: 在指定坐标种植一棵指定类型的树
      - render: 渲染森林中的所有树
      - statistics: 输出享元复用统计信息
    """

    def __init__(self) -> None:
        self._trees: list[Tree] = []
        self._factory = TreeFactory()

    def plant_tree(self, x: int, y: int, name: str, color: str, texture: str) -> None:
        """
        在坐标 (x, y) 种植一棵树。

        内部通过 TreeFactory 获取共享的 TreeType 实例，
        然后创建轻量级的 Tree 上下文对象。
        """
        tree_type = self._factory.get_tree_type(name, color, texture)
        tree = Tree(x, y, tree_type)
        self._trees.append(tree)

    def render(self) -> list[str]:
        """渲染森林中的所有树，返回每棵树的渲染结果列表。"""
        return [tree.render() for tree in self._trees]

    @property
    def tree_count(self) -> int:
        """森林中树的总数。"""
        return len(self._trees)

    @property
    def factory(self) -> TreeFactory:
        """暴露享元工厂，供外部统计使用。"""
        return self._factory

    def statistics(self) -> str:
        """输出享元复用统计。"""
        total_trees = self.tree_count
        unique_types = self._factory.tree_type_count
        create_count = self._factory.create_count
        memory_saved = total_trees - unique_types
        return (
            f"\n=== 享元复用统计 ===\n"
            f"森林中树的总数:         {total_trees}\n"
            f"唯一 TreeType 数量:      {unique_types}\n"
            f"TreeType 创建次数:       {create_count}\n"
            f"避免了重复创建:          {memory_saved} 次\n"
            f"=====================\n"
        )


# ──────────────────────────────────────────────
# 不使用享元模式的对照实现（用于内存对比）
# ──────────────────────────────────────────────
@dataclass
class HeavyTree:
    """
    不使用享元模式的"重树"。

    每棵 HeavyTree 都独立持有 name、color、texture 三个字符串字段。
    当成千上万棵树被创建时，会重复存储大量相同的字符串数据，
    造成严重的内存浪费。
    """
    x: int
    y: int
    name: str
    color: str
    texture: str


def simulate_without_flyweight(tree_count: int = 1000) -> tuple[int, int]:
    """
    模拟不使用享元的场景。

    返回：(创建的对象数量, 占用的属性字段总数)
    """
    trees = [
        HeavyTree(i % 100, i // 100, f"树种{i % 3}", f"颜色{i % 3}", f"纹理{i % 3}")
        for i in range(tree_count)
    ]
    # 每个 HeavyTree 有 5 个属性字段（x, y, name, color, texture）
    total_fields = len(trees) * 5
    return len(trees), total_fields


def simulate_with_flyweight(tree_count: int = 1000) -> tuple[int, int, int]:
    """
    模拟使用享元的场景。

    返回：(Tree 对象数量, TreeType 对象数量, 总属性字段数)
    """
    forest = Forest()
    for i in range(tree_count):
        forest.plant_tree(
            i % 100,
            i // 100,
            f"树种{i % 3}",
            f"颜色{i % 3}",
            f"纹理{i % 3}",
        )
    # Tree 有 3 个属性字段，TreeType 有 3 个属性字段
    total_fields = forest.tree_count * 3 + forest.factory.tree_type_count * 3
    return forest.tree_count, forest.factory.tree_type_count, total_fields


# ──────────────────────────────────────────────
# 演示入口
# ──────────────────────────────────────────────
def main() -> None:
    """运行演示，对比享元模式与普通模式的内存占用差异。"""
    total_trees = 1000

    print("=" * 50)
    print("享元模式（Flyweight Pattern）演示")
    print("=" * 50)

    # 1. 使用享元模式创建森林
    forest = Forest()
    for i in range(total_trees):
        forest.plant_tree(
            i % 100,
            i // 100,
            f"树种{i % 3}",
            f"颜色{i % 3}",
            f"纹理{i % 3}",
        )

    # 2. 输出前 5 棵树的渲染结果
    print("\n前 5 棵树的渲染结果:")
    for line in forest.render()[:5]:
        print(f"  {line}")

    # 3. 输出复用统计
    print(forest.statistics())

    # 4. 验证 TreeType 复用：同一个 key 返回的是同一个对象
    t1 = forest.factory.get_tree_type("橡树", "深绿", "粗糙")
    t2 = forest.factory.get_tree_type("橡树", "深绿", "粗糙")
    print(f"同一树种复用验证: t1 is t2 = {t1 is t2}")

    # 5. 内存对比
    print("\n=== 内存占用对比 ===")
    without_count, without_fields = simulate_without_flyweight(total_trees)
    with_count, type_count, with_fields = simulate_with_flyweight(total_trees)
    print(f"不使用享元: {without_count} 个对象, {without_fields} 个属性字段")
    print(f"使用享元:   {with_count} 个 Tree + {type_count} 个 TreeType, "
          f"{with_fields} 个属性字段")
    print(f"属性字段减少: {without_fields - with_fields} "
          f"({(1 - with_fields / without_fields) * 100:.1f}%)")


if __name__ == "__main__":
    main()
