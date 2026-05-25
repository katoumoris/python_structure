"""
迭代器模式（Iterator Pattern）实现

提供一种方法顺序访问一个聚合对象中的各个元素，而又不暴露其内部的表示。

本实现涵盖三种风格：
  1. 经典 GoF 风格 —— 独立的 Iterator 对象（has_next / next）
  2. Python 原生协议 —— __iter__ / __next__ 魔法方法
  3. 生成器风格 —— yield 惰性迭代

结构概览：
  Iterable (create_iterator)  ←── 被 BookShelf / BinaryTree / WordCollection 实现
       │
  Iterator (has_next, next)   ←── 被 ArrayIterator / TreeIterator / FilterIterator 实现
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections import deque
from typing import Any, Callable, Generator, Iterator as TypingIterator, List, Optional


# ═══════════════════════════════════════════════════════════════════════════════
# 一、经典 GoF 风格迭代器接口
# ═══════════════════════════════════════════════════════════════════════════════


class Iterator(ABC):
    """
    迭代器抽象接口（GoF 风格）

    定义了遍历聚合对象所需的核心操作：
      - has_next(): 判断是否还有下一个元素
      - next():     返回下一个元素并推进游标

    Python 中更推荐使用原生协议（__iter__ / __next__），
    但此接口用于展示经典设计模式的语义。
    """

    @abstractmethod
    def has_next(self) -> bool:
        """判断迭代器是否还有下一个元素可以返回"""
        pass

    @abstractmethod
    def next(self) -> Any:
        """
        返回当前元素并将游标推进到下一个元素

        Returns:
            当前游标位置的元素

        Raises:
            StopIteration: 当 has_next() == False 时抛出，表示迭代结束
        """
        pass



class Aggregate(ABC):
    """
    聚合对象抽象接口（GoF 风格）

    定义一个创建迭代器的工厂方法。
    所有的具体聚合类（BookShelf、BinaryTree、WordCollection）都实现此接口。
    """

    @abstractmethod
    def create_iterator(self) -> Iterator:
        """创建并返回一个用于遍历此聚合对象的迭代器"""
        pass


# ═══════════════════════════════════════════════════════════════════════════════
# 二、具体迭代器实现
# ═══════════════════════════════════════════════════════════════════════════════


class ArrayIterator(Iterator):
    """
    数组迭代器 —— 最简单的顺序遍历

    内部维护一个游标 _index，每次调用 next() 后 _index 自增。
    时间复杂度：O(n)，空间复杂度：O(1)。

    适用场景：
      - 列表 / 数组 / 顺序容器的遍历
      - 需要正向顺序访问的场景
    """

    def __init__(self, items: List[Any]) -> None:
        """
        初始化数组迭代器

        Args:
            items: 要遍历的元素列表（会保存引用，不会复制）
        """
        self._items = items
        self._index = 0

    def has_next(self) -> bool:
        """当游标未越界时，返回 True"""
        return self._index < len(self._items)

    def next(self) -> Any:
        """
        返回当前元素并前进游标

        Returns:
            列表中第 _index 个元素

        Raises:
            StopIteration: 所有元素已遍历完毕
        """
        if not self.has_next():
            raise StopIteration("数组迭代器已到达末尾")
        item = self._items[self._index]
        self._index += 1
        return item


class TreeIterator(Iterator):
    """
    二叉树深度优先（DFS - 先序遍历）迭代器

    使用栈（stack）模拟递归，以"根 → 左 → 右"的顺序遍历二叉树节点。
    与递归 DFS 的区别：此处使用显式栈，避免递归深度过大的问题。

    遍历过程：
      1. 将根节点入栈
      2. 弹出栈顶节点 → 输出
      3. 将右子节点入栈（后进先出，所以右先入、左后入）
      4. 将左子节点入栈
      5. 重复 2-4 直到栈为空

    时间复杂度：O(n)，空间复杂度：O(h)，h 为树高。

    适用场景：
      - 二叉树 / 多叉树的深度优先遍历
      - 表达式树求值
      - 文件系统文件夹展开
    """

    def __init__(self, root: Optional["TreeNode"]) -> None:
        """
        初始化二叉树 DFS 迭代器

        Args:
            root: 二叉树根节点，如果为 None 则迭代器为空
        """
        self._stack: List[TreeNode] = []
        if root is not None:
            self._stack.append(root)

    def has_next(self) -> bool:
        """当栈非空时，还有节点未访问"""
        return len(self._stack) > 0

    def next(self) -> Any:
        """
        弹出栈顶节点，将其子节点按"右先左后"入栈

        Returns:
            当前栈顶节点的值

        Raises:
            StopIteration: 栈已空，遍历结束
        """
        if not self.has_next():
            raise StopIteration("二叉树迭代器已访问完所有节点")

        node = self._stack.pop()
        # 先压入右子节点，再压入左子节点
        # 这样左子节点会先被弹出，实现"根 → 左 → 右"的先序顺序
        if node.right is not None:
            self._stack.append(node.right)
        if node.left is not None:
            self._stack.append(node.left)

        return node.value


class FilterIterator(Iterator):
    """
    过滤迭代器 —— 包装另一个迭代器，只返回满足条件的元素

    这是一个装饰器模式的典型应用：在不修改原迭代器的前提下，增强其行为。
    FilterIterator 持有一个被包装的迭代器，通过谓词（predicate）筛选输出。

    实现细节：
      - 使用 _lookahead 预先"偷看"下一个满足条件的元素
      - _advance() 方法不断推进内部迭代器，直到找到满足条件的元素或迭代结束

    时间复杂度：O(n)（需要遍历所有元素以判断是否满足条件）
    空间复杂度：O(1)（仅缓存一个前瞻元素）

    适用场景：
      - 数据流过滤（如筛选偶数、正数、特定前缀字符串等）
      - 在管道式处理中作为中间处理环节
      - 链式调用：FilterIterator(FilterIterator(MapIterator(...)))
    """

    def __init__(self, wrapped: Iterator, predicate: Callable[[Any], bool]) -> None:
        """
        初始化过滤迭代器

        Args:
            wrapped:   被包装的底层迭代器
            predicate: 断言函数，接受一个元素，返回 bool
                       例如：lambda x: x > 0
        """
        self._wrapped = wrapped
        self._predicate = predicate
        self._lookahead: Optional[Any] = None
        self._exhausted = False
        # 预取第一个满足条件的元素
        self._advance()

    def _advance(self) -> None:
        """
        推进底层迭代器，找到下一个满足 predicate 条件的元素

        如果找到，存入 _lookahead；如果底层迭代器耗尽，标记 _exhausted。
        """
        while self._wrapped.has_next():
            try:
                candidate = self._wrapped.next()
            except StopIteration:
                self._exhausted = True
                self._lookahead = None
                return
            if self._predicate(candidate):
                self._lookahead = candidate
                return
        self._exhausted = True
        self._lookahead = None

    def has_next(self) -> bool:
        """判断是否还有满足条件的元素"""
        return not self._exhausted

    def next(self) -> Any:
        """
        返回当前缓存的满足条件的元素，并预取下一个

        Returns:
            满足 predicate 条件的元素

        Raises:
            StopIteration: 没有更多满足条件的元素
        """
        if self._exhausted:
            raise StopIteration("过滤迭代器已无更多满足条件的元素")
        result = self._lookahead
        self._advance()
        return result


# ═══════════════════════════════════════════════════════════════════════════════
# 三、辅助数据结构 —— 二叉树节点
# ═══════════════════════════════════════════════════════════════════════════════


class TreeNode:
    """
    二叉树节点

    用于构建树形集合，被 TreeIterator 遍历。

    Attributes:
        value: 节点存储的值
        left:  左子节点
        right: 右子节点
    """

    def __init__(self, value: Any) -> None:
        self.value = value
        self.left: Optional[TreeNode] = None
        self.right: Optional[TreeNode] = None


# ═══════════════════════════════════════════════════════════════════════════════
# 四、具体聚合类实现
# ═══════════════════════════════════════════════════════════════════════════════


class BookShelf(Aggregate):
    """
    书架 —— 数组式聚合集合（最经典的迭代器示例）

    内部用 Python 列表存储 Book 实例。
    create_iterator() 返回 ArrayIterator，按顺序遍历所有书籍。

    Python 原生迭代支持：实现了 __iter__ 协议，
    可以直接用 `for book in shelf` 遍历。
    """

    def __init__(self) -> None:
        """初始化空书架"""
        self._books: List[Book] = []

    def add_book(self, book: Book) -> None:
        """
        向书架添加一本书

        Args:
            book: Book 实例
        """
        self._books.append(book)

    def get_book_at(self, index: int) -> "Book":
        """
        按索引获取书

        Args:
            index: 书籍位置索引

        Returns:
            对应索引的 Book 实例

        Raises:
            IndexError: 索引越界
        """
        return self._books[index]

    def get_length(self) -> int:
        """返回书架中书籍的数量"""
        return len(self._books)

    # --- GoF 风格迭代器 ---

    def create_iterator(self) -> Iterator:
        """创建数组迭代器，按添加顺序遍历所有书籍"""
        return ArrayIterator(self._books.copy())

    # --- Python 原生协议（__iter__ / __next__） ---

    def __iter__(self) -> "BookShelfIterator":
        """
        Python 原生迭代协议入口

        使得 BookShelf 实例可以直接用于 for-in 循环。
        调用 iter(shelf) 时会自动调用此方法。

        Returns:
            BookShelfIterator 实例

        用法：
            shelf = BookShelf()
            for book in shelf:    # ✅ 无需 create_iterator()
                print(book)
        """
        return BookShelfIterator(self)


class Book:
    """
    书籍数据类

    仅用于演示目的，存储书名和作者。
    """

    def __init__(self, title: str, author: str) -> None:
        """
        初始化书籍

        Args:
            title:  书名
            author: 作者
        """
        self.title = title
        self.author = author

    def __repr__(self) -> str:
        return f"Book(title='{self.title}', author='{self.author}')"

    def __str__(self) -> str:
        return f"《{self.title}》({self.author})"


class BookShelfIterator(Iterator):
    """
    Python 原生风格迭代器 —— 同时实现 Iterator 接口和 __iter__ / __next__

    此类是 BookShelf 的内部迭代器，遵循 Python 迭代器协议：
      - __iter__() 返回自身
      - __next__() 在耗尽时抛出 StopIteration

    这使得 BookShelf 可以与 Python 内置函数兼容：
      - for book in shelf
      - list(shelf)
      - next(iter(shelf))
    """

    def __init__(self, book_shelf: BookShelf) -> None:
        """
        初始化书架迭代器

        Args:
            book_shelf: 要遍历的 BookShelf 实例
        """
        self._book_shelf = book_shelf
        self._index = 0

    # --- 实现 GoF Iterator 接口 ---

    def has_next(self) -> bool:
        """GoF 风格：判断是否有下一个元素"""
        return self._index < self._book_shelf.get_length()

    def next(self) -> Book:
        """
        GoF 风格：返回下一个元素

        Returns:
            下一本书

        Raises:
            StopIteration: 遍历完毕
        """
        if not self.has_next():
            raise StopIteration("书架迭代器已到达末尾")
        book = self._book_shelf.get_book_at(self._index)
        self._index += 1
        return book

    # --- 实现 Python 迭代器协议 ---

    def __iter__(self) -> "BookShelfIterator":
        """
        Python 协议：返回迭代器自身

        实现 __iter__ 使得此迭代器可以用于 for-in 循环。
        """
        return self

    def __next__(self) -> Book:
        """
        Python 协议：返回下一个元素

        Python 解释器在 for 循环中会自动调用 __next__(),
        并在捕获到 StopIteration 时终止循环。
        """
        return self.next()


class BinaryTree(Aggregate):
    """
    二叉树集合 —— 树形聚合集合

    提供 GoF 风格的 create_iterator() 方法，
    返回 TreeIterator 实现 DFS 先序遍历。

    同时提供生成器方法 dfs_generator 和 bfs_generator，
    展示 Python 生成器（yield）风格的惰性迭代。
    """

    def __init__(self) -> None:
        """初始化空二叉树"""
        self._root: Optional[TreeNode] = None

    @property
    def root(self) -> Optional[TreeNode]:
        """返回二叉树根节点"""
        return self._root

    @root.setter
    def root(self, node: TreeNode) -> None:
        """设置二叉树根节点"""
        self._root = node

    # --- GoF 风格迭代器 ---

    def create_iterator(self) -> Iterator:
        """
        创建 DFS 先序遍历迭代器

        Returns:
            TreeIterator 实例，按"根 → 左 → 右"顺序遍历
        """
        return TreeIterator(self._root)

    # --- 生成器风格迭代器（yield） ---

    def dfs_generator(self) -> Generator[Any, None, None]:
        """
        深度优先遍历生成器 —— 使用 yield 实现

        Python 的 yield 关键字天然支持惰性迭代：
          每次 for 循环索取下一个值时，生成器函数恢复执行到下一个 yield。

        这种方式比手动实现 Iterator 类更简洁、更 Pythonic。

        Yields:
            二叉树节点的值，按 DFS 先序（根 → 左 → 右）顺序
        """
        if self._root is None:
            return

        stack = [self._root]
        while stack:
            node = stack.pop()
            yield node.value
            if node.right is not None:
                stack.append(node.right)
            if node.left is not None:
                stack.append(node.left)

    def bfs_generator(self) -> Generator[Any, None, None]:
        """
        广度优先遍历生成器 —— 使用 yield 和 deque 实现

        按层级从左到右遍历二叉树。

        Yields:
            二叉树节点的值，按 BFS（层序）顺序
        """
        if self._root is None:
            return

        queue: deque[TreeNode] = deque()
        queue.append(self._root)
        while queue:
            node = queue.popleft()
            yield node.value
            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)


class WordCollection(Aggregate):
    """
    单词集合 —— 字符串数组聚合

    演示 FilterIterator 的实际用法：
      使用 ArrayIterator 遍历所有单词，
      再通过 FilterIterator 筛选满足特定条件的单词。

    """

    def __init__(self, words: Optional[List[str]] = None) -> None:
        """
        初始化单词集合

        Args:
            words: 单词列表，如果为 None 则初始化为空列表
        """
        self._words: List[str] = words if words is not None else []

    def add(self, word: str) -> None:
        """添加一个单词"""
        self._words.append(word)

    def create_iterator(self) -> Iterator:
        """
        创建数组迭代器，遍历所有单词

        Returns:
            ArrayIterator 实例
        """
        return ArrayIterator(self._words.copy())

    def create_filtered_iterator(self, predicate: Callable[[str], bool]) -> FilterIterator:
        """
        创建带过滤条件的迭代器

        先通过 create_iterator() 获取基础迭代器，
        再用 FilterIterator 包装，只返回满足条件的单词。

        Args:
            predicate: 断言函数，如 lambda w: len(w) > 3

        Returns:
            FilterIterator 实例
        """
        base_iterator = self.create_iterator()
        return FilterIterator(base_iterator, predicate)


# ═══════════════════════════════════════════════════════════════════════════════
# 五、便捷迭代工具函数
# ═══════════════════════════════════════════════════════════════════════════════


def iterate_all(iterator: Iterator) -> List[Any]:
    """
    使用 GoF 风格迭代器遍历所有元素

    这是一个外部迭代器的典型使用方式：
      客户端主动调用 has_next() / next() 控制遍历进程。

    Args:
        iterator: 任意实现了 Iterator 接口的对象

    Returns:
        包含所有元素的列表
    """
    items: List[Any] = []
    while iterator.has_next():
        items.append(iterator.next())
    return items


def iterate_with_print(iterator: Iterator, label: str = "") -> List[Any]:
    """
    遍历并打印每个元素，同时返回元素列表

    用于测试和演示时可视化遍历顺序。

    Args:
        iterator: 迭代器实例
        label:    可选的标签，打印在结果前面

    Returns:
        元素列表
    """
    items = []
    if label:
        print(f"\n{label}:")
    while iterator.has_next():
        item = iterator.next()
        items.append(item)
        print(f"  → {item}")
    return items
