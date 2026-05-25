# 原型模式（Prototype Pattern）

## 1. 概述

**原型模式** 是一种创建型设计模式，它通过复制（克隆）已有对象来创建新对象，而不是通过 `new` 或构造函数来实例化。

> 用原型实例指定创建对象的种类，并通过拷贝这些原型来创建新的对象。

## 2. 问题背景：避免重复初始化开销

在某些场景下，直接通过构造函数创建对象的代价非常高：

- 对象初始化需要读取配置文件、解析大量数据
- 需要执行数据库查询或网络请求来填充属性
- 需要复杂的计算过程来确定初始状态
- 需要创建大量相似对象，每个对象仅与原型有微小差异

此时，如果已经有一个配置好的"理想状态"对象，直接复制它、再对副本做少量修改，远比从头创建高效得多。

### 典型例子

```python
# ❌ 每次创建都需要查询数据库、解析配置
rect1 = Rectangle.from_database("config_id=42")  # 耗时 500ms
rect2 = Rectangle.from_database("config_id=42")  # 又耗时 500ms

# ✅ 先查一次，后续用原型克隆
prototype = Rectangle.from_database("config_id=42")  # 一次性 500ms
rect1 = prototype.clone()   # 仅需 ≈0.1ms
rect2 = prototype.clone()   # 仅需 ≈0.1ms
```

## 3. 适用场景

| 场景 | 说明 |
|------|------|
| **对象创建成本高** | 初始化涉及大量 I/O、计算或网络请求 |
| **需要大量相似对象** | 如游戏中大量敌人/子弹，CAD 中大量图形元素 |
| **需要保持对象"快照"** | 创建当前状态的副本供回滚或比较 |
| **避免构造函数的约束** | 一些框架要求通过克隆而非 new 创建对象 |
| **动态配置系统** | 用户在运行时自定义了一个模板，需要复制出多份 |

## 4. 类图

```mermaid
classDiagram
    class Prototype {
        <<abstract>>
        +clone() Prototype
    }

    class Rectangle {
        +color: str
        +position: Tuple
        +width: float
        +height: float
        +tags: list
        +clone() Rectangle
        +deep_clone() Rectangle
    }

    class Circle {
        +color: str
        +center: Tuple
        +radius: float
        +style: dict
        +clone() Circle
        +deep_clone() Circle
    }

    class PrototypeRegistry {
        -_prototypes: Dict
        +register(key, prototype) None
        +unregister(key) None
        +clone(key) Prototype
        +deep_clone(key) Prototype
        +get(key) Prototype
        +list_keys() list
    }

    Prototype <|-- Rectangle
    Prototype <|-- Circle
    PrototypeRegistry o-- Prototype : 管理
```

## 5. 实现细节

### 5.1 浅拷贝 vs 深拷贝

这是原型模式最核心的决策点。

| 特性 | 浅拷贝（shallow copy） | 深拷贝（deep copy） |
|------|------------------------|---------------------|
| Python API | `copy.copy(obj)` | `copy.deepcopy(obj)` |
| 顶层属性 | 独立副本 | 独立副本 |
| 嵌套可变对象 | **共享引用** ⚠️ | **递归复制** ✅ |
| 性能 | 快 | 慢（递归开销） |
| 内存占用 | 低 | 高 |
| 副作用风险 | 有（修改嵌套对象会互相影响） | 无 |

```python
# --- 浅拷贝危险示例 ---
original = Rectangle("red", (0, 0), 100, 50, tags=["solid"])
cloned = copy.copy(original)

cloned.tags.append("bold")
print(original.tags)  # ["solid", "bold"] —— 原始对象被污染了！

# --- 深拷贝安全示例 ---
original = Rectangle("red", (0, 0), 100, 50, tags=["solid"])
cloned = copy.deepcopy(original)

cloned.tags.append("bold")
print(original.tags)  # ["solid"] —— 原始对象保持干净 ✅
```

**选择建议：**
- 如果对象的所有属性都是不可变类型（`int`, `str`, `tuple`, `frozenset` 等），浅拷贝就足够且更高效
- 如果对象包含可变嵌套对象（`list`, `dict`, `set`, 自定义对象），应使用深拷贝保证隔离性

### 5.2 原型注册表

原型注册表是一个字典结构的容器，用于集中管理所有原型实例：

```
注册表结构：
┌─────────────────────────────────────┐
│           PrototypeRegistry          │
├─────────────────────────────────────┤
│  "red_rect"    → Rectangle实例       │
│  "blue_circle" → Circle实例          │
│  "hero_tank"   → Tank实例            │
│  ...                                │
└─────────────────────────────────────┘
```

注册表的好处：
- **解耦**：客户端不需要持有原型的引用，只需知道 key
- **统一管理**：所有原型在一处注册，便于维护和扩展
- **可动态配置**：可以在运行时添加/替换/移除原型

### 5.3 Python 的覆盖 `__deepcopy__` 方法

有时 `copy.deepcopy()` 的默认行为不满足需求（例如需要排除某些大对象、处理循环引用等），可以重写 `__deepcopy__`：

```python
def __deepcopy__(self, memo):
    """自定义深拷贝行为。"""
    cls = self.__class__
    result = cls.__new__(cls)
    memo[id(self)] = result
    # 手动控制哪些属性需要深拷贝
    for k, v in self.__dict__.items():
        if k == "cache":  # 排除缓存对象
            setattr(result, k, {})
        else:
            setattr(result, k, copy.deepcopy(v, memo))
    return result
```

## 6. 优点 / 缺点

### 优点 ✅

| 优点 | 说明 |
|------|------|
| **减少初始化开销** | 避免重复执行代价高昂的构造逻辑 |
| **简化对象创建** | 复制现有对象比配置构造函数参数更直观 |
| **运行时动态配置** | 可以在运行时注册、替换原型，灵活改变创建行为 |
| **规避子类膨胀** | 通过克隆不同的原型实例代替创建大量工厂子类 |
| **保持对象快照** | 轻松保存和恢复对象的状态 |

### 缺点 ❌

| 缺点 | 说明 |
|------|------|
| **深浅拷贝陷阱** | 必须清楚知道自己需要浅拷贝还是深拷贝，容易出错 |
| **克隆实现复杂** | 对象包含循环引用或复杂内部状态时，正确克隆很有挑战 |
| **每个子类都要实现 clone** | 违反 DRY 原则，但 Python 的 `copy` 模块可缓解 |
| **"初始化"逻辑分散** | 构造函数 + clone 两处都可能需要初始化逻辑 |

## 7. Python 生态中的实际应用

### 7.1 `copy` 模块（标准库）

Python 内置的 `copy` 模块是原型模式最自然的实现：

```python
import copy

# 浅拷贝 —— 对应 prototype 的 clone()
new_obj = copy.copy(original_obj)

# 深拷贝 —— 对应 prototype 的 deep_clone()
independent_obj = copy.deepcopy(original_obj)
```

### 7.2 Django ORM —— Model 对象的克隆

Django 的 Model 实例支持通过修改主键来"克隆"：

```python
# Django 中复制一个模型实例
original_user = User.objects.get(id=1)
original_user.pk = None       # 清除主键
original_user.id = None       # 清除 id
original_user.save()          # 保存为新记录（本质是一种"克隆再修改"）
```

### 7.3 NumPy —— `ndarray.copy()`

NumPy 的数组拷贝是原型模式的绝佳案例：

```python
import numpy as np

arr = np.array([1, 2, 3, 4, 5])
# 浅拷贝（视图）—— 与原数组共享内存
view = arr.view()
view[0] = 99
print(arr[0])  # 99 —— 原始数组被修改

# 深拷贝 —— 完全独立
copy_arr = arr.copy()
copy_arr[0] = 0
print(arr[0])  # 99 —— 原始数组不受影响 ✅
```

### 7.4 其他框架中的应用

| 框架/库 | 原型模式体现 |
|---------|-------------|
| **pandas** | `df.copy(deep=True)` —— DataFrame 的深拷贝 |
| **PyTorch** | `tensor.clone()` —— 张量的显式克隆 |
| **dataclasses** | `dataclasses.replace(obj, **changes)` —— 替换字段产生新实例 |
| **Python dict** | `dict.copy()` —— 字典的浅拷贝方法 |

## 8. 运行测试

```bash
cd /path/to/python_structure
pytest creational/prototype/test_prototype.py -v
```

或直接运行：

```bash
python -m pytest creational/prototype/test_prototype.py -v -s
```

## 9. 文件结构

```
creational/prototype/
├── __init__.py          # （可选）包初始化
├── prototype.py         # 原型模式实现
├── test_prototype.py    # 单元测试
└── README.md            # 本文档
```
