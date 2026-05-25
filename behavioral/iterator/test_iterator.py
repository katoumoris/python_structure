"""
迭代器模式（Iterator Pattern）单元测试

测试覆盖：
  1. ArrayIterator —— 数组迭代器按顺序遍历所有元素
  2. TreeIterator —— 二叉树 DFS 先序遍历正确性
  3. FilterIterator —— 谓词过滤迭代器
  4. Python 原生迭代 —— BookShelf 的 __iter__ / __next__ 协议
  5. 生成器迭代 —— BinaryTree 的 yield 风格遍历
  6. 边界情况 —— 空集合、耗尽后调用、StopIteration
"""

import pytest
from behavioral.iterator.iterator import (
    Aggregate,
    ArrayIterator,
    BinaryTree,
    Book,
    BookShelf,
    FilterIterator,
    Iterator,
    TreeNode,
    TreeIterator,
    WordCollection,
    iterate_all,
    iterate_with_print,
)


# ═══════════════════════════════════════════════════════════════════════════════
# 辅助函数
# ═══════════════════════════════════════════════════════════════════════════════


def build_sample_tree() -> BinaryTree:
    r"""
    构建示例二叉树：

               A
             /   \
            B     C
           / \   / \
          D   E F   G

    DFS 先序（根→左→右）: A, B, D, E, C, F, G
    BFS 层序:             A, B, C, D, E, F, G
    """
    tree = BinaryTree()
    root = TreeNode("A")
    root.left = TreeNode("B")
    root.right = TreeNode("C")
    root.left.left = TreeNode("D")
    root.left.right = TreeNode("E")
    root.right.left = TreeNode("F")
    root.right.right = TreeNode("G")
    tree.root = root
    return tree


# ═══════════════════════════════════════════════════════════════════════════════
# 测试类 1: ArrayIterator
# ═══════════════════════════════════════════════════════════════════════════════


class TestArrayIterator:
    """测试数组迭代器"""

    def test_iterates_all_elements_in_order(self):
        """测试 ArrayIterator 按顺序遍历所有元素"""
        items = ["Python", "Java", "Go", "Rust"]
        it = ArrayIterator(items)

        result = []
        while it.has_next():
            result.append(it.next())

        assert result == ["Python", "Java", "Go", "Rust"]
        print("\nArrayIterator 遍历顺序:", result)

    def test_iterates_integers(self):
        """测试整数列表遍历"""
        items = [10, 20, 30, 40, 50]
        it = ArrayIterator(items)

        result = iterate_all(it)
        assert result == [10, 20, 30, 40, 50]
        print("\n整数遍历:", result)

    def test_empty_array(self):
        """测试空列表 —— has_next() 立即返回 False"""
        it = ArrayIterator([])
        assert it.has_next() is False

    def test_raises_stop_iteration_when_exhausted(self):
        """测试遍历耗尽后抛出 StopIteration"""
        it = ArrayIterator([1, 2])
        it.next()  # 1
        it.next()  # 2

        with pytest.raises(StopIteration):
            it.next()

    def test_single_element(self):
        """测试只有一个元素的列表"""
        it = ArrayIterator([42])
        assert it.has_next() is True
        assert it.next() == 42
        assert it.has_next() is False

    def test_iteration_via_helper(self):
        """测试通过 iterate_all 工具函数遍历"""
        items = ["a", "b", "c"]
        it = ArrayIterator(items)
        result = iterate_all(it)
        assert len(result) == 3
        assert result == items

    def test_iteration_with_print_output(self, capsys):
        """测试 iterate_with_print 的打印输出"""
        items = ["X", "Y", "Z"]
        it = ArrayIterator(items)
        result = iterate_with_print(it, label="测试打印")

        captured = capsys.readouterr()
        assert "测试打印" in captured.out
        assert "→ X" in captured.out
        assert "→ Y" in captured.out
        assert "→ Z" in captured.out
        assert result == ["X", "Y", "Z"]


# ═══════════════════════════════════════════════════════════════════════════════
# 测试类 2: TreeIterator (DFS)
# ═══════════════════════════════════════════════════════════════════════════════


class TestTreeIterator:
    """测试二叉树 DFS 迭代器"""

    def test_dfs_preorder_all_nodes(self):
        """测试 DFS 先序遍历访问所有节点且顺序正确"""
        tree = build_sample_tree()
        it = tree.create_iterator()

        result = iterate_all(it)
        expected = ["A", "B", "D", "E", "C", "F", "G"]
        assert result == expected
        print("\nDFS 先序遍历:", result)

    def test_tree_visits_all_seven_nodes(self):
        """测试二叉树 7 个节点全部被访问"""
        tree = build_sample_tree()
        it = tree.create_iterator()
        result = iterate_all(it)
        assert len(result) == 7

    def test_single_node_tree(self):
        """测试只有一个根节点的二叉树"""
        tree = BinaryTree()
        tree.root = TreeNode("root")
        it = tree.create_iterator()

        result = iterate_all(it)
        assert result == ["root"]

    def test_empty_tree(self):
        """测试空二叉树 —— has_next() 立即返回 False"""
        tree = BinaryTree()
        it = tree.create_iterator()
        assert it.has_next() is False

    def test_empty_tree_raises_stop_iteration(self):
        """测试空二叉树调用 next() 抛出 StopIteration"""
        tree = BinaryTree()
        it = tree.create_iterator()
        with pytest.raises(StopIteration):
            it.next()

    def test_left_skewed_tree(self):
        """测试左斜二叉树（链表状）"""
        tree = BinaryTree()
        root = TreeNode(1)
        root.left = TreeNode(2)
        root.left.left = TreeNode(3)
        root.left.left.left = TreeNode(4)
        tree.root = root

        it = tree.create_iterator()
        result = iterate_all(it)
        assert result == [1, 2, 3, 4]
        print("\n左斜树遍历:", result)

    def test_right_skewed_tree(self):
        """测试右斜二叉树"""
        tree = BinaryTree()
        root = TreeNode(10)
        root.right = TreeNode(20)
        root.right.right = TreeNode(30)
        tree.root = root

        it = tree.create_iterator()
        result = iterate_all(it)
        assert result == [10, 20, 30]
        print("\n右斜树遍历:", result)

    def test_dfs_iteration_with_print(self, capsys):
        """测试 DFS 迭代器配合 iterate_with_print"""
        tree = build_sample_tree()
        it = tree.create_iterator()
        result = iterate_with_print(it, label="DFS 先序遍历")

        captured = capsys.readouterr()
        assert "DFS 先序遍历" in captured.out
        for val in ["A", "B", "D", "E", "C", "F", "G"]:
            assert val in captured.out
        assert len(result) == 7


# ═══════════════════════════════════════════════════════════════════════════════
# 测试类 3: FilterIterator
# ═══════════════════════════════════════════════════════════════════════════════


class TestFilterIterator:
    """测试过滤迭代器"""

    def test_filter_even_numbers(self):
        """测试筛选偶数"""
        numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        base_it = ArrayIterator(numbers)
        filtered = FilterIterator(base_it, lambda x: x % 2 == 0)

        result = iterate_all(filtered)
        assert result == [2, 4, 6, 8, 10]
        print("\n筛选偶数:", result)

    def test_filter_words_by_length(self):
        """测试筛选长度大于 5 的单词"""
        words = ["hello", "hi", "world", "ok", "python", "a"]
        base_it = ArrayIterator(words)
        filtered = FilterIterator(base_it, lambda w: len(w) > 3)

        result = iterate_all(filtered)
        assert result == ["hello", "world", "python"]
        print("\n筛选长单词:", result)

    def test_filter_no_match(self):
        """测试没有元素满足条件 —— 迭代器立即耗尽"""
        numbers = [1, 3, 5, 7]
        base_it = ArrayIterator(numbers)
        filtered = FilterIterator(base_it, lambda x: x > 100)

        result = iterate_all(filtered)
        assert result == []

    def test_filter_all_match(self):
        """测试所有元素都满足条件"""
        numbers = [2, 4, 6]
        base_it = ArrayIterator(numbers)
        filtered = FilterIterator(base_it, lambda x: x % 2 == 0)

        result = iterate_all(filtered)
        assert result == [2, 4, 6]

    def test_filter_empty_source(self):
        """测试对空迭代器使用 FilterIterator"""
        base_it = ArrayIterator([])
        filtered = FilterIterator(base_it, lambda x: True)

        assert filtered.has_next() is False
        with pytest.raises(StopIteration):
            filtered.next()

    def test_filter_with_word_collection(self):
        """测试 WordCollection 的 create_filtered_iterator 集成"""
        wc = WordCollection(["cat", "elephant", "dog", "giraffe", "fox"])
        filtered = wc.create_filtered_iterator(lambda w: len(w) > 3)

        result = iterate_all(filtered)
        assert result == ["elephant", "giraffe"]
        print("\nWordCollection 过滤结果:", result)

    def test_chained_filters(self):
        """测试链式过滤 —— 多个 FilterIterator 嵌套"""
        numbers = list(range(1, 21))  # 1..20
        base_it = ArrayIterator(numbers)
        # 先筛偶数，再筛能被 4 整除的
        filtered1 = FilterIterator(base_it, lambda x: x % 2 == 0)
        filtered2 = FilterIterator(filtered1, lambda x: x % 4 == 0)

        result = iterate_all(filtered2)
        assert result == [4, 8, 12, 16, 20]
        print("\n链式过滤(偶数 + 被4整除):", result)

    def test_filter_iteration_with_print(self, capsys):
        """测试 FilterIterator 的打印输出"""
        numbers = [1, 2, 3, 4, 5]
        base_it = ArrayIterator(numbers)
        filtered = FilterIterator(base_it, lambda x: x >= 3)

        result = iterate_with_print(filtered, label="过滤 >= 3")
        captured = capsys.readouterr()
        assert "过滤 >= 3" in captured.out
        assert "→ 3" in captured.out
        assert "→ 4" in captured.out
        assert "→ 5" in captured.out
        assert result == [3, 4, 5]


# ═══════════════════════════════════════════════════════════════════════════════
# 测试类 4: Python 原生迭代（__iter__ / __next__）
# ═══════════════════════════════════════════════════════════════════════════════


class TestPythonNativeIteration:
    """测试 Python 原生迭代协议"""

    def test_for_loop_iteration(self):
        """测试 BookShelf 可以直接用于 for-in 循环"""
        shelf = BookShelf()
        shelf.add_book(Book("设计模式", "GoF"))
        shelf.add_book(Book("重构", "Martin Fowler"))
        shelf.add_book(Book("代码整洁之道", "Robert Martin"))

        titles = []
        for book in shelf:
            titles.append(book.title)

        assert titles == ["设计模式", "重构", "代码整洁之道"]
        print("\nfor-in 遍历书架:", titles)

    def test_list_conversion(self):
        """测试 list(shelf) 转换"""
        shelf = BookShelf()
        shelf.add_book(Book("Python 编程", "Mark Lutz"))
        shelf.add_book(Book("流畅的 Python", "Luciano Ramalho"))

        book_list = list(shelf)
        assert len(book_list) == 2
        assert book_list[0].title == "Python 编程"
        assert book_list[1].title == "流畅的 Python"
        print("\nlist() 转换结果:", [str(b) for b in book_list])

    def test_next_function(self):
        """测试 next(iter(_)) 内置函数"""
        shelf = BookShelf()
        shelf.add_book(Book("算法导论", "CLRS"))

        it = iter(shelf)
        book = next(it)
        assert book.title == "算法导论"

        with pytest.raises(StopIteration):
            next(it)

    def test_empty_book_shelf_iteration(self):
        """测试空书架遍历"""
        shelf = BookShelf()
        books = list(shelf)
        assert books == []

    def test_iter_is_its_own_iterator(self):
        """测试迭代器的 __iter__ 返回自身"""
        shelf = BookShelf()
        shelf.add_book(Book("测试", "作者"))
        it = iter(shelf)
        assert it is iter(it)  # 迭代器 __iter__ 返回自身

    def test_go_f_style_compatibility(self):
        """测试 BookShelfIterator 同时兼容 GoF 接口"""
        shelf = BookShelf()
        shelf.add_book(Book("GoF 兼容测试", "Tester"))

        it = shelf.create_iterator()
        assert it.has_next() is True
        book = it.next()
        assert book.title == "GoF 兼容测试"
        assert it.has_next() is False

    def test_bookshelf_via_print(self, capsys):
        """测试打印遍历过程中每个元素"""
        shelf = BookShelf()
        shelf.add_book(Book("A", "a"))
        shelf.add_book(Book("B", "b"))

        print("\nPython 原生迭代:")
        for book in shelf:
            print(f"  → {book}")

        captured = capsys.readouterr()
        assert "→ 《A》(a)" in captured.out
        assert "→ 《B》(b)" in captured.out


# ═══════════════════════════════════════════════════════════════════════════════
# 测试类 5: 生成器迭代（yield）
# ═══════════════════════════════════════════════════════════════════════════════


class TestGeneratorIteration:
    """测试 yield 生成器风格的迭代"""

    def test_dfs_generator_order(self):
        """测试 DFS 生成器的遍历顺序"""
        tree = build_sample_tree()
        result = list(tree.dfs_generator())
        expected = ["A", "B", "D", "E", "C", "F", "G"]
        assert result == expected
        print("\nDFS 生成器遍历:", result)

    def test_bfs_generator_order(self):
        """测试 BFS 生成器的遍历顺序"""
        tree = build_sample_tree()
        result = list(tree.bfs_generator())
        expected = ["A", "B", "C", "D", "E", "F", "G"]
        assert result == expected
        print("\nBFS 生成器遍历:", result)

    def test_empty_tree_generator(self):
        """测试空树生成器"""
        tree = BinaryTree()
        dfs_result = list(tree.dfs_generator())
        bfs_result = list(tree.bfs_generator())
        assert dfs_result == []
        assert bfs_result == []

    def test_single_node_generator(self):
        """测试单节点树的生成器"""
        tree = BinaryTree()
        tree.root = TreeNode("only")
        assert list(tree.dfs_generator()) == ["only"]
        assert list(tree.bfs_generator()) == ["only"]

    def test_generator_is_lazy(self):
        """测试生成器的惰性求值特性"""
        tree = build_sample_tree()
        gen = tree.dfs_generator()
        # 第一次只取前 3 个元素
        first_three = [next(gen) for _ in range(3)]
        assert first_three == ["A", "B", "D"]
        print(f"\nDFS 生成器惰性取值(前3个): {first_three}")

        # 继续取完剩余元素
        rest = list(gen)
        assert rest == ["E", "C", "F", "G"]
        print(f"DFS 生成器继续取值(剩余): {rest}")

    def test_generator_via_for_loop(self):
        """测试生成器可以直接用于 for 循环"""
        tree = build_sample_tree()
        collected = []
        print("\n生成器 for-in 遍历:")
        for value in tree.dfs_generator():
            collected.append(value)
            print(f"  → {value}")

        assert collected == ["A", "B", "D", "E", "C", "F", "G"]

    def test_bfs_generator_level_order(self, capsys):
        """测试 BFS 生成器打印输出"""
        tree = build_sample_tree()
        print("\nBFS 生成器层序遍历:")
        for value in tree.bfs_generator():
            print(f"  → {value}")

        captured = capsys.readouterr()
        for val in ["A", "B", "C", "D", "E", "F", "G"]:
            assert val in captured.out


# ═══════════════════════════════════════════════════════════════════════════════
# 测试类 6: 边界情况与集成
# ═══════════════════════════════════════════════════════════════════════════════


class TestEdgeCasesAndIntegration:
    """测试边界情况和多组件集成"""

    def test_word_collection_basic_iteration(self):
        """测试 WordCollection 基本迭代"""
        wc = WordCollection(["alpha", "beta", "gamma"])
        it = wc.create_iterator()
        result = iterate_all(it)
        assert result == ["alpha", "beta", "gamma"]

    def test_word_collection_empty(self):
        """测试空 WordCollection"""
        wc = WordCollection()
        it = wc.create_iterator()
        assert it.has_next() is False

    def test_multiple_iterators_independent(self):
        """测试同一集合的多个迭代器互不影响"""
        items = [1, 2, 3, 4, 5]
        it1 = ArrayIterator(items)
        it2 = ArrayIterator(items)

        assert it1.next() == 1
        assert it1.next() == 2
        # it2 仍然从头开始
        assert it2.next() == 1
        assert it2.next() == 2
        assert it2.next() == 3

    def test_bookshelf_go_f_vs_native_consistency(self):
        """测试 GoF 风格和原生风格结果一致"""
        shelf = BookShelf()
        shelf.add_book(Book("一", "甲"))
        shelf.add_book(Book("二", "乙"))
        shelf.add_book(Book("三", "丙"))

        gof_result = iterate_all(shelf.create_iterator())
        native_result = list(shelf)

        assert gof_result == native_result
        print(f"\nGoF 遍历: {[str(b) for b in gof_result]}")
        print(f"原生遍历: {[str(b) for b in native_result]}")

    def test_print_all_iteration_sequences(self, capsys):
        """
        完整打印所有迭代序列 —— 可视化验证

        输出 TreeIterator DFS、BFS Generator、FilterIterator、Python 原生 for-in 的结果
        """
        # 1. 树遍历
        tree = build_sample_tree()

        print("\n" + "=" * 60)
        print(" 迭代序列完整演示")
        print("=" * 60)

        it = tree.create_iterator()
        iterate_with_print(it, "① DFS 先序遍历 (TreeIterator)")

        print("\n② BFS 层序遍历 (yield generator):")
        for val in tree.bfs_generator():
            print(f"  → {val}")

        # 2. 过滤迭代
        numbers = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        base = ArrayIterator(numbers)
        filtered = FilterIterator(base, lambda x: x % 2 == 0)
        iterate_with_print(filtered, "③ 数组过滤(偶数)")

        # 3. Python 原生
        shelf = BookShelf()
        shelf.add_book(Book("设计模式", "GoF"))
        shelf.add_book(Book("重构", "Martin Fowler"))
        shelf.add_book(Book("代码整洁之道", "Robert Martin"))

        print("\n④ Python 原生 for-in 迭代:")
        for book in shelf:
            print(f"  → {book}")

        # 4. 生成器惰性示例
        print("\n⑤ 生成器惰性求值演示 (DFS):")
        gen = tree.dfs_generator()
        print(f"  第1个: {next(gen)}")
        print(f"  第2个: {next(gen)}")
        print(f"  第3个: {next(gen)}")
        print(f"  剩余: {list(gen)}")

        print("\n" + "=" * 60)

        captured = capsys.readouterr()
        assert "DFS 先序遍历" in captured.out
        assert "BFS 层序遍历" in captured.out
        assert "偶数" in captured.out
        assert "for-in" in captured.out
        assert "惰性" in captured.out
