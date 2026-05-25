# 访问者模式 (Visitor Pattern)

## 一、模式概述

**访问者模式**是一种行为型设计模式，它将算法与其所操作的对象结构分离开来，允许你在不修改现有元素类的情况下，向对象结构中添加新的操作。

**核心思想**：将"操作"从"被操作的元素"中抽离出来，封装到独立的"访问者"对象中。通过**双重分派 (Double Dispatch)** 机制，在运行时根据元素类型和访问者类型动态选择正确的行为。

```
┌─────────────────────┐       ┌──────────────────────┐
│  添加新操作（Visitor）│       │  添加新元素（Element）  │
├─────────────────────┤       ├──────────────────────┤
│  容易扩展 ✅         │       │  难以扩展 ❌           │
│  只需新增 Visitor 子类│       │  需要修改所有 Visitor  │
└─────────────────────┘       └──────────────────────┘
```

访问者模式天然适合「元素结构稳定、操作频繁变化」的场景。

## 二、问题背景

在软件开发中，经常遇到以下场景：

- **编译器 AST 遍历**：语法树（AST）节点类型相对固定（IfStatement、ForLoop、Assignment…），但需要在其上执行各种操作（类型检查、常量折叠、代码生成、lint 检查）。直接在节点类中添加方法会导致节点类膨胀，而且新增一个检查就需要修改所有节点类。
- **文档导出**：将同一份数据（报表、图表、图形）导出为不同格式（PDF、HTML、XML、Markdown）。数据模型不变，但导出格式不断新增。
- **报表生成**：对数据集执行多种统计操作（求和、均值、方差、排行），数据集结构不变，统计手段可以灵活扩展。
- **几何图形处理**：图形类型相对固定（圆、矩形、三角形），但操作多样（面积、周长、光栅化、碰撞检测、SVG 导出）。

在这些场景中，如果直接在元素类（Element）上添加方法，将违反**开闭原则 (OCP)**：每次新增操作，都需要修改所有元素类。

访问者模式通过双重分派，实现了「操作的扩展」与「元素结构的稳定」之间的解耦。

## 三、适用场景

| 场景 | 说明 |
|------|------|
| **编译器前端/后端** | AST 节点固定，但语义分析、类型推断、优化遍、中间代码生成等操作持续演进 |
| **文档格式导出** | 同一份数据模型，导出为 PDF、HTML、XML、JSON、Markdown 等多种格式 |
| **数据报表统计** | 对数据集的多种分析操作（总和、均值、方差、分布），数据 schema 稳定 |
| **UI 渲染引擎** | 控件类型（Button、TextBox、Label）固定，但渲染器（Windows、macOS、Web）各异 |
| **几何/图形处理** | 形状类型稳定，操作持续增加（面积、周长、碰撞检测、序列化） |
| **代码格式化/美化** | 对不同 AST 节点应用不同格式化规则 |
| **权限检查/审计** | 对不同资源类型（文件、目录、API）应用统一的权限检查或审计日志逻辑 |

## 四、双重分派时序图

```mermaid
sequenceDiagram
    participant Client as 客户端 (Client)
    participant Shape as 元素 (Circle)
    participant Visitor as 访问者 (AreaCalculator)

    Note over Client,Visitor: 双重分派的核心流程

    Client->>Shape: circle.accept(area_calc)
    Note over Shape: 第 1 次分派：<br/>Python 根据 self 的实际类型<br/>调用 Circle.accept()

    Shape->>Visitor: area_calc.visit_circle(self)
    Note over Visitor: 第 2 次分派：<br/>根据 visitor 类型<br/>调用 AreaCalculator.visit_circle()

    Visitor-->>Shape: 返回计算结果
    Shape-->>Client: 返回计算结果

    Note over Client,Visitor: 如果换成 rectangle.accept(area_calc)

    Client->>Shape: rectangle.accept(area_calc)
    Note over Shape: 第 1 次分派：<br/>Rectangle.accept()

    Shape->>Visitor: area_calc.visit_rectangle(self)
    Note over Visitor: 第 2 次分派：<br/>AreaCalculator.visit_rectangle()

    Visitor-->>Shape: 返回计算结果
    Shape-->>Client: 返回计算结果
```

**为什么称"双重"分派？**

普通方法调用（单分派）只根据一个对象（self）的类型决定调用哪个方法。访问者模式中：

1. **第 1 次分派**：根据 `element` 的实际类型（Circle / Rectangle / Triangle），调用对应的 `accept()` 方法
2. **第 2 次分派**：在 `accept()` 内部，根据 `visitor` 的实际类型（AreaCalculator / PerimeterCalculator），调用对应的 `visit_xxx()` 方法

这就像调用 `f(element, visitor)`，实际行为同时取决于两个参数的类型。

## 五、类图结构

```mermaid
classDiagram
    class Shape {
        <<abstract>>
        +accept(visitor: ShapeVisitor)
    }

    class Circle {
        +radius: float
        +accept(visitor: ShapeVisitor)
    }

    class Rectangle {
        +width: float
        +height: float
        +accept(visitor: ShapeVisitor)
    }

    class Triangle {
        +base: float
        +height: float
        +accept(visitor: ShapeVisitor)
    }

    class ShapeVisitor {
        <<abstract>>
        +visit_circle(circle: Circle)
        +visit_rectangle(rectangle: Rectangle)
        +visit_triangle(triangle: Triangle)
    }

    class AreaCalculator {
        +visit_circle(circle: Circle)
        +visit_rectangle(rectangle: Rectangle)
        +visit_triangle(triangle: Triangle)
    }

    class PerimeterCalculator {
        +visit_circle(circle: Circle)
        +visit_rectangle(rectangle: Rectangle)
        +visit_triangle(triangle: Triangle)
    }

    class XMLExportVisitor {
        +visit_circle(circle: Circle)
        +visit_rectangle(rectangle: Rectangle)
        +visit_triangle(triangle: Triangle)
    }

    class ShapeCounter {
        +circle_count: int
        +rectangle_count: int
        +triangle_count: int
        +total: int
        +visit_circle(circle: Circle)
        +visit_rectangle(rectangle: Rectangle)
        +visit_triangle(triangle: Triangle)
    }

    Shape <|-- Circle
    Shape <|-- Rectangle
    Shape <|-- Triangle

    ShapeVisitor <|-- AreaCalculator
    ShapeVisitor <|-- PerimeterCalculator
    ShapeVisitor <|-- XMLExportVisitor
    ShapeVisitor <|-- ShapeCounter

    Shape --> ShapeVisitor : accept(visitor)
```

## 六、实现细节

### 6.1 双重分派原理

访问者模式的核心在于 `accept()` 和 `visit_xxx()` 的相互调用。以计算圆面积为例：

```python
# 第 1 次分派：Python 根据 circle 的类型，调用 Circle.accept()
def accept(self, visitor):
    # 第 2 次分派：在 Circle 内部，明确调用 visitor.visit_circle()
    # 注意：这里 self 的类型对 Python 来说是确定的（Circle）
    return visitor.visit_circle(self)
```

逐步追踪完整调用链：

```
Client 调用: circle.accept(area_calc)

  → Python 分派到 Circle.accept(area_calc)     [第 1 次分派]
  → Circle.accept 调用 area_calc.visit_circle(self)  [第 2 次分派]
  → AreaCalculator.visit_circle 执行圆面积计算
  → 返回 π × r²
```

如果没有访问者模式，你可能会这样写：

```python
# ❌ 反模式：用 isinstance 判断类型 —— 每新增形状都要修改这里
def calculate_area(shape):
    if isinstance(shape, Circle):
        return math.pi * shape.radius ** 2
    elif isinstance(shape, Rectangle):
        return shape.width * shape.height
    elif isinstance(shape, Triangle):
        return 0.5 * shape.base * shape.height
    else:
        raise TypeError("未知形状")
```

访问者模式用 OOP 多态替代了 `isinstance` 检查，让编译器帮你做类型分发。

### 6.2 三种实现方案对比

本实现提供了三种方案，从经典到 Pythonic，各有适用场景：

| 方案 | 代码行数 | 类型安全 | 状态携带 | 动态扩展 | 适用场景 |
|------|----------|----------|----------|----------|----------|
| **经典 OOP 双重分派** | 多 | 强（ABC + 类型注解） | 容易（实例属性） | 需新增 Visitor 子类 | 大型项目、需严格类型约束 |
| **singledispatch** | 中 | 中（无抽象约束） | 需闭包或类包装 | register 注册新类型 | 中型项目、简单操作 |
| **dict dispatch** | 少 | 弱（运行时错误） | 容易（类属性） | 运行时注册/注销 | 小型项目、快速原型 |

**方案一：经典 OOP 双重分派**

```python
# 优点：类型安全、可携带状态、IDE 支持完善
class AreaCalculator(ShapeVisitor):
    def visit_circle(self, circle): ...
    def visit_rectangle(self, rectangle): ...
    def visit_triangle(self, triangle): ...

area = circle.accept(AreaCalculator())
```

**方案二：functools.singledispatch**

```python
# 优点：代码量少、无需 Visitor 基类、函数式风格
@singledispatch
def compute_area(shape):
    raise NotImplementedError

@compute_area.register(Circle)
def _(shape): return math.pi * shape.radius ** 2

@compute_area.register(Rectangle)
def _(shape): return shape.width * shape.height

# 调用
area = compute_area(circle)
```

**方案三：dict dispatch**

```python
# 优点：极简、运行时灵活注册、Pythonic
handlers = {
    Circle: lambda c: math.pi * c.radius ** 2,
    Rectangle: lambda r: r.width * r.height,
    Triangle: lambda t: 0.5 * t.base * t.height,
}
area = handlers[type(circle)](circle)
```

### 6.3 accept() 返回值的灵活性

`accept(visitor)` 可以返回任意类型，这让访问者模式极其灵活：

- **计算类访问者**：返回 `float` 或 `int`（面积、周长）
- **导出类访问者**：返回 `str`（XML、JSON、Markdown）
- **统计类访问者**：可以无返回值，通过访问者的内部状态记录结果
- **变换类访问者**：返回新的元素对象（缩放、旋转后的形状）

### 6.4 状态携带

访问者作为对象，天然支持携带状态：

```python
class ShapeCounter(ShapeVisitor):
    def __init__(self):
        self.circle_count = 0
        self.rectangle_count = 0
        self.triangle_count = 0

    def visit_circle(self, circle):
        self.circle_count += 1  # 累加状态

# 遍历多个元素后，visitor 内部累积了统计信息
counter = ShapeCounter()
for shape in shapes:
    shape.accept(counter)
print(counter.total)  # 访问累积的状态
```

这种模式在遍历复杂对象结构（如 AST）时特别有用：访问者在遍历过程中可以累积上下文信息。

## 七、优缺点

### 优点

| 优点 | 说明 |
|------|------|
| **开闭原则** | 新增操作只需添加新的 Visitor 子类，无需修改任何元素类 |
| **单一职责** | 每个 Visitor 专注于一种操作逻辑，元素只负责数据存储和 `accept()` |
| **操作集中化** | 同一操作的所有变体（不同元素）集中在同一个 Visitor 类中，便于理解和维护 |
| **状态累积** | Visitor 可以在遍历过程中累积状态（如统计信息、上下文），无需传递额外参数 |
| **类型安全** | 编译时（IDE）即可检查是否正确实现了所有 `visit_xxx()` 方法 |

### 缺点

| 缺点 | 说明 |
|------|------|
| **元素结构难以扩展** | 新增元素类型（如 Pentagram）需要修改所有 Visitor 的实现，这是访问者模式最大的权衡 |
| **打破封装** | Visitor 需要访问元素的内部状态才能工作，可能需要暴露元素的私有属性 |
| **类数量膨胀** | 每新增一种操作就要新增一个 Visitor 类，增加代码量（但 singledispatch / dict dispatch 可以缓解） |
| **双重分派的复杂性** | 初次理解双重分派概念有学习成本 |
| **循环依赖风险** | 元素和访问者之间可能产生复杂的依赖关系 |

### 选型决策：何时使用访问者模式？

```
是否需要频繁添加新操作？ ──否──→ 不需要访问者模式
        │
       是
        │
元素类型是否稳定不变？  ──否──→ 不适合（元素扩展代价高）
        │
       是
        │
操作是否可简单提取为函数？ ──是──→ 用 singledispatch / dict dispatch
        │
       否
        │
操作是否需要携带状态或复杂逻辑？ ──是──→ 使用经典双重分派访问者模式
```

## 八、Python 生态中的访问者模式

Python 生态中，访问者模式思想被广泛应用：

### 8.1 `ast.NodeVisitor` — 标准库 AST 遍历器

Python 标准库 `ast` 模块提供了 `NodeVisitor` 类，是访问者模式的教科书级应用：

```python
import ast

class FunctionNameCollector(ast.NodeVisitor):
    """收集所有函数定义的名称"""

    def __init__(self):
        self.function_names = []

    def visit_FunctionDef(self, node):
        """访问函数定义节点"""
        self.function_names.append(node.name)
        # 必须调用 generic_visit 才能继续遍历子节点
        self.generic_visit(node)

# 使用
tree = ast.parse("""
def foo():
    pass
def bar():
    pass
""")
collector = FunctionNameCollector()
collector.visit(tree)  # 遍历整棵 AST
print(collector.function_names)  # ['foo', 'bar']
```

`ast.NodeVisitor` 内置了自动遍历子节点的逻辑（`generic_visit`），开发者只需重写感兴趣的 `visit_XXX` 方法。

> 🔗 源码位置：`/Lib/ast.py` 中的 `NodeVisitor` 和 `NodeTransformer` 类

### 8.2 `mypy` 类型检查器

mypy 是 Python 最流行的静态类型检查器，其核心就是遍历类型化 AST 并应用各种检查：

```python
# mypy 内部架构简化示意
# 对每种语句/表达式类型，都有对应的 visit 方法
class TypeChecker:
    def visit_assignment_stmt(self, stmt):
        # 类型检查赋值语句
        ...

    def visit_call_expr(self, expr):
        # 类型检查函数调用
        ...

    def visit_return_stmt(self, stmt):
        # 类型检查返回语句
        ...

    def visit_if_stmt(self, stmt):
        # 类型检查 if 语句
        ...
```

mypy 的 AST 节点类型多达数十种，每种检查（类型推断、可达性分析、模式匹配）都使用访问者模式实现。

### 8.3 `BeautifulSoup` HTML 解析

BeautifulSoup 内部使用访问者模式遍历 HTML/XML DOM 树：

```python
from bs4 import BeautifulSoup

soup = BeautifulSoup(html, 'html.parser')

# BeautifulSoup 内部遍历 DOM 树时，
# 对每个元素类型（Tag, NavigableString, Comment）有不同的处理逻辑
for element in soup.descendants:
    if element.name == 'a':
        # 处理链接
        pass
    elif isinstance(element, str):
        # 处理文本节点
        pass
```

虽然 BeautifulSoup 没有显式命名 Visitor，但其对 DOM 节点类型的分发本质上是访问者模式的思想。

### 8.4 `pytest` 测试框架 — fixtures 和收集器

pytest 的测试收集（test collection）和执行（test execution）使用了访问者模式思想：

```python
# pytest 收集阶段：遍历目录树，对每个文件/类/函数应用不同的收集逻辑
class PyCollector:
    def collect_module(self, path):
        # 收集模块中的测试
        ...

    def collect_class(self, cls):
        # 收集类中的测试方法
        ...

    def collect_function(self, func):
        # 收集测试函数
        ...
```

pytest 的 fixtures 系统也可以看作访问者模式的变体：不同 fixtures 可以对同一个测试函数施加不同的副作用。

### 8.5 `SQLAlchemy` ORM — `sqlalchemy.sql.visitors`

SQLAlchemy 的 SQL 表达式树内部使用了显式的访问者模式：

```python
from sqlalchemy.sql import visitors

class ClauseCompiler(visitors.ClauseVisitor):
    """将 SQL 表达式树编译为 SQL 字符串"""

    def visit_binary(self, binary):
        # 编译二元表达式（如 a = b）
        ...

    def visit_column(self, column):
        # 编译列引用
        ...

    def visit_select(self, select):
        # 编译 SELECT 语句
        ...
```

SQLAlchemy 的 `ClauseElement` 有 **60+ 种**子类型（Column、Table、Select、Join…），每种都需要不同的 SQL 生成逻辑。没有访问者模式，代码将难以维护。

### 8.6 `Django` — 模板引擎和 Model API

Django 模板引擎遍历模板节点树，应用渲染操作：

```python
# Django 模板节点类型：TextNode, VariableNode, BlockNode, TagNode...
# 每种节点都需要渲染为 HTML 字符串
class TemplateRenderer:
    def render_text_node(self, node):
        return node.content

    def render_variable_node(self, node):
        return str(node.resolve(context))

    def render_block_node(self, node):
        return node.render(context)
```

Django ORM 的查询编译器也是经典的应用：将 `Q` 对象树（AND、OR、NOT 组合）编译为 SQL WHERE 子句。

## 九、运行测试

```bash
# 运行 demo
cd behavioral/visitor
python visitor.py

# 运行所有测试
pytest test_visitor.py -v

# 运行测试并显示 print 输出
pytest test_visitor.py -v -s

# 运行特定测试类
pytest test_visitor.py::TestDoubleDispatch -v -s
pytest test_visitor.py::TestOpenClosedPrinciple -v -s
pytest test_visitor.py::TestIntegration -v -s

# 三个替代方案分别测试
pytest test_visitor.py::TestSingledispatchAlternative -v
pytest test_visitor.py::TestDictDispatchAlternative -v
```

## 十、扩展方向

以下是可以基于当前实现进一步扩展的方向：

- **通用化元素结构**：将 Shape/ShapeVisitor 升级为更通用的 Element/Visitor 接口，支持任意元素类型
- **组合访问者**：实现一个 `CompositeVisitor`，将多个访问者组合在一起，一次遍历触发多个操作
- **带上下文的访问者**：给 `accept()` 增加上下文参数，支持在遍历中传递状态
- **可中断的遍历控制**：让 visit 方法返回一个控制信号（CONTINUE / SKIP / ABORT），实现灵活遍历
- **基于 `__init_subclass__` 的自动注册**：利用 Python 3.6+ 的 `__init_subclass__` 钩子，自动发现并注册新的 Visitor 子类
- **异步访问者**：支持 `async def visit_xxx()` 方法，适配异步 I/O 密集的操作（如远程数据校验）
- **递归遍历工具**：为复合元素结构（如文件夹-文件树）实现默认的递归遍历基类，类似 `ast.NodeVisitor.generic_visit()`
