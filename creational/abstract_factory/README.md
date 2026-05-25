# 抽象工厂模式 (Abstract Factory Pattern)

## 问题背景

### UI 组件跨平台一致性问题

假设你正在开发一个跨平台的 GUI 应用程序，需要在 Windows 和 macOS 上运行。每个操作系统都有自己独特的 UI 风格：

| 组件 | Windows | macOS |
|------|---------|-------|
| Button | 直角边框、凸起阴影 | 圆角、扁平化 |
| Checkbox | 方形复选框 | 圆形复选框 |

**朴素做法的问题**：如果直接在客户端代码中用 `if-else` 判断平台来创建对应的组件：

```python
if platform == "windows":
    button = WinButton()
    checkbox = WinCheckbox()
elif platform == "mac":
    button = MacButton()
    checkbox = MacCheckbox()
```

这种代码有严重的可维护性问题：
- 每添加一种新组件（如 ScrollBar、TextField），所有判断处都要修改
- 容易遗漏某个组件，造成 WinButton + MacCheckbox 这种**产品族混搭**的 bug
- 客户端代码与具体平台类强耦合，违背**依赖倒置原则**

**抽象工厂模式的解决方案**：将"创建一组相关对象"的职责封装到独立的工厂类中，客户端只依赖抽象接口。

## 适用场景

- ✅ 需要创建**一系列相关或相互依赖**的对象（产品族）
- ✅ 系统需要独立于产品的**创建、组合和表示**
- ✅ 需要在**运行时动态切换**整个产品族
- ✅ 需要保证同一产品族中的对象**协同工作**（如 WinButton 必须与 WinCheckbox 配合）
- ✅ 新增产品族很方便（只需添加新的工厂和产品类）
- ⚠️ 新增产品**类型**（如新增 ScrollBar）比较困难，需要修改抽象工厂接口

## 类图

```mermaid
classDiagram
    class Button {
        <<abstract>>
        +render() str
    }
    class Checkbox {
        <<abstract>>
        +render() str
    }
    class WinButton {
        +render() str
    }
    class MacButton {
        +render() str
    }
    class WinCheckbox {
        +render() str
    }
    class MacCheckbox {
        +render() str
    }
    class GUIFactory {
        <<abstract>>
        +create_button() Button
        +create_checkbox() Checkbox
    }
    class WinFactory {
        +create_button() Button
        +create_checkbox() Checkbox
    }
    class MacFactory {
        +create_button() Button
        +create_checkbox() Checkbox
    }
    class Application {
        -_factory: GUIFactory
        +build_ui()
        +render_ui()
    }

    Button <|-- WinButton
    Button <|-- MacButton
    Checkbox <|-- WinCheckbox
    Checkbox <|-- MacCheckbox
    GUIFactory <|-- WinFactory
    GUIFactory <|-- MacFactory
    Application --> GUIFactory : 依赖
    WinFactory ..> WinButton : 创建
    WinFactory ..> WinCheckbox : 创建
    MacFactory ..> MacButton : 创建
    MacFactory ..> MacCheckbox : 创建
```

## 实现细节

### 1. Python ABC 用法

使用 `abc` 模块定义抽象类和抽象方法：

```python
from abc import ABC, abstractmethod

class Button(ABC):
    @abstractmethod
    def render(self) -> str:
        pass
```

- `ABC` 作为基类使该类成为抽象类，**不能直接实例化**
- `@abstractmethod` 装饰器强制子类必须实现该方法
- 如果子类未实现所有抽象方法，实例化时会抛出 `TypeError`

### 2. 依赖倒置原则 (DIP) 的体现

```python
class Application:
    def __init__(self, factory: GUIFactory) -> None:  # 依赖抽象
        self._factory = factory

    def build_ui(self) -> None:
        self._button = self._factory.create_button()   # 返回抽象类型 Button
```

`Application` 完全不知道具体工厂和具体产品的存在，只与 `GUIFactory`、`Button`、`Checkbox` 这三个抽象打交道。

### 3. 工厂注册模式（Pythonic 方式）

传统的 if-else 选择工厂：

```python
# ❌ 不推荐：冗长且不易扩展
def get_factory(os_type):
    if os_type == "windows":
        return WinFactory()
    elif os_type == "mac":
        return MacFactory()
    else:
        raise ValueError(f"不支持: {os_type}")
```

Pythonic 的 dict 映射方式：

```python
# ✅ 推荐：简洁、高效、易扩展
_factory_registry: Dict[str, Type[GUIFactory]] = {
    "windows": WinFactory,
    "mac": MacFactory,
}

def get_factory(os_type: str) -> GUIFactory:
    factory_cls = _factory_registry.get(os_type)
    if factory_cls is None:
        raise KeyError(f"不支持: {os_type}")
    return factory_cls()
```

优势：
- O(1) 字典查找，比线性 if-else 链更高效
- 新增平台只需在字典中添加一个键值对
- 支持运行时的 `register_factory()` 动态扩展

### 4. 产品族一致性保证

抽象工厂模式的核心价值：**同一个工厂创建的所有产品必然属于同一产品族**。

```python
factory = WinFactory()
button = factory.create_button()     # 一定是 WinButton
checkbox = factory.create_checkbox() # 一定是 WinCheckbox
# 不可能出现 WinButton + MacCheckbox 的混搭
```

## 优点

| 优点 | 说明 |
|------|------|
| **产品族一致性** | 工厂保证创建的所有产品是兼容的，不会出现跨族混搭 |
| **客户端解耦** | 客户端只依赖抽象接口，不依赖具体产品类 |
| **易于切换** | 只需换一个工厂实例，整个产品族就切换了 |
| **开闭原则** | 新增产品族（如 Linux）只需增加工厂和产品类，无需修改现有代码 |
| **单一职责** | 产品创建逻辑集中在工厂，与业务逻辑分离 |

## 缺点

| 缺点 | 说明 |
|------|------|
| **新增产品类型困难** | 若要在工厂接口增加新的产品方法（如 `create_scrollbar()`），所有具体工厂都要修改 |
| **类数量膨胀** | N 种产品 × M 个平台 = N×M 个具体产品类 |
| **抽象层级增加** | 多了一层抽象工厂接口，小型项目可能过度设计 |
| **接口固化** | 抽象工厂接口一旦定义，修改成本高 |

## Python 生态举例

### Django 数据库后端

Django ORM 的数据库后端是抽象工厂模式的经典应用。不同数据库（PostgreSQL、MySQL、SQLite）需要创建一组兼容的底层组件（连接、游标、SQL 编译器、操作符等）。

```python
# Django 源码简化示意
class BaseDatabaseWrapper(ABC):
    """抽象工厂：数据库连接包装器"""
    @abstractmethod
    def create_cursor(self):
        pass
    @abstractmethod
    def get_compiler(self):
        pass

class PostgreSQLWrapper(BaseDatabaseWrapper):
    """具体工厂：PostgreSQL 后端"""
    def create_cursor(self):
        return PostgresCursor()
    def get_compiler(self):
        return PostgresCompiler()

class SQLiteWrapper(BaseDatabaseWrapper):
    """具体工厂：SQLite 后端"""
    def create_cursor(self):
        return SQLiteCursor()
    def get_compiler(self):
        return SQLiteCompiler()
```

配置文件中只需一行就能切换整个数据库产品族：

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',  # ← 选择产品族
    }
}
```

### SQLAlchemy 引擎工厂

SQLAlchemy 的 `create_engine()` 函数根据不同的数据库 URL 创建对应的引擎实例，以及配套的连接池、方言（Dialect）等组件：

```python
from sqlalchemy import create_engine

# 不同 URL 前缀 → 不同的引擎产品族
pg_engine = create_engine('postgresql://...')   # PostgreSQL 方言 + psycopg2 连接
mysql_engine = create_engine('mysql://...')      # MySQL 方言 + PyMySQL 连接
sqlite_engine = create_engine('sqlite://...')    # SQLite 方言 + sqlite3 连接
```

每个引擎内部包含一整套兼容的组件族（Compiler、IdentifierPreparer、ExecutionContext 等），正是抽象工厂模式的思想。

### 其他例子

- **pymongo.MongoClient**：根据连接字符串创建对应的客户端家族
- **pytest fixtures**：conftest.py 中根据环境创建不同的测试组件
- **asyncio event loop**：不同操作系统使用不同的 event loop 实现（SelectorEventLoop vs ProactorEventLoop）

## 运行

```bash
# 运行演示
python abstract_factory.py

# 运行测试
pytest test_abstract_factory.py -v
```
