# 迭代器模式（Iterator Pattern）

## 一、问题背景

在实际开发中，我们经常需要对不同的数据结构（数组、链表、树、哈希表等）进行遍历。问题是：

- **每种数据结构内部表示不同**：数组用连续内存 + 索引，链表用指针链，树用左右子节点引用
- 如果直接暴露内部结构给客户端，客户端就需要为每种数据结构写一套遍历代码
- 这违反了**封装原则**，也使得客户端和数据结构之间形成**紧耦合**

迭代器模式解决的核心问题：

> **提供一种方法顺序访问一个聚合对象中的各个元素，而又不暴露其内部的表示。**

```
传统做法（紧耦合）：
┌──────────┐    直接用索引/指针操作     ┌──────────────┐
│  客户端   │ ──────────────────────→   │ 聚合对象内部   │
│          │  需要知道 List/Array/Tree │  的具体实现    │
└──────────┘                           └──────────────┘

迭代器模式（松耦合）：
┌──────────┐    ┌───────────┐    ┌──────────────┐
│  客户端   │───→│ Iterator  │───→│  Aggregate   │
│          │    │ has_next()│    │              │
│          │    │ next()    │    │ 内部实现不可见 │
└──────────┘    └───────────┘    └──────────────┘
```

---

## 二、类图

```mermaid
classDiagram
    class Aggregate {
        <<abstract>>
        +create_iterator() Iterator*
    }

    class Iterator {
        <<abstract>>
        +has_next() bool*
        +next() Any*
    }

    class BookShelf {
        -_books: List~Book~
        +add_book(book) None
        +create_iterator() Iterator
        +__iter__() BookShelfIterator
    }

    class BinaryTree {
        -_root: TreeNode
        +create_iterator() Iterator
        +dfs_generator() Generator
        +bfs_generator() Generator
    }

    class WordCollection {
        -_words: List~str~
        +create_iterator() Iterator
        +create_filtered_iterator(pred) FilterIterator
    }

    class ArrayIterator {
        -_items: List
        -_index: int
        +has_next() bool
        +next() Any
    }

    class TreeIterator {
        -_stack: List~TreeNode~
        +has_next() bool
        +next() Any
    }

    class FilterIterator {
        -_wrapped: Iterator
        -_predicate: Callable
        -_lookahead: Any
        +has_next() bool
        +next() Any
    }

    class BookShelfIterator {
        -_book_shelf: BookShelf
        -_index: int
        +has_next() bool
        +next() Book
        +__iter__() self
        +__next__() Book
    }

    class TreeNode {
        +value: Any
        +left: TreeNode
        +right: TreeNode
    }

    class Book {
        +title: str
        +author: str
    }

    Aggregate <|-- BookShelf
    Aggregate <|-- BinaryTree
    Aggregate <|-- WordCollection

    Iterator <|-- ArrayIterator
    Iterator <|-- TreeIterator
    Iterator <|-- FilterIterator
    Iterator <|-- BookShelfIterator

    BookShelf ..> BookShelfIterator : creates
    BookShelf ..> ArrayIterator : creates
    BinaryTree ..> TreeIterator : creates
    WordCollection ..> ArrayIterator : creates
    WordCollection ..> FilterIterator : creates
    FilterIterator o-- Iterator : wraps
    BookShelf o-- Book
    BinaryTree o-- TreeNode
    TreeIterator --> TreeNode : uses
```

---

## 三、遍历过程示例

### 3.1 二叉树 DFS 先序遍历

以示例二叉树为例：

```
         A
       /   \
      B     C
     / \   / \
    D   E F   G
```

TreeIterator 使用栈模拟递归，遍历过程如下：

```
步骤    栈内容（底→顶）          输出    说明
────────────────────────────────────────────────
1      [A]                      —       根节点入栈
2      [B, C]                   A       弹出A，压入右C、左B
3      [B, F, G]                C       弹出C，压入右G、左F
4      [B, F]                   G       弹出G，无子节点
5      [B]                      F       弹出F，无子节点
6      [D, E]                   B       弹出B，压入右E、左D
7      [D]                      E       弹出E，无子节点
8      []                       D       弹出D，栈空，结束

输出序列: A → B → D → E → C → F → G
```

### 3.2 FilterIterator 过滤流程

FilterIterator 通过「前瞻」（lookahead）机制实现过滤：

```
数据源: [1, 2, 3, 4, 5, 6]
谓词:    x % 2 == 0（偶数）

初始化:
  _advance() → 跳过 1 → 找到 2 → _lookahead = 2

next() → 返回 2
  _advance() → 跳过 3 → 找到 4 → _lookahead = 4

next() → 返回 4
  _advance() → 跳过 5 → 找到 6 → _lookahead = 6

next() → 返回 6
  _advance() → 底层耗尽 → _exhausted = True

has_next() → False
```

---

## 四、适用场景

| 场景 | 聚合类型 | 迭代器类型 | 说明 |
|------|---------|-----------|------|
| **自定义集合类** | 数组/列表 | ArrayIterator | 封装内部存储，对外提供统一遍历接口 |
| **树遍历** | 二叉树/多叉树 | TreeIterator | DFS（栈）/ BFS（队列）遍历，不暴露节点结构 |
| **图的遍历** | 有向图/无向图 | GraphIterator | 支持 DFS/BFS/Dijkstra 等策略 |
| **流式处理** | 数据流/管道 | FilterIterator | 过滤、映射、分页等管道操作，惰性求值 |
| **文件系统** | 目录树 | DirectoryIterator | 遍历文件和子目录，支持深度/广度优先 |
| **数据库结果集** | ResultSet | CursorIterator | 逐行读取查询结果，不依赖具体数据库 |
| **分页遍历** | 大数据集 | PageIterator | 按页加载数据，避免一次性加载所有数据 |
| **多集合合并** | 多个集合 | ConcatIterator | 将多个迭代器串联为一个统一的遍历序列 |

---

## 五、实现细节

### 5.1 三种迭代器实现风格的对比

本实现展示了三种 Python 中的迭代器编写方式：

| 风格 | 代码示例 | 优点 | 缺点 |
|------|---------|------|------|
| **GoF 经典风格** | `it = shelf.create_iterator(); while it.has_next(): item = it.next()` | 语义明确，跨语言通用 | 冗长，不 Pythonic |
| **Python 协议** | `for book in shelf:` / `list(shelf)` | 与 Python 生态无缝集成，简洁 | 需要理解 `__iter__` / `__next__` |
| **生成器 yield** | `for value in tree.dfs_generator():` / `list(tree.dfs_generator())` | 最简洁，惰性求值，内存友好 | 不适合需要暂停/恢复、回溯的复杂场景 |

### 5.2 `__iter__` / `__next__` 协议

Python 中任何实现了 `__iter__` 的对象称为**可迭代对象（Iterable）**，实现了 `__next__` 的对象称为**迭代器（Iterator）**。

两者的关系：

```python
# 可迭代对象：实现 __iter__，返回一个迭代器
class BookShelf:
    def __iter__(self):
        return BookShelfIterator(self)

# 迭代器：实现 __iter__（返回自身）和 __next__（返回下一个元素）
class BookShelfIterator:
    def __iter__(self):
        return self                # ← 迭代器 __iter__ 返回自身！

    def __next__(self):
        if 没有更多元素:
            raise StopIteration    # ← 触发 for 循环终止
        return 当前元素
```

关键点：
- **`__iter__` 必须返回一个迭代器**（有 `__next__` 方法的对象）
- **迭代器的 `__iter__` 返回自身**（这是规范，保证 `iter(it) is it`）
- **`StopIteration` 是 Python 内置异常**，`for` 循环自动捕获它来终止

### 5.3 生成器（yield）的惰性迭代

生成器函数中使用 `yield` 关键字，Python 自动将其转换为一个生成器对象（同时实现 `__iter__` 和 `__next__`）：

```python
def dfs_generator(self):
    stack = [self._root]
    while stack:
        node = stack.pop()
        yield node.value         # ← 暂停，返回 value
        # 下次 for 循环索取时，从这里继续执行
        if node.right:
            stack.append(node.right)
```

生成器的优势：
- **惰性求值**：只在需要时才计算下一个元素，不会一次性产生所有结果
- **内存友好**：状态保存在栈帧中，不需要额外的存储空间
- **代码简洁**：一行 `yield` 替代了手写 `__iter__` / `__next__` 类

### 5.4 外部迭代器 vs 内部迭代器

| 类型 | 控制权 | 示例 | 适用场景 |
|------|-------|------|---------|
| **外部迭代器** | 客户端控制遍历进程 | `while it.has_next(): item = it.next()` | 需要灵活控制遍历节奏、提前终止、交错遍历 |
| **内部迭代器** | 迭代器控制遍历进程 | `shelf.for_each(lambda book: print(book))` | 简单的遍历-处理模式，不关心遍历过程 |

本实现的核心是**外部迭代器**——由客户端通过 `has_next()` / `next()` 主动推进遍历进程。

### 5.5 FilterIterator 的前瞻（Lookahead）设计

FilterIterator 需要一个「前瞻」元素的原因：

- 当 `has_next()` 被调用时，迭代器必须能确定是否存在下一个满足条件的元素
- 但底层迭代器没有「peek」（偷看）操作
- 解决方案：在 `_advance()` 中预取一个满足条件的元素，缓存在 `_lookahead` 中
- `has_next()` 只需检查 `_lookahead` 是否有效
- `next()` 返回 `_lookahead`，然后立即预取下一个

---

## 六、优点与缺点

### 优点

| 优点 | 说明 |
|------|------|
| **封装内部结构** | 客户端不需要知道 List、Tree 的内部存储方式，统一使用迭代器接口 |
| **单一职责** | 聚合类专注于数据存储，迭代器类专注于遍历逻辑，职责清晰 |
| **多遍历策略** | 同一聚合可提供多种迭代器（DFS、BFS、过滤、分页），各不影响 |
| **同时多个遍历** | 可以创建多个迭代器实例，独立维护各自的遍历状态 |
| **符合开闭原则** | 新增遍历策略只需新增 Iterator 子类，无需修改聚合类 |
| **惰性求值** | 只在需要时才计算下一个元素，节省内存和计算资源 |

### 缺点

| 缺点 | 说明 |
|------|------|
| **增加了类数量** | 每个聚合+每种遍历策略都可能需要一个单独的类 |
| **简单遍历过度设计** | 对于简单的列表遍历，`for item in my_list` 就已经足够 |
| **并发修改问题** | 如果一个线程在遍历时另一个线程修改了集合，迭代器行为未定义（需要 fail-fast 机制） |
| **抽象层开销** | 每次 `has_next()` + `next()` 调用有额外的方法调用开销 |

---

## 七、Python 生态中的迭代器模式

### 7.1 所有可迭代对象 —— `__iter__` 协议

Python 内置的容器类型都实现了迭代器协议：

```python
# 列表、元组、集合、字典、字符串都是可迭代的
for item in [1, 2, 3]:           # list
    pass
for key in {"a": 1, "b": 2}:      # dict 迭代键
    pass
for char in "hello":              # str 迭代字符
    pass

# 自定义类只需实现 __iter__
class MyRange:
    def __init__(self, n):
        self._n = n
    def __iter__(self):
        self._i = 0
        return self          # 返回自身（如果也实现了 __next__）
    def __next__(self):
        if self._i >= self._n:
            raise StopIteration
        val = self._i
        self._i += 1
        return val
```

### 7.2 `itertools` 模块 —— 迭代器工具箱

Python 标准库 `itertools` 提供了大量迭代器工具，是迭代器模式的典范：

```python
import itertools

# 无限迭代器
itertools.count(10)           # 10, 11, 12, ...
itertools.cycle("ABC")        # A, B, C, A, B, C, ...
itertools.repeat("X", 3)      # X, X, X

# 组合迭代器
itertools.product("AB", [1,2])  # (A,1), (A,2), (B,1), (B,2)
itertools.permutations("ABC", 2) # (A,B), (A,C), (B,A), ...

# 终止迭代器（惰性过滤/映射）
itertools.takewhile(lambda x: x < 5, [1,3,7,2])  # 1, 3
itertools.dropwhile(lambda x: x < 5, [1,3,7,2])  # 7, 2
itertools.filterfalse(lambda x: x % 2, range(10)) # 0, 2, 4, 6, 8

# 分组
itertools.groupby("AAABBBCC")  # (A, [A,A,A]), (B, [B,B,B]), ...
```

### 7.3 `csv.reader` —— 文件流迭代器

`csv.reader` 是迭代器模式的典型应用，逐行惰性读取 CSV 文件：

```python
import csv

with open("data.csv") as f:
    reader = csv.reader(f)
    # reader 是一个迭代器，每次 next() 返回一行
    header = next(reader)  # 读取表头
    for row in reader:     # 逐行遍历，不一次性加载整个文件
        print(row)
```

### 7.4 `re.finditer` —— 惰性正则匹配

`re.finditer` 返回一个迭代器，逐次返回匹配结果，避免一次性生成所有结果：

```python
import re

text = "apple=1 banana=2 cherry=3"
for match in re.finditer(r"(\w+)=(\d+)", text):
    print(match.group(1), "→", match.group(2))
    # apple → 1
    # banana → 2
    # cherry → 3
```

### 7.5 其他典型应用

| 模块/函数 | 迭代器模式应用 |
|----------|-------------|
| **`enumerate()`** | 包装任意可迭代对象，产出 `(索引, 元素)` 对 |
| **`zip()`** | 合并多个可迭代对象，产出元组 |
| **`map()` / `filter()`** | 惰性映射/过滤迭代器（类似本实现的 FilterIterator） |
| **`range()`** | 惰性生成整数序列，不会一次性创建整个列表 |
| **文件对象** | `for line in open("file.txt"):` —— 逐行惰性读取 |
| **`pathlib.Path.glob()`** | 返回生成器，逐个产出匹配的文件路径 |
| **`os.walk()`** | 递归遍历目录树，每层生成 `(root, dirs, files)` 元组 |
| **`collections.deque`** | 支持 `__iter__`，可从头到尾遍历 |
| **SQLAlchemy `Query`** | `query.yield_per(n)` 分批惰性加载数据库记录 |

---

## 八、运行测试

```bash
cd /Users/katoumori/code/Learn_py/python_structure/behavioral/iterator
pytest test_iterator.py -v -s
```

预期输出：

```
test_iterator.py::TestArrayIterator::test_iterates_all_elements_in_order PASSED
test_iterator.py::TestArrayIterator::test_iterates_integers PASSED
test_iterator.py::TestArrayIterator::test_empty_array PASSED
test_iterator.py::TestArrayIterator::test_raises_stop_iteration_when_exhausted PASSED
test_iterator.py::TestArrayIterator::test_single_element PASSED
test_iterator.py::TestArrayIterator::test_iteration_via_helper PASSED
test_iterator.py::TestArrayIterator::test_iteration_with_print_output PASSED
test_iterator.py::TestTreeIterator::test_dfs_preorder_all_nodes PASSED
test_iterator.py::TestTreeIterator::test_tree_visits_all_seven_nodes PASSED
test_iterator.py::TestTreeIterator::test_single_node_tree PASSED
test_iterator.py::TestTreeIterator::test_empty_tree PASSED
test_iterator.py::TestTreeIterator::test_empty_tree_raises_stop_iteration PASSED
test_iterator.py::TestTreeIterator::test_left_skewed_tree PASSED
test_iterator.py::TestTreeIterator::test_right_skewed_tree PASSED
test_iterator.py::TestTreeIterator::test_dfs_iteration_with_print PASSED
test_iterator.py::TestFilterIterator::test_filter_even_numbers PASSED
test_iterator.py::TestFilterIterator::test_filter_words_by_length PASSED
test_iterator.py::TestFilterIterator::test_filter_no_match PASSED
test_iterator.py::TestFilterIterator::test_filter_all_match PASSED
test_iterator.py::TestFilterIterator::test_filter_empty_source PASSED
test_iterator.py::TestFilterIterator::test_filter_with_word_collection PASSED
test_iterator.py::TestFilterIterator::test_chained_filters PASSED
test_iterator.py::TestFilterIterator::test_filter_iteration_with_print PASSED
test_iterator.py::TestPythonNativeIteration::test_for_loop_iteration PASSED
test_iterator.py::TestPythonNativeIteration::test_list_conversion PASSED
test_iterator.py::TestPythonNativeIteration::test_next_function PASSED
test_iterator.py::TestPythonNativeIteration::test_empty_book_shelf_iteration PASSED
test_iterator.py::TestPythonNativeIteration::test_iter_is_its_own_iterator PASSED
test_iterator.py::TestPythonNativeIteration::test_go_f_style_compatibility PASSED
test_iterator.py::TestPythonNativeIteration::test_bookshelf_via_print PASSED
test_iterator.py::TestGeneratorIteration::test_dfs_generator_order PASSED
test_iterator.py::TestGeneratorIteration::test_bfs_generator_order PASSED
test_iterator.py::TestGeneratorIteration::test_empty_tree_generator PASSED
test_iterator.py::TestGeneratorIteration::test_single_node_generator PASSED
test_iterator.py::TestGeneratorIteration::test_generator_is_lazy PASSED
test_iterator.py::TestGeneratorIteration::test_generator_via_for_loop PASSED
test_iterator.py::TestGeneratorIteration::test_bfs_generator_level_order PASSED
test_iterator.py::TestEdgeCasesAndIntegration::test_word_collection_basic_iteration PASSED
test_iterator.py::TestEdgeCasesAndIntegration::test_word_collection_empty PASSED
test_iterator.py::TestEdgeCasesAndIntegration::test_multiple_iterators_independent PASSED
test_iterator.py::TestEdgeCasesAndIntegration::test_bookshelf_go_f_vs_native_consistency PASSED
test_iterator.py::TestEdgeCasesAndIntegration::test_print_all_iteration_sequences PASSED
```

---

## 九、相关设计模式

| 模式 | 关系 |
|------|------|
| **组合模式** | 组合模式常用迭代器来遍历树形结构（DFS/BFS），本实现中的 TreeIterator 即是典型例子 |
| **工厂方法模式** | `create_iterator()` 是一个工厂方法，将迭代器的创建从聚合对象中解耦 |
| **装饰器模式** | FilterIterator 对基础迭代器进行装饰增强，添加过滤功能 |
| **访问者模式** | 如果需要对聚合中每个元素执行复杂操作，访问者模式比迭代器更合适 |
| **备忘录模式** | 可以结合迭代器模式，用备忘录保存和恢复迭代器状态（游标位置） |
