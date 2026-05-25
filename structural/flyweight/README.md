# 享元模式（Flyweight Pattern）

## 目录

- [问题背景](#问题背景)
- [适用场景](#适用场景)
- [结构图](#结构图)
- [实现细节](#实现细节)
- [代码示例](#代码示例)
- [运行测试](#运行测试)
- [优点与缺点](#优点与缺点)
- [Python 生态中的享元思想](#python-生态中的享元思想)

---

## 问题背景

在软件开发中，当系统需要创建**大量相似对象**时，每个对象都独立持有自身状态会导致严重的内存浪费。例如：

- 一个文字编辑器需要渲染上万个字符，每个字符都有字体、字号、颜色等属性。如果每个字符对象都独立存储这些数据，内存占用将极为惊人。
- 一个游戏场景中可能有成百上千棵树、粒子或敌人，它们的类型属性（纹理、模型、行为逻辑）是大量重复的。
- 地图应用中的图标，同类型的图标本质上是一样的，只是放置在不同的坐标位置。

**享元模式的核心思想**：将对象的状态分为两类——

| 状态类型 | 英文术语 | 含义 | 存储位置 |
|---------|----------|------|---------|
| 内部状态 | Intrinsic State | 不随上下文变化的、可共享的属性 | 享元对象（Flyweight） |
| 外部状态 | Extrinsic State | 随上下文变化的、不可共享的属性 | 由客户端持有并在调用时传入 |

通过**共享内部状态**，成千上万个对象可以复用同一份不变的数据，大幅减少内存占用。

---

## 适用场景

| 场景 | 说明 |
|------|------|
| 文字编辑器 | 字符对象的字体、字号、颜色作为享元共享；每个字符只需存储位置 |
| 游戏中的粒子/树木 | 同类型粒子共享纹理和物理属性；每颗粒子仅持有坐标、速度向量 |
| 地图图标 | 同类型 POI 图标共享图片资源；每个图标只需存储经纬度 |
| 数据库连接池 | 连接对象作为享元复用；每次请求只需传入 SQL 和参数 |
| GUI 组件 | 按钮样式作为享元共享；每个按钮实例持有位置和文本 |
| 缓存系统 | 相同 key 的计算结果只计算一次，后续复用 |

---

## 结构图

```mermaid
classDiagram
    class Flyweight {
        <<interface>>
        +operation(extrinsicState)
    }

    class TreeType {
        -name: str
        -color: str
        -texture: str
        +render(x, y)
    }

    class TreeFactory {
        -tree_types: Dict
        +get_tree_type(name, color, texture): TreeType
    }

    class Tree {
        -x: int
        -y: int
        -tree_type: TreeType
        +render()
    }

    class Forest {
        -trees: List~Tree~
        -factory: TreeFactory
        +plant_tree(x, y, name, color, texture)
        +render()
    }

    Flyweight <|.. TreeType : 实现
    TreeFactory --> TreeType : 创建并缓存
    Tree --> TreeType : 引用享元
    Forest --> Tree : 管理集合
    Forest --> TreeFactory : 使用

    note for TreeFactory "维护享元池（缓存字典）\n通过 key 查找或创建 TreeType\n确保相同 key 返回同一实例"
    note for TreeType "内部状态（Intrinsic）：\n  name, color, texture\n这些值不随树的位置改变"
    note for Tree "外部状态（Extrinsic）：\n  x, y 坐标\n通过引用享元实现渲染"
```

### 对象复用示意

```
┌─────────────────────────────────────┐
│          TreeFactory 缓存池          │
│                                     │
│  ("橡树","深绿","粗糙") ──► TreeType A │
│  ("松树","浅绿","光滑") ──► TreeType B │
│  ("桦树","白","光滑")   ──► TreeType C │
└──────────┬──────────────────────────┘
           │ 共享引用
           ▼
┌─────────────────────────────────────────┐
│             Forest (森林)                │
│                                         │
│  Tree(0,0)   ──► TreeType A            │
│  Tree(1,0)   ──► TreeType A   ← 复用!  │
│  Tree(2,0)   ──► TreeType B            │
│  Tree(3,0)   ──► TreeType B   ← 复用!  │
│  Tree(4,0)   ──► TreeType C            │
│  ... (更多树) ...                       │
└─────────────────────────────────────────┘
```

---

## 实现细节

### 1. 内部状态（Intrinsic State）vs 外部状态（Extrinsic State）的分离

这是享元模式最关键的步骤。以本示例的森林渲染系统为例：

**内部状态（可共享）**——放在 `TreeType` 中：
- `name`：树种名称（橡树、松树、桦树……）
- `color`：树叶颜色（深绿、浅绿、红……）
- `texture`：树皮纹理（粗糙、光滑……）

这些属性对于同一种树而言完全相同，不会因为树的位置而改变，因此可以被所有同种树共享。

**外部状态（不可共享）**——放在 `Tree` 中：
- `x`：水平坐标
- `y`：垂直坐标

每棵树的位置都是唯一的，不能被共享，因此由上下文对象 `Tree` 自行持有。

### 2. 享元工厂（Flyweight Factory）的缓存机制

```python
class TreeFactory:
    def __init__(self):
        self._tree_types: Dict[tuple, TreeType] = {}  # 享元池

    def get_tree_type(self, name, color, texture):
        key = (name, color, texture)
        if key not in self._tree_types:
            self._tree_types[key] = TreeType(name, color, texture)  # 首次创建
        return self._tree_types[key]  # 返回已有实例（复用）
```

核心逻辑：
1. 客户端请求一个 `(name, color, texture)` 组合
2. 工厂检查缓存字典中是否已存在该组合对应的实例
3. 若存在 → 直接返回已有实例（**共享**）
4. 若不存在 → 创建一个新实例，存入缓存，返回

### 3. 不可变性保证线程安全

`TreeType` 使用 `@dataclass(frozen=True)`，保证实例不可变。这样多个 `Tree` 对象可以安全地共享同一个 `TreeType`，不用担心某个 `Tree` 意外修改了共享状态。

### 4. 内存对比：有享元 vs 无享元

| 对比维度 | 无享元 (HeavyTree) | 有享元 (Tree + TreeType) |
|---------|-------------------|-------------------------|
| 对象数量 (N棵树, K种类型) | N | N + K |
| 每个对象属性数 | 5 | Tree: 3, TreeType: 3 |
| 总属性字段数 | 5N | 3N + 3K |
| 1000棵树, 3种类型 | 5000 字段 | 3009 字段 (节省 ~40%) |

---

## 代码示例

```python
from flyweight import Forest, TreeFactory, TreeType

# 创建享元工厂
factory = TreeFactory()

# 获取树种 —— 相同参数返回同一实例
oak_1 = factory.get_tree_type("橡树", "深绿", "粗糙")
oak_2 = factory.get_tree_type("橡树", "深绿", "粗糙")
print(oak_1 is oak_2)  # True —— 同一对象！

# 创建森林
forest = Forest()
forest.plant_tree(0, 0, "橡树", "深绿", "粗糙")
forest.plant_tree(10, 20, "橡树", "深绿", "粗糙")  # 复用 same TreeType
forest.plant_tree(30, 40, "松树", "浅绿", "光滑")

# 渲染
for line in forest.render():
    print(line)

# 查看复用统计
print(forest.statistics())
# 输出：
# 森林中树的总数:         3
# 唯一 TreeType 数量:     2
# TreeType 创建次数:      2
# 避免了重复创建:          1
```

---

## 运行测试

```bash
# 运行演示
python flyweight.py

# 运行所有测试
pytest test_flyweight.py -v

# 运行特定测试类
pytest test_flyweight.py::TestTreeFactory -v
pytest test_flyweight.py::TestMemoryComparison -v
```

---

## 优点与缺点

### 优点

| 优点 | 说明 |
|------|------|
| **大幅节省内存** | 通过共享内部状态，避免了成千上万份重复数据的存储 |
| **减少对象创建开销** | 享元对象被缓存复用，减少了构造和 GC 的开销 |
| **分离关注点** | 将"可共享"与"不可共享"的状态明确分离，代码结构更清晰 |
| **便于集中管理** | 享元工厂成为所有共享对象的唯一入口，便于统一配置和监控 |

### 缺点

| 缺点 | 说明 |
|------|------|
| **增加代码复杂度** | 需要额外引入工厂类、分离状态，简单的场景可能过度设计 |
| **运行时查找开销** | 每次获取享元都需要通过工厂查找缓存（通常可忽略） |
| **不可变性要求** | 共享对象必须不可变或至少线程安全，增加了设计约束 |
| **外部状态的管理负担** | 外部状态需要由客户端自行管理，调用时需要传入更多参数 |
| **不适用于状态高度个性化的场景** | 如果大部分属性都是每对象独有的，享元模式效果甚微 |

---

## Python 生态中的享元思想

Python 标准库和常见框架中大量运用了享元思想，以下是一些典型例子：

### 1. 小整数和短字符串的 Interning

Python 解释器会自动缓存小整数（-5 ~ 256）和某些短字符串：

```python
a = 256
b = 256
print(a is b)  # True —— 小整数被 intern，共享同一对象

x = 257
y = 257
print(x is y)  # True 或 False —— 大整数不一定被 intern（取决于实现）

# 字符串 intern
s1 = "hello"
s2 = "hello"
print(s1 is s2)  # True —— 编译期相同的字符串字面量共享

# 显式 intern
import sys
s3 = sys.intern("a long string that is dynamically created")
s4 = sys.intern("a long string that is dynamically created")
print(s3 is s4)  # True
```

### 2. `functools.lru_cache` 装饰器

`lru_cache` 缓存函数调用结果，对相同参数返回缓存值而非重新计算——本质上是对计算结果的享元复用：

```python
from functools import lru_cache

@lru_cache(maxsize=128)
def expensive_computation(x, y):
    # 模拟耗时计算
    return x ** y

# 相同参数不会重复计算，直接返回缓存结果
result1 = expensive_computation(2, 100)  # 首次计算
result2 = expensive_computation(2, 100)  # 命中缓存，直接返回
```

### 3. SQLAlchemy 的 Identity Map

SQLAlchemy ORM 的 `Session` 内部维护了一个 Identity Map（身份映射表）：

```python
# 同一个 Session 内，查询相同主键的记录返回同一个 Python 对象
user1 = session.query(User).get(1)  # 从数据库加载，创建对象
user2 = session.query(User).get(1)  # 命中 Identity Map，返回同一对象
print(user1 is user2)  # True
```

这确保了同一数据库行在同一会话中只对应一个 Python 实例，避免了数据不一致和内存浪费。

### 4. `logging` 模块的 Handler / Formatter 共享

在 Python 的 `logging` 模块中，多个 Logger 可以共享同一个 Handler 和 Formatter 实例：

```python
import logging

# 创建共享的 Handler 和 Formatter（享元）
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
handler = logging.StreamHandler()
handler.setFormatter(formatter)

# 多个 Logger 共享同一个 Handler/Formatter
logger_a = logging.getLogger("module_a")
logger_b = logging.getLogger("module_b")
logger_a.addHandler(handler)  # 共享
logger_b.addHandler(handler)  # 共享
```

### 5. `enum` 枚举

Python 的 `Enum` 确保每个枚举值在全局只有唯一实例：

```python
from enum import Enum

class Color(Enum):
    RED = 1
    GREEN = 2
    BLUE = 3

a = Color.RED
b = Color.RED
print(a is b)  # True —— 枚举值全局唯一
```

### 6. Django 的 `Model._meta` /模板常量

Django 中每个 Model 类的 `_meta` 属性在所有实例间共享，包含了字段定义、表名等不变的元信息。

### 总结

享元模式的本质是"**当多个对象共享相同的不可变数据时，让它们引用同一份数据而非各自持有副本**"。这一思想在 Python 生态中无处不在——从语言级别的 interning，到标准库的缓存装饰器，再到 ORM 的身份映射——都体现了这一核心理念。
