"""
组合模式（Composite Pattern）实现

将对象组合成树形结构以表示"部分-整体"的层次结构。
组合模式使得客户端对单个对象和组合对象的使用具有一致性。

本示例以文件系统为场景：
  - FileSystemNode: 抽象组件接口
  - File:           叶子节点（文件）
  - Directory:      组合节点（目录），可以包含子节点
"""

from abc import ABC, abstractmethod
from typing import List


class FileSystemNode(ABC):
    """
    抽象组件（Component）

    定义了叶子节点和组合节点的统一接口。
    所有子类必须实现 get_size() 和 display() 方法。
    """

    def __init__(self, name: str):
        """
        初始化文件系统节点

        Args:
            name: 节点名称（文件名或目录名）
        """
        self._name = name

    @property
    def name(self) -> str:
        """返回节点名称"""
        return self._name

    @abstractmethod
    def get_size(self) -> int:
        """
        获取节点大小（字节）

        - 对于 File：直接返回文件自身大小
        - 对于 Directory：递归累加所有子节点的大小
        """
        pass

    @abstractmethod
    def display(self, indent: str = "", prefix: str = "") -> str:
        """
        以树形结构展示节点信息

        Args:
            indent: 当前缩进字符串，用于递归展示层级关系
            prefix: 当前节点的树形连接线前缀（如 "├── " 或 "└── "）

        Returns:
            格式化的树形结构字符串
        """
        pass


class File(FileSystemNode):
    """
    叶子节点（Leaf）

    表示文件系统中的文件，是最小单元，不包含任何子节点。
    """

    def __init__(self, name: str, size: int):
        """
        初始化文件节点

        Args:
            name: 文件名
            size: 文件大小（字节）
        """
        super().__init__(name)
        self._size = size

    def get_size(self) -> int:
        """返回文件自身大小"""
        return self._size

    def display(self, indent: str = "", prefix: str = "├── ") -> str:
        """
        展示文件信息

        格式示例：
            ├── README.md (1024 bytes)

        Args:
            indent: 缩进字符串
            prefix: 树形连接线前缀，由父节点传入
        """
        return f"{indent}{prefix}{self._name} ({self._size} bytes)"


class Directory(FileSystemNode):
    """
    组合节点（Composite）

    表示文件系统中的目录，可以包含文件（File）和子目录（Directory）。
    通过递归方式统一处理叶子节点和组合节点。
    """

    def __init__(self, name: str):
        """
        初始化目录节点

        Args:
            name: 目录名
        """
        super().__init__(name)
        self._children: List[FileSystemNode] = []

    def add(self, node: FileSystemNode) -> None:
        """
        向目录中添加子节点（文件或子目录）

        Args:
            node: 要添加的文件系统节点
        """
        self._children.append(node)

    def remove(self, node: FileSystemNode) -> None:
        """
        从目录中移除子节点

        Args:
            node: 要移除的文件系统节点

        Raises:
            ValueError: 当子节点不存在时抛出
        """
        self._children.remove(node)

    def get_children(self) -> List[FileSystemNode]:
        """返回所有子节点的列表（副本）"""
        return list(self._children)

    def get_size(self) -> int:
        """
        递归计算目录总大小

        遍历所有子节点，累加每个子节点的 get_size() 结果。
        由于多态机制，无需区分子节点是 File 还是 Directory。

        Returns:
            目录下所有文件的总大小（字节）
        """
        return sum(child.get_size() for child in self._children)

    def display(self, indent: str = "", prefix: str = "") -> str:
        """
        递归展示目录树结构

        先展示目录自身，再递归展示所有子节点。
        每个子节点增加一层缩进，形成树形视觉效果。

        格式示例：
            📁 root/
            ├── 📁 src/
            │   ├── main.py (512 bytes)
            │   └── utils.py (256 bytes)
            └── README.md (1024 bytes)

        Args:
            indent: 当前缩进字符串
            prefix: 当前节点的树形连接线前缀，根节点传入空字符串

        Returns:
            格式化的目录树字符串
        """
        lines = [f"{indent}{prefix}📁 {self._name}/"]

        for i, child in enumerate(self._children):
            is_last = (i == len(self._children) - 1)
            child_prefix = "└── " if is_last else "├── "
            child_indent = indent + ("    " if not prefix else "│   ")

            # 根节点的子节点：缩进保持 "│   " 用于后续层级
            # 非根节点的子节点：需根据当前 prefix 决定延续缩进
            if prefix:
                if "└──" in prefix:
                    child_indent = indent + "    "
                else:
                    child_indent = indent + "│   "
            else:
                child_indent = indent + "│   "

            lines.append(child.display(child_indent, child_prefix))

        return "\n".join(lines)
