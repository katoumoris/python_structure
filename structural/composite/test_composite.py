"""
组合模式（Composite Pattern）单元测试

测试覆盖：
  1. 单个文件的大小
  2. 目录包含多个文件时的大小累加
  3. 嵌套目录的递归大小计算
  4. display() 树形结构输出
  5. add/remove 子节点操作
"""

import pytest
from structural.composite.composite import File, Directory


class TestFile:
    """测试叶子节点（File）"""

    def test_single_file_size(self):
        """测试单个文件的大小"""
        f = File("readme.txt", 1024)
        assert f.name == "readme.txt"
        assert f.get_size() == 1024

    def test_single_file_display(self):
        """测试单个文件的 display 输出"""
        f = File("readme.txt", 1024)
        output = f.display()
        assert "readme.txt" in output
        assert "1024 bytes" in output

    def test_file_zero_size(self):
        """测试空文件（大小为 0）"""
        f = File("empty.log", 0)
        assert f.get_size() == 0


class TestDirectory:
    """测试组合节点（Directory）"""

    def test_directory_with_files(self):
        """测试目录包含多个文件时，大小为文件大小之和"""
        d = Directory("docs")
        d.add(File("a.txt", 100))
        d.add(File("b.txt", 200))
        d.add(File("c.txt", 300))

        assert d.get_size() == 600

    def test_nested_directory_size(self):
        """测试嵌套目录：深层递归正确累加所有文件大小"""
        root = Directory("root")

        src = Directory("src")
        src.add(File("main.py", 500))
        src.add(File("utils.py", 300))

        tests = Directory("tests")
        tests.add(File("test_main.py", 400))

        root.add(src)
        root.add(tests)
        root.add(File("README.md", 100))

        assert root.get_size() == 1300  # 500 + 300 + 400 + 100

    def test_empty_directory(self):
        """测试空目录大小为 0"""
        d = Directory("empty")
        assert d.get_size() == 0

    def test_add_child(self):
        """测试添加子节点"""
        d = Directory("project")
        f = File("config.json", 50)
        d.add(f)
        assert len(d.get_children()) == 1
        assert d.get_children()[0] is f

    def test_remove_child(self):
        """测试移除子节点"""
        d = Directory("project")
        f1 = File("a.txt", 10)
        f2 = File("b.txt", 20)
        d.add(f1)
        d.add(f2)

        d.remove(f1)
        assert len(d.get_children()) == 1
        assert d.get_children()[0] is f2
        assert d.get_size() == 20

    def test_remove_nonexistent_child(self):
        """测试移除不存在的子节点时抛出 ValueError"""
        d = Directory("project")
        f = File("a.txt", 10)
        with pytest.raises(ValueError):
            d.remove(f)

    def test_display_output_format(self):
        """测试 display() 输出包含预期的结构信息"""
        root = Directory("project")
        src = Directory("src")
        src.add(File("main.py", 100))
        root.add(src)
        root.add(File("README.md", 50))

        output = root.display()

        # 验证目录名存在
        assert "📁 project/" in output
        assert "📁 src/" in output
        # 验证文件名存在
        assert "main.py" in output
        assert "README.md" in output
        # 验证文件大小存在
        assert "100 bytes" in output
        assert "50 bytes" in output

    def test_display_has_tree_structure(self):
        """测试 display() 输出包含树形结构符号"""
        root = Directory("root")
        root.add(File("a.txt", 10))
        root.add(File("b.txt", 20))

        output = root.display()
        # 验证包含树形连接符号
        assert "├──" in output or "└──" in output

    def test_deeply_nested_directory(self):
        """测试深层嵌套目录（3 层以上）的大小计算"""
        l1 = Directory("level1")
        l2 = Directory("level2")
        l3 = Directory("level3")
        l3.add(File("deep.txt", 42))
        l2.add(l3)
        l1.add(l2)
        l1.add(File("top.txt", 10))

        assert l1.get_size() == 52
        assert l2.get_size() == 42
        assert l3.get_size() == 42

    def test_polymorphism(self):
        """测试多态：统一接口处理 File 和 Directory"""
        nodes = [
            File("a.txt", 10),
            File("b.txt", 20),
            Directory("sub"),
        ]
        nodes[2].add(File("c.txt", 30))

        # 所有节点都可以调用 get_size()
        sizes = [node.get_size() for node in nodes]
        assert sizes == [10, 20, 30]

        # 所有节点都可以调用 display()
        for node in nodes:
            output = node.display()
            assert isinstance(output, str)

    def test_children_independent(self):
        """测试 get_children() 返回的是副本，不影响内部状态"""
        d = Directory("dir")
        d.add(File("a.txt", 10))
        children = d.get_children()
        children.append(File("fake.txt", 999))
        # 原始目录不应受影响
        assert len(d.get_children()) == 1
        assert d.get_size() == 10
