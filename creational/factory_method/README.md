# 工厂方法模式 (Factory Method Pattern)

## 目录

- [问题背景](#问题背景)
- [模式定义](#模式定义)
- [适用场景](#适用场景)
- [类图](#类图)
- [实现细节](#实现细节)
- [优点与缺点](#优点与缺点)
- [Python 生态举例](#python-生态举例)
- [运行测试](#运行测试)

---

## 问题背景

在实际开发中，我们经常遇到这样的场景：

> 框架代码需要创建对象，但直到运行时才知道该创建哪个具体类型的对象。

举例来说，开发一个**物流管理系统**：

- 基类 `Logistics` 定义了运输的业务流程（`plan_delivery()`）
- 但运输过程中究竟使用卡车还是轮船，取决于**运输方式**（公路 / 海运）
- 如果直接在 `plan_delivery()` 中写 `if logistics_type == "road": transport = Truck()`，那么每新增一种运输方式（比如空运），就需要修改基类代码

这违反了**开闭原则**（对扩展开放，对修改关闭）。

工厂方法模式解决的就是这个问题：**让子类决定创建哪种对象**。

---

## 模式定义

> **工厂方法模式** 定义一个用于创建对象的接口，让子类决定实例化哪一个类。工厂方法使一个类的实例化延迟到其子类。

| 角色                     | 说明                                         | 本示例中对应     |
| ------------------------ | -------------------------------------------- | ---------------- |
| **Product**（产品接口）   | 定义工厂方法所创建对象的接口                  | `Transport`      |
| **ConcreteProduct**（具体产品） | 实现 Product 接口的具体类                  | `Truck`, `Ship`  |
| **Creator**（创建者）     | 声明工厂方法，返回 Product 类型；可包含模板方法 | `Logistics`      |
| **ConcreteCreator**（具体创建者） | 重写工厂方法，返回具体的 ConcreteProduct   | `RoadLogistics`, `SeaLogistics` |

核心机制：

```
Logistics.plan_delivery()          ← 模板方法（定义业务骨架）
    └── self.create_transport()   ← 工厂方法（由子类实现）
```

基类的 `plan_delivery()` 只依赖 `Transport` 接口，不关心具体是 `Truck` 还是 `Ship`。具体类型由 `RoadLogistics` / `SeaLogistics` 重写的 `create_transport()` 决定。

---

## 适用场景

- 创建逻辑需要子类化定制，而非在基类中用 `if-else` 或 `switch` 分支
- 框架需要委托子类来决定创建哪种对象（IoC / 好莱坞原则：**"Don't call us, we'll call you"**）
- 需要遵循**开闭原则**：新增产品类型时只需新增子类，无需修改已有代码
- 希望复用对象创建与使用的通用逻辑（模板方法）

---

## 类图

```mermaid
classDiagram
    class Transport {
        <<abstract>>
        +deliver() str
    }
    class Truck {
        +deliver() str
    }
    class Ship {
        +deliver() str
    }
    class Logistics {
        <<abstract>>
        +create_transport() Transport*
        +plan_delivery() str
    }
    class RoadLogistics {
        +create_transport() Transport
    }
    class SeaLogistics {
        +create_transport() Transport
    }

    Transport <|-- Truck
    Transport <|-- Ship
    Logistics <|-- RoadLogistics
    Logistics <|-- SeaLogistics
    Logistics ..> Transport : 工厂方法返回
    RoadLogistics ..> Truck : 创建
    SeaLogistics ..> Ship : 创建
```

---

## 实现细节

### 1. 经典继承实现

```python
class Logistics(ABC):
    @abstractmethod
    def create_transport(self) -> Transport:
        ...

    def plan_delivery(self) -> str:
        transport = self.create_transport()  # 工厂方法调用点
        return f"规划运输: {transport.deliver()}"

class RoadLogistics(Logistics):
    def create_transport(self) -> Transport:
        return Truck()
```

- `Logistics` 是抽象基类，声明了工厂方法 `create_transport()`
- `plan_delivery()` 是模板方法，调用工厂方法获取产品并执行后续业务逻辑
- `RoadLogistics` 重写工厂方法，返回具体的 `Truck` 实例
- **关键点**：基类代码完全不知道具体产品类型，通过多态实现解耦

### 2. Python `@classmethod` 工厂变体

```python
class RoadLogisticsClassMethod(LogisticsClassMethod):
    @classmethod
    def create_transport(cls) -> Transport:
        return Truck()

# 无需实例化 Creator 即可创建 Product
transport = RoadLogisticsClassMethod.create_transport()
```

**与经典模式的区别**：

| 方面          | 经典模式（实例方法）        | classmethod 变体              |
| ------------- | -------------------------- | ----------------------------- |
| 创建方式      | 需要 Creator 实例          | 直接通过类调用                |
| 实例状态      | 可持有 Creator 实例状态    | 无实例状态，适合无状态工厂     |
| 适用场景      | 工厂方法依赖实例上下文     | 工厂逻辑与实例无关的简单场景   |

### 3. `__init_subclass__` 自动注册变体

```python
class AutoRegistryLogistics(ABC):
    _registry: dict[str, type["AutoRegistryLogistics"]] = {}

    def __init_subclass__(cls, logistics_type: str | None = None, **kwargs):
        super().__init_subclass__(**kwargs)
        if logistics_type is not None:
            cls._registry[logistics_type] = cls

    @classmethod
    def create(cls, logistics_type: str) -> "AutoRegistryLogistics":
        subclass = cls._registry[logistics_type]
        return subclass()

class RoadLogisticsRegistered(AutoRegistryLogistics, logistics_type="road"):
    ...
```

**机制说明**：

- `__init_subclass__` 是 Python 3.6+ 提供的钩子，在子类**定义时**自动被调用
- 子类只需声明 `logistics_type="road"`，即可自动注册到父类的 `_registry` 中
- 新增运输方式时只需新增子类，无需修改任何注册代码 —— 天然满足开闭原则
- 通过 `AutoRegistryLogistics.create("road")` 按字符串创建对应实例

---

## 优点与缺点

### 优点

| 优点                     | 说明                                                         |
| ------------------------ | ------------------------------------------------------------ |
| **遵循开闭原则**          | 新增产品只需新增子类，无需修改已有 Creator 代码               |
| **单一职责原则**          | 产品创建逻辑集中在工厂方法中，与业务逻辑分离                   |
| **解耦**                 | Creator 只依赖 Product 接口，不依赖具体 Product 类            |
| **代码复用**              | 模板方法 `plan_delivery()` 由所有子类共享，避免重复代码        |
| **符合 IoC**             | 控制权反转——框架调用子类的工厂方法，而非子类调用框架           |

### 缺点

| 缺点                     | 说明                                                         |
| ------------------------ | ------------------------------------------------------------ |
| **类数量膨胀**            | 每新增一个产品就需要新增一个 Creator 子类，可能导致类爆炸       |
| **引入间接层**            | 对于简单场景，直接 `new Truck()` 可能比引入抽象层更直观       |
| **继承耦合**              | Creator 与 Product 都通过继承关联，子类必须理解父类的隐含契约 |

### 与其他创建型模式的关系

- **抽象工厂**：工厂方法是抽象工厂的特例（抽象工厂通常包含一组工厂方法）
- **模板方法**：工厂方法是模板方法模式的典型应用（工厂方法作为模板中的"钩子"）
- **简单工厂**：简单工厂将所有创建逻辑集中在一个类中，违反开闭原则；工厂方法将创建逻辑分散到子类中

---

## Python 生态举例

### 1. Django REST Framework —— `get_serializer_class()`

DRF 的 GenericAPIView 中的 `get_serializer_class()` 是典型的工厂方法：

```python
# Django REST Framework 源码简化示意
class GenericAPIView(views.APIView):
    serializer_class = None  # 默认值

    def get_serializer_class(self):
        """
        工厂方法：返回本次请求应使用的 Serializer 类。

        子类可以重写此方法，根据请求方法（GET/POST）、
        用户权限、查询参数等动态决定使用哪个 Serializer。
        """
        return self.serializer_class

class MyView(GenericAPIView):
    def get_serializer_class(self):
        if self.request.method == "POST":
            return CreateSerializer       # POST 使用创建序列化器
        return ListSerializer             # GET 使用列表序列化器
```

### 2. unittest —— `TestLoader`

Python 标准库 `unittest.TestLoader` 的 `loadTestsFromTestCase()` 也是一个工厂方法的应用：

```python
class TestLoader:
    def loadTestsFromTestCase(self, testCaseClass):
        """工厂方法：根据传入的 TestCase 类创建对应的测试套件"""
        ...
```

### 3. pathlib —— `Path`

`pathlib.Path` 会根据操作系统自动返回 `PosixPath` 或 `WindowsPath`：

```python
from pathlib import Path

# Path() 是一个工厂方法：根据操作系统返回不同的 Path 子类
p = Path("/home/user")  # Linux/macOS → PosixPath
```

---

## 运行测试

```bash
# 进入 factory_method 目录
cd creational/factory_method

# 运行全部测试
pytest test_factory_method.py -v

# 只运行经典模式的测试
pytest test_factory_method.py -v -k "Classic"

# 只运行 classmethod 变体的测试
pytest test_factory_method.py -v -k "ClassMethod"

# 只运行自动注册变体的测试
pytest test_factory_method.py -v -k "AutoRegistry"
```

预期输出：全部 12 个测试用例通过。
