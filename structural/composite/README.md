# 组合模式（Composite Pattern）

## 一、问题背景

在实际开发中，我们经常遇到**树形结构**的数据。例如：

- 文件系统中的**文件**（叶子）和**目录**（容器）
- GUI 界面中的**按钮**（叶子）和**面板/容器**（组合）
- 组织结构中的**员工**（叶子）和**部门**（组合）

传统做法需要用 `isinstance` 或类型标签来判断一个对象是叶子还是容器，导致客户端代码充斥着条件分支，难以扩展。

组合模式的核心思想是：**将叶子节点和组合节点统一抽象为同一种类型**，让客户端无需区分两者，使用统一的方式操作整个树结构。

```
     ┌─────────────┐
     │    客户端    │  只依赖 Component 接口
     └──────┬──────┘
            │ 调用 get_size() / display()
     ┌──────┴──────┐
     │  Component  │  抽象接口
     └──┬──────┬───┘
        │      │
   ┌────┴─┐ ┌──┴──────┐
   │ Leaf │ │Composite│
   └──────┘ └──┬──────┘
               │ 持有 Component 列表
               │ 递归委托给子节点
```

---

## 二、类图

```mermaid
classDiagram
    class FileSystemNode {
        <<abstract>>
        -_name: str
        +name: str
        +get_size() int*
        +display(indent) str*
    }

    class File {
        -_size: int
        +get_size() int
        +display(indent) str
    }

    class Directory {
        -_children: List~FileSystemNode~
        +add(node) None
        +remove(node) None
        +get_children() List
        +get_size() int
        +display(indent) str
    }

    FileSystemNode <|-- File
    FileSystemNode <|-- Directory
    Directory o-- FileSystemNode : children
```

---

## 三、树形结构示例

以以下目录结构为例：

```
📁 root/
│   ├── 📁 src/
│   │   ├── main.py (500 bytes)
│   │   └── utils.py (300 bytes)
│   ├── 📁 tests/
│   │   └── test_main.py (400 bytes)
│   └── README.md (100 bytes)
```

对应的对象关系图：

```mermaid
graph TD
    root["📁 root (Directory)"]
    src["📁 src (Directory)"]
    tests["📁 tests (Directory)"]
    main["📄 main.py (File, 500B)"]
    utils["📄 utils.py (File, 300B)"]
    test_main["📄 test_main.py (File, 400B)"]
    readme["📄 README.md (File, 100B)"]

    root --> src
    root --> tests
    root --> readme
    src --> main
    src --> utils
    tests --> test_main
```

调用 `root.get_size()` 的执行流程：

```
root.get_size()
  → src.get_size()      # 500 + 300 = 800
      → main.get_size() # 500
      → utils.get_size()# 300
  → tests.get_size()    # 400
      → test_main.get_size() # 400
  → readme.get_size()   # 100
  = 1300
```

---

## 四、适用场景

| 场景 | 叶子节点 | 组合节点 | 示例 |
|------|---------|---------|------|
| **文件系统** | 文件 | 目录 | `os.walk()` |
| **GUI 组件树** | 按钮、文本框 | 面板、窗口 | Swing、Qt |
| **组织架构** | 员工 | 部门、子公司 | HR 系统 |
| **菜单系统** | 菜单项 | 子菜单 | Web/桌面应用导航 |
| **HTML DOM** | 文本节点 | 元素节点 | 浏览器渲染树 |
| **表达式树** | 操作数 | 运算符 | 编译器 AST |
| **账单/订单** | 单个商品 | 套餐/组合商品 | 电商系统 |
| **军衔编制** | 士兵 | 排、连、营 | 军事模拟 |
| **绘图系统** | 圆形、矩形 | 图层/组合图形 | SVG、Canvas |

---

## 五、实现细节

### 5.1 安全式组合 vs 透明式组合

| 对比维度 | 透明式组合 | 安全式组合 |
|---------|-----------|-----------|
| **add/remove 定义位置** | Component 接口中定义 | Composite 类中定义 |
| **Leaf 调用 add()** | 抛出异常或不作为 | 编译期不存在该方法 |
| **优点** | 客户端完全无需区分 Leaf/Composite | 类型安全，不会误调用 |
| **缺点** | Leaf 有不合理的方法 | 客户端需要做类型判断 |
| **本实现采用** | — | ✅ 安全式组合 |

本实现选择**安全式组合**：`add()` / `remove()` 仅在 `Directory` 中定义。`File` 没有这些方法，避免误用。

```python
# 安全式组合 —— 客户端代码既安全又清晰
d = Directory("docs")
d.add(File("a.txt", 100))  # ✅ 只能往 Directory 添加子节点

f = File("b.txt", 200)
# f.add(...)  # ❌ AttributeError，编译期安全
```

### 5.2 递归组合（核心）

`Directory.get_size()` 利用多态实现递归：

```python
def get_size(self) -> int:
    # 无需判断 child 是 File 还是 Directory
    # 多态会自动调用正确的 get_size()
    return sum(child.get_size() for child in self._children)
```

### 5.3 display() 树形输出

通过递归传递缩进字符串 `indent`，实现可视化树形结构：

```
📁 root/                    ← indent = ""
│   ├── 📁 src/             ← indent = "│   "
│   │   ├── main.py         ← indent = "│   │   "
│   │   └── utils.py
│   └── README.md
```

---

## 六、优点与缺点

### 优点

| 优点 | 说明 |
|------|------|
| **统一接口** | 客户端无需区分叶子和组合，简化调用代码 |
| **易于扩展** | 新增节点类型只需实现 Component 接口，无需修改现有代码（开闭原则） |
| **递归结构天然匹配** | 树形递归问题用递归代码表达，逻辑简洁直观 |
| **符合单一职责** | 叶子负责自身逻辑，组合负责管理子节点和委托调用 |

### 缺点

| 缺点 | 说明 |
|------|------|
| **类型限制弱化** | 统一接口使得无法在编译期限制某些组合（如"目录下不能放目录"这类约束需要运行时检查） |
| **设计复杂度增加** | 简单场景下引入抽象层显得过度设计 |
| **遍历效率** | 深层递归可能导致栈溢出（Python 默认递归限制约 1000 层） |

---

## 七、Python 生态中的组合模式

### 7.1 `os.walk()` —— 文件系统遍历

Python 标准库 `os.walk()` 本身就是组合模式的一种体现：

```python
import os

for root, dirs, files in os.walk("/path/to/project"):
    # root: 当前目录（Composite）
    # dirs: 子目录列表（Composite）
    # files: 文件列表（Leaf）
    for f in files:
        full_path = os.path.join(root, f)
        size = os.path.getsize(full_path)  # 统一的方式获取属性
```

### 7.2 Django 模板节点树

Django 模板引擎将模板解析为节点树，每个节点（`TextNode`、`VariableNode`、`ForNode` 等）都继承自 `Node`，统一实现 `render()` 方法：

```python
# Django 模板引擎内部（简化示意）
class Node:
    def render(self, context):
        raise NotImplementedError

class TextNode(Node):
    def render(self, context):
        return self.text

class ForNode(Node):
    def __init__(self, loop_var, sequence, children):
        self.children = children  # 子节点列表（组合）

    def render(self, context):
        result = []
        for item in sequence:
            for child in self.children:
                result.append(child.render(context))
        return "".join(result)
```

### 7.3 HTML DOM 树

浏览器和 HTML 解析库（如 `beautifulsoup4`）中的 DOM 树是最经典的组合模式应用：

```python
from bs4 import BeautifulSoup

html = """
<html>
  <body>
    <div class="container">
      <p>Hello</p>
      <span>World</span>
    </div>
  </body>
</html>
"""

soup = BeautifulSoup(html, "html.parser")

# 统一操作：所有节点都有 .children / .text / .find_all() 等方法
for child in soup.body.children:
    print(child.name, child.text)  # 无需区分元素节点和文本节点
```

### 7.4 其他典型应用

| 库/框架 | 组合模式应用 |
|---------|-------------|
| **AST 模块** | Python `ast` 模块将源码解析为 AST 节点树，每个节点类型都实现统一的 `ast.NodeVisitor` 遍历接口 |
| **lxml / xml.etree** | XML 元素树的 `Element` 既是节点也是容器，`iter()` 统一遍历 |
| **Tkinter / PyQt** | GUI 组件以容器-组件树形式组织，`parent.children` + 统一 `show()/hide()` 接口 |
| **SQLAlchemy** | 查询表达式树（`Query` → `BinaryExpression` → `Column`），均实现统一的编译接口 |
| **pathlib** | `Path` 对象的方法（如 `glob`、`rglob`）将文件系统抽象为统一的操作接口 |

---

## 八、运行测试

```bash
cd /Users/katoumori/code/Learn_py/python_structure/structural/composite
pytest test_composite.py -v
```

预期输出：

```
test_composite.py::TestFile::test_single_file_size PASSED
test_composite.py::TestFile::test_single_file_display PASSED
test_composite.py::TestFile::test_file_zero_size PASSED
test_composite.py::TestDirectory::test_directory_with_files PASSED
test_composite.py::TestDirectory::test_nested_directory_size PASSED
test_composite.py::TestDirectory::test_empty_directory PASSED
test_composite.py::TestDirectory::test_add_child PASSED
test_composite.py::TestDirectory::test_remove_child PASSED
test_composite.py::TestDirectory::test_remove_nonexistent_child PASSED
test_composite.py::TestDirectory::test_display_output_format PASSED
test_composite.py::TestDirectory::test_display_has_tree_structure PASSED
test_composite.py::TestDirectory::test_deeply_nested_directory PASSED
test_composite.py::TestDirectory::test_polymorphism PASSED
test_composite.py::TestDirectory::test_children_independent PASSED
```

---

## 九、相关设计模式

| 模式 | 关系 |
|------|------|
| **装饰器模式** | 装饰器是只有一个子节点的特殊组合模式，用于动态添加职责 |
| **迭代器模式** | 组合模式常用迭代器来遍历树结构（DFS/BFS） |
| **访问者模式** | 将操作从节点类中分离，避免在每个节点类中重复实现类似逻辑 |
| **责任链模式** | 组合树中的请求可以从子节点向上传递到父节点 |
| **享元模式** | 共享大量叶子节点的共同状态，减少内存消耗 |
