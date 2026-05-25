# 单例模式 (Singleton Pattern)

## 问题背景

单例模式是 GoF 23 种设计模式中最广为人知的创建型模式之一，它解决的核心问题是：**如何确保某个类在整个应用程序中只有一个实例，并提供一个全局访问点**。

### 为什么需要全局唯一实例？

在实际开发中，有些对象在逻辑上就应该是唯一的。比如：

- **数据库连接池**：所有请求应复用同一批连接，否则可能超出数据库允许的最大连接数
- **日志记录器**：如果存在多个日志实例，日志可能写入不同的文件或产生竞争
- **应用配置**：配置信息在启动时加载一次，全局共享，不应存在多份相互矛盾的配置
- **线程池/进程池**：池化资源需要在全局范围内统一调度，避免重复创建

如果不对实例数量加以控制，就会导致资源浪费、状态不一致等问题。

## 适用场景

| 场景 | 说明 |
|------|------|
| **配置管理** | 应用配置在启动时加载，全局共享同一份配置数据 |
| **日志记录器** | 统一的日志入口，避免多日志器竞争文件写入 |
| **数据库连接池** | 有限的数据库连接需要全局复用 |
| **缓存管理器** | 全局缓存避免数据不一致和重复缓存 |
| **线程池** | 全局统一调度线程资源 |
| **消息队列管理器** | 统一的消息队列连接和通道管理 |
| **设备驱动** | 如打印机假脱机程序，确保只有一个驱动实例控制硬件 |

## 访问模式图

```mermaid
graph TD
    subgraph "客户端代码"
        A[模块 A]
        B[模块 B]
        C[模块 C]
    end

    subgraph "单例模式"
        G{getInstance 方法}
        S[唯一的实例]
    end

    A -->|"Singleton()"| G
    B -->|"Singleton()"| G
    C -->|"Singleton()"| G
    G -->|"首次调用：创建"| S
    G -->|"后续调用：返回缓存"| S

    style S fill:#4CAF50,color:white,stroke:#388E3C
    style G fill:#FF9800,color:white,stroke:#E65100
```

上图展示了单例模式的核心机制：
1. 所有客户端通过同一个入口请求实例
2. 首次请求触发实例创建
3. 后续请求直接返回已缓存的实例
4. 无论有多少客户端调用，永远只有一个实例存在

## 实现方式对比

本目录中 `singleton.py` 提供了四种 Python 单例实现方式，下面逐一分析：

### 方式一：`__new__` 经典实现（线程安全）

```python
class SingletonNew:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:          # 第一次检查：快速路径
            with cls._lock:                # 获取锁
                if cls._instance is None:  # 第二次检查：临界区内
                    cls._instance = super().__new__(cls)
        return cls._instance
```

**原理**：重写 `__new__` 方法（Python 中真正负责创建对象的特殊方法），通过类变量 `_instance` 缓存实例。使用 **双重检查锁定**（DCL，Double-Checked Locking）的简化版保证线程安全。

**注意**：`__init__` 在每次 `SingletonNew()` 调用时仍会执行，因为 Python 的 `__init__` 在 `__new__` 返回实例后总是被调用。

### 方式二：元类（Metaclass）实现

```python
class SingletonMeta(type):
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]
```

**原理**：元类控制类的创建和实例化行为。当类被实例化时，Python 调用元类的 `__call__` 方法，在 `__call__` 中检查缓存并决定是否创建新实例。

**优点**：`__init__` 只被调用一次；单例逻辑与业务逻辑分离，符合单一职责原则。

### 方式三：模块级单例（Pythonic）

```python
# singleton.py 模块中
class _ModuleLevelService:
    ...

module_service = _ModuleLevelService()  # 模块级全局变量

# 使用方
from creational.singleton.singleton import module_service
```

**原理**：Python 的 `import` 机制保证模块代码仅执行一次（通过 `sys.modules` 缓存），因此模块级全局变量天然就是单例。这是 Python 中最简单、最地道的实现方式。

### 方式四：Borg/Monostate 模式

```python
class Borg:
    _shared_state = {}

    def __init__(self):
        self.__dict__ = self._shared_state  # 共享属性字典
```

**原理**：不限制实例数量，但所有实例共享同一个 `__dict__` 属性字典。设置 `b1.x = 1`，`b2.x` 也会是 `1`。

**适用场景**：当需要"看起来像不同对象"但确实需要共享状态的场景。

### 四种方式对比总结

| 维度 | `__new__` 方式 | 元类方式 | 模块级方式 | Borg 模式 |
|------|:---:|:---:|:---:|:---:|
| 线程安全 | ✅ 需手动加锁 | ⚠️ 需手动加锁 | ✅ 天然安全 | ⚠️ 依赖 GIL |
| `__init__` 调用次数 | 每次 | 仅首次 | 仅首次 | 每次 |
| 对象相同性 (`is`) | 同一对象 | 同一对象 | 同一对象 | 不同对象 |
| 代码侵入性 | 中 | 低 | 无 | 低 |
| 可继承性 | 好 | 好 | 一般 | 好 |
| Python 地道程度 | 一般 | 一般 | 最佳 | 较好 |
| 可测试性 | 差 | 差 | 较好 | 较好 |

## 优点

- **严格受控的实例数量**：确保在整个应用生命周期内只有一个实例存在，避免资源浪费
- **全局访问点**：提供了一个约定俗成的统一访问入口，不需要在组件间传递实例引用
- **延迟初始化（Lazy Initialization）**：实例在首次使用时才创建，而非程序启动时
- **灵活性**：单例可以派生子类，扩展功能（虽然需要小心设计）
- **节省资源**：适用于重量级对象，避免多次创建和销毁的开销

## 缺点与争议

### Python 社区中的争议

单例模式在 Python 社区中存在较多争议，主要原因如下：

**1. 可测试性问题**
单例持有全局状态，使得单元测试变得困难。测试用例之间的全局状态可能相互污染，需要手动重置。Mock/替换单例实例也往往不够直观：
```python
# 测试之间相互影响
def test_feature_a():
    singleton = SingletonClass()
    singleton.state = "a"
    ...

def test_feature_b():
    # 无法保证 singleton.state 的初始状态，因为 test_feature_a 可能已修改
    ...
```

**2. 全局状态即"隐式入参"**
使用单例意味着函数/模块的输入不再完全由参数控制，可能存在隐式依赖，违反函数式编程的显式原则，使得代码行为更难以追踪和调试。

**3. 破坏面向对象原则**
经典单例同时持有"创建实例"和"业务功能"两种职责，违反了单一职责原则（SRP）。

**4. Python 不需要显式单例**
由于 Python 模块天然是单例的，许多"正统"单例的用例可以直接用模块级变量解决。对于真正需要全局唯一实例的场景，依赖注入（DI）框架往往是更好的选择。

### 何时应该避免使用单例

- 当可以通过参数传递共享的实例时（依赖注入）
- 当需要编写大量单元测试时
- 当应用可能需要在未来支持多个实例（如多租户）
- 当可以通过模块级变量自然解决时

## Python 生态中的单例实例

### 1. `logging.getLogger()`

Python 标准库中 `logging` 模块使用了单例式的工厂模式：

```python
import logging
# 同名 logger 多次获取返回同一个实例
logger1 = logging.getLogger("myapp")
logger2 = logging.getLogger("myapp")
assert logger1 is logger2  # True
```

`logging.getLogger()` 内部维护了一个 logger 实例字典，相同名称只创建一个实例。这确保了日志处理器（Handler）和格式化器（Formatter）配置的一致性。

### 2. `None` — 最纯粹的单例

Python 中 `None` 是一个严格的单例 —— 永远只有一个 `None` 对象存在：

```python
a = None
b = None
assert a is None and b is None
assert a is b  # True

# NoneType 是一个单例类型
# 不可能创建第二个 NoneType 实例
```

### 3. 模块天然单例特性

如前所述，Python 模块本身就是最自然的单例实现。标准库中大量利用了这一特性：

```python
# os.environ 就是一个模块级单例对象
import os
import sys

# 整个程序共享同一套环境变量和标准输入输出
# 这些都是模块级全局变量的典型应用
```

### 4. 小整数缓存（Interned Integers）

Python 在内存中缓存了 -5 到 256 之间的小整数，这些小整数在行为上也是"单例"的：

```python
a = 256
b = 256
assert a is b  # True（小整数缓存）

a = 257
b = 257
assert a is b  # 可能是 False（取决于实现）

# 空字符串同理，也被全局缓存
```

## 运行测试

```bash
# 在项目根目录下运行
cd /path/to/python_structure
pytest creational/singleton/test_singleton.py -v
```

## 文件结构

```
creational/singleton/
├── __init__.py          # 包标记文件
├── singleton.py         # 四种单例实现 + 数据库连接池示例
├── test_singleton.py    # pytest 测试文件
└── README.md            # 本文档
```
