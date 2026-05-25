"""
享元模式（Flyweight Pattern）测试文件。

测试覆盖：
  1. TreeFactory 对相同参数的请求复用同一个 TreeType 实例
  2. TreeFactory 对不同参数的请求返回不同的 TreeType 实例
  3. Forest 正确渲染所有树的坐标，且同种类型共享 TreeType
  4. 内存节省：对比使用享元和不使用享元的对象创建数量
  5. 打印树种复用统计
"""

from structural.flyweight.flyweight import (
    Forest,
    Tree,
    TreeFactory,
    TreeType,
    simulate_with_flyweight,
    simulate_without_flyweight,
)


class TestTreeType:
    """测试享元对象 TreeType 的基本行为。"""

    def test_tree_type_creation(self) -> None:
        """测试 TreeType 的基本创建和属性访问。"""
        tt = TreeType("橡树", "深绿", "粗糙")
        assert tt.name == "橡树"
        assert tt.color == "深绿"
        assert tt.texture == "粗糙"

    def test_tree_type_is_frozen(self) -> None:
        """测试 TreeType 是不可变的（frozen dataclass）。"""
        tt = TreeType("橡树", "深绿", "粗糙")
        try:
            tt.name = "松树"  # type: ignore[misc]
            assert False, "应该抛出 FrozenInstanceError"
        except Exception:
            pass

    def test_tree_type_render(self) -> None:
        """测试 TreeType 的渲染输出包含内部状态和外部坐标。"""
        tt = TreeType("松树", "浅绿", "光滑")
        result = tt.render(10, 20)
        assert "松树" in result
        assert "浅绿" in result
        assert "光滑" in result
        assert "(10, 20)" in result


class TestTreeFactory:
    """测试享元工厂 TreeFactory 的缓存与复用逻辑。"""

    def test_reuses_same_tree_type(self) -> None:
        """测试：相同参数多次请求时，返回同一个 TreeType 实例。"""
        factory = TreeFactory()
        t1 = factory.get_tree_type("橡树", "深绿", "粗糙")
        t2 = factory.get_tree_type("橡树", "深绿", "粗糙")
        t3 = factory.get_tree_type("橡树", "深绿", "粗糙")
        assert t1 is t2
        assert t2 is t3
        # 缓存中只有 1 个树种
        assert factory.tree_type_count == 1
        # 只创建了一次
        assert factory.create_count == 1

    def test_different_types_are_distinct(self) -> None:
        """测试：不同参数的请求返回不同的 TreeType 实例。"""
        factory = TreeFactory()
        oak = factory.get_tree_type("橡树", "深绿", "粗糙")
        pine = factory.get_tree_type("松树", "浅绿", "光滑")
        birch = factory.get_tree_type("桦树", "白", "光滑")
        assert oak is not pine
        assert pine is not birch
        assert oak is not birch
        assert factory.tree_type_count == 3
        assert factory.create_count == 3

    def test_mixed_reuse_and_new(self) -> None:
        """测试：混合请求（既有重复也有新增）时，缓存和创建计数正确。"""
        factory = TreeFactory()
        # 新增 3 个不同类型
        factory.get_tree_type("橡树", "深绿", "粗糙")
        factory.get_tree_type("松树", "浅绿", "光滑")
        factory.get_tree_type("桦树", "白", "光滑")
        assert factory.tree_type_count == 3
        assert factory.create_count == 3

        # 复用已有的 3 个
        factory.get_tree_type("橡树", "深绿", "粗糙")
        factory.get_tree_type("松树", "浅绿", "光滑")
        assert factory.tree_type_count == 3
        assert factory.create_count == 3  # 没有新增

        # 再新增 1 个
        factory.get_tree_type("柳树", "翠绿", "细长")
        assert factory.tree_type_count == 4
        assert factory.create_count == 4

    def test_create_count_equals_type_count_initially(self) -> None:
        """测试：首次创建所有类型时，create_count == tree_type_count。"""
        factory = TreeFactory()
        types_params = [
            ("橡树", "深绿", "粗糙"),
            ("松树", "浅绿", "光滑"),
            ("枫树", "红", "粗糙"),
        ]
        for name, color, texture in types_params:
            factory.get_tree_type(name, color, texture)
        assert factory.create_count == factory.tree_type_count == 3


class TestTree:
    """测试上下文对象 Tree 的行为。"""

    def test_tree_holds_position_and_type(self) -> None:
        """测试 Tree 正确持有坐标和 TreeType 引用。"""
        tt = TreeType("橡树", "深绿", "粗糙")
        tree = Tree(42, 99, tt)
        assert tree.x == 42
        assert tree.y == 99
        assert tree.tree_type is tt

    def test_tree_render_delegates(self) -> None:
        """测试 Tree 的渲染委托给 TreeType。"""
        tt = TreeType("松树", "浅绿", "光滑")
        tree = Tree(5, 10, tt)
        result = tree.render()
        assert result == tt.render(5, 10)


class TestForest:
    """测试 Forest 客户端的行为。"""

    def test_plant_and_render_single_tree(self) -> None:
        """测试种植 1 棵树并渲染。"""
        forest = Forest()
        forest.plant_tree(0, 0, "橡树", "深绿", "粗糙")
        assert forest.tree_count == 1
        results = forest.render()
        assert len(results) == 1
        assert "橡树" in results[0]
        assert "(0, 0)" in results[0]

    def test_plant_multiple_trees(self) -> None:
        """测试种植多棵树，验证数量和渲染结果。"""
        forest = Forest()
        positions = [(0, 0), (10, 20), (30, 40), (50, 60), (70, 80)]
        for x, y in positions:
            forest.plant_tree(x, y, "橡树", "深绿", "粗糙")
        assert forest.tree_count == 5
        results = forest.render()
        assert len(results) == 5
        for (x, y), line in zip(positions, results):
            assert f"({x}, {y})" in line

    def test_shared_treetypes_across_many_trees(self) -> None:
        """测试：大量树共享少数 TreeType，验证工厂复用。"""
        forest = Forest()
        tree_count = 100
        type_names = ["橡树", "松树", "桦树"]
        for i in range(tree_count):
            name = type_names[i % len(type_names)]
            forest.plant_tree(i, i * 2, name, "绿色", "标准")
        assert forest.tree_count == tree_count
        # 只有 3 种 TreeType
        assert forest.factory.tree_type_count == 3
        assert forest.factory.create_count == 3
        # 每棵树都渲染成功
        results = forest.render()
        assert len(results) == tree_count

    def test_render_correct_positions(self) -> None:
        """测试：渲染输出包含正确的坐标位置。"""
        forest = Forest()
        forest.plant_tree(1, 2, "橡树", "深绿", "粗糙")
        forest.plant_tree(100, 200, "松树", "浅绿", "光滑")
        results = forest.render()
        assert "(1, 2)" in results[0]
        assert "(100, 200)" in results[1]

    def test_statistics_output(self) -> None:
        """测试：statistics 输出包含关键信息。"""
        forest = Forest()
        for i in range(50):
            forest.plant_tree(i, i, f"树种{i % 5}", "绿色", "标准")
        stats = forest.statistics()
        assert "50" in stats  # 树的总数
        assert "5" in stats   # 唯一 TreeType 数量
        assert "45" in stats  # 避免了重复创建


class TestMemoryComparison:
    """测试享元模式的内存节省效果。"""

    def test_without_flyweight_object_count(self) -> None:
        """测试：不使用享元时，每个对象都独立创建。"""
        count = 200
        obj_count, fields = simulate_without_flyweight(count)
        assert obj_count == count
        assert fields == count * 5  # HeavyTree 有 5 个属性字段

    def test_with_flyweight_reuses_types(self) -> None:
        """测试：使用享元时 TreeType 被复用了。"""
        count = 300
        tree_count, type_count, fields = simulate_with_flyweight(count)
        assert tree_count == count
        # 3 种类型（i % 3），tree_type_count ≤ 3
        assert type_count <= 3
        # 属性字段 = Tree 对象 * 3 + TreeType 对象 * 3
        assert fields == tree_count * 3 + type_count * 3

    def test_memory_savings_ratio(self) -> None:
        """测试：享元模式显著减少属性字段数量。"""
        count = 500
        _, without_fields = simulate_without_flyweight(count)
        _, type_count, with_fields = simulate_with_flyweight(count)
        assert with_fields < without_fields
        savings_ratio = (without_fields - with_fields) / without_fields
        # 对于 3 种类型、500 棵树，节省率应该超过 35%
        assert savings_ratio > 0.35
        print(f"\n  享元内存节省率: {savings_ratio * 100:.1f}%")

    def test_reuse_statistics_print(self) -> None:
        """测试：打印树种复用统计信息。"""
        forest = Forest()
        for i in range(200):
            forest.plant_tree(
                i % 50,
                i // 50,
                f"树种{i % 4}",
                f"颜色{i % 4}",
                f"纹理{i % 4}",
            )
        print(f"\n  树种复用统计:")
        print(f"    森林总树数:     {forest.tree_count}")
        print(f"    唯一 TreeType:  {forest.factory.tree_type_count}")
        print(f"    创建次数:       {forest.factory.create_count}")
        reuse_rate = (
            1 - forest.factory.tree_type_count / forest.tree_count
        ) * 100
        print(f"    复用率:          {reuse_rate:.1f}%")
        print(f"    TreeType 创建次数 == 缓存数量: "
              f"{forest.factory.create_count == forest.factory.tree_type_count}")
        assert forest.factory.create_count == forest.factory.tree_type_count
        assert forest.factory.tree_type_count == 4  # i % 4


class TestIntegration:
    """集成测试：端到端验证享元模式工作流。"""

    def test_full_workflow(self) -> None:
        """测试完整的森林创建→渲染→统计流程。"""
        forest = Forest()

        # 种植 200 棵树，4 种类型
        type_params = [
            ("橡树", "深绿", "粗糙"),
            ("松树", "浅绿", "光滑"),
            ("桦树", "白", "光滑"),
            ("枫树", "红", "粗糙"),
        ]
        for i in range(200):
            name, color, texture = type_params[i % 4]
            forest.plant_tree(i, i * 3, name, color, texture)

        assert forest.tree_count == 200
        assert forest.factory.tree_type_count == 4

        # 渲染验证
        results = forest.render()
        assert len(results) == 200
        assert "(0, 0)" in results[0]
        assert "(199, 597)" in results[199]

        # 同种类型共享验证
        oak = forest.factory.get_tree_type("橡树", "深绿", "粗糙")
        same_oak = forest.factory.get_tree_type("橡树", "深绿", "粗糙")
        assert oak is same_oak

        # 统计验证
        stats = forest.statistics()
        assert "200" in stats
        assert "4" in stats
        print(f"\n  集成测试统计:\n{stats}")
