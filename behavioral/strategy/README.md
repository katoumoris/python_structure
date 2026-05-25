# 策略模式 (Strategy Pattern)

## 一、模式概述

**策略模式**是一种行为型设计模式，它定义了一系列算法，将每个算法封装起来，并使它们可以相互替换。策略模式让算法的变化独立于使用算法的客户端，客户端可以在运行时动态切换算法，而无需修改自身代码。

**核心思想**：将"算法的使用"与"算法的实现"解耦，通过组合（而不是继承）让 Context（上下文）持有一个 Strategy（策略）对象，所有操作委托给策略执行。

```
┌──────────────┐        ┌─────────────────┐        ┌──────────────────────┐
│   Context    │───────▶│    Strategy     │◀───────│ ConcreteStrategyA    │
│  (Sorter /   │  委托   │   (接口/协议)    │  实现   │ ConcreteStrategyB    │
│ ShoppingCart)│        │  +execute()     │        │ ConcreteStrategyC    │
└──────────────┘        └─────────────────┘        └──────────────────────┘
```

## 二、问题背景

在软件开发中，常遇到以下问题：

- **算法族可互换**：同一个任务（如排序）有多种实现方式（冒泡、快排、归并），不同场景需要不同算法。如果直接用 `if-else` 在客户端硬编码，会导致代码臃肿、难以维护。
- **算法独立于客户端**：客户端不应该关心使用的具体算法是什么，也不应该因为新增算法而被修改。例如，购物车结账时，不管用户选择信用卡、PayPal 还是微信支付，购物车本身的逻辑不变。
- **避免条件分支爆炸**：当策略数量增多时，`if payment_method == "credit_card": ... elif payment_method == "paypal": ... elif ...` 会变得不可维护。
- **运行时动态切换**：用户可能在操作过程中改变选择，策略模式天然支持运行时切换。

策略模式通过"将算法抽象为独立的策略对象"完美解决了上述问题。

## 三、适用场景

| 场景 | 说明 |
|------|------|
| **多种排序方式** | 不同数据规模选用不同排序算法（小数据冒泡、大数据快排、需要稳定性用归并） |
| **多种压缩算法** | zip / gzip / bzip2 / lzma，根据文件类型和速度需求动态选择 |
| **多种支付方式** | 信用卡、PayPal、微信支付、支付宝、银联等，统一 `pay()` 接口 |
| **多种验证策略** | 密码验证、短信验证码、生物识别（指纹/面部）、OAuth2.0 第三方登录 |
| **多种缓存策略** | LRU、LFU、FIFO、TTL 等不同淘汰算法 |
| **多种路由策略** | 负载均衡（轮询、加权、最少连接、一致性哈希） |
| **多种日志策略** | 控制台、文件、远程服务器、消息队列等不同输出目标 |
| **多种税率计算** | 不同国家/地区有不同的税率计算规则 |

## 四、类图结构

```mermaid
classDiagram
    class SortStrategy {
        <<abstract>>
        +sort(data: list[int]) list[int]
    }

    class BubbleSort {
        +sort(data: list[int]) list[int]
    }

    class QuickSort {
        +sort(data: list[int]) list[int]
    }

    class MergeSort {
        +sort(data: list[int]) list[int]
    }

    class Sorter {
        -strategy: SortStrategy
        +set_strategy(strategy)
        +sort(data) list[int]
    }

    class PaymentStrategy {
        <<abstract>>
        +pay(amount: float) bool
        +get_name() str
    }

    class CreditCardPayment {
        -card_number: str
        -expiry: str
        -cvv: str
        +pay(amount: float) bool
        +get_name() str
    }

    class PayPalPayment {
        -email: str
        +pay(amount: float) bool
        +get_name() str
    }

    class WeChatPayPayment {
        -open_id: str
        +pay(amount: float) bool
        +get_name() str
    }

    class ShoppingCart {
        -items: dict
        -payment_strategy: PaymentStrategy
        +add_item(name, price)
        +set_payment(strategy)
        +checkout() bool
    }

    SortStrategy <|-- BubbleSort
    SortStrategy <|-- QuickSort
    SortStrategy <|-- MergeSort
    Sorter --> SortStrategy

    PaymentStrategy <|-- CreditCardPayment
    PaymentStrategy <|-- PayPalPayment
    PaymentStrategy <|-- WeChatPayPayment
    ShoppingCart --> PaymentStrategy
```

### 时序图

```mermaid
sequenceDiagram
    participant Client as 客户端
    participant Sorter as Sorter (Context)
    participant Strategy as SortStrategy (策略)

    Client->>Strategy: 创建 BubbleSort 实例
    Client->>Sorter: 创建 Sorter(bubble_sort)
    Client->>Sorter: sort(data)
    Sorter->>Strategy: strategy.sort(data)
    Strategy-->>Sorter: 返回排序结果
    Sorter-->>Client: 返回排序结果

    Note over Client,Strategy: --- 运行时切换策略 ---

    Client->>Sorter: set_strategy(QuickSort())
    Client->>Sorter: sort(another_data)
    Sorter->>Strategy: 新策略.sort(data)
    Strategy-->>Sorter: 返回排序结果
    Sorter-->>Client: 返回排序结果
```

## 五、实现细节

### 5.1 经典 OOP 实现：SortStrategy + Sorter

传统的面向对象方式，通过抽象基类 (`ABC`) 定义策略接口：

```python
class SortStrategy(ABC):
    @abstractmethod
    def sort(self, data: list[int]) -> list[int]:
        pass

class BubbleSort(SortStrategy):
    def sort(self, data: list[int]) -> list[int]:
        # 冒泡排序实现
        pass

class Sorter:
    def __init__(self, strategy: SortStrategy):
        self._strategy = strategy

    def set_strategy(self, strategy: SortStrategy):
        """运行时动态切换排序策略"""
        self._strategy = strategy

    def sort(self, data: list[int]) -> list[int]:
        """委托给当前策略执行"""
        return self._strategy.sort(data)
```

**优点**：类型安全、接口明确、IDE 友好（自动补全、类型提示）、适合大型团队协作。
**缺点**：每个策略需要一个类，对于简单场景显得笨重（类爆炸）。

### 5.2 实战场景：PaymentStrategy + ShoppingCart

电商支付场景是策略模式的经典应用：

```python
class PaymentStrategy(ABC):
    @abstractmethod
    def pay(self, amount: float) -> bool:
        pass

class CreditCardPayment(PaymentStrategy):
    def pay(self, amount: float) -> bool:
        # 信用卡扣款流程
        pass

class PayPalPayment(PaymentStrategy):
    def pay(self, amount: float) -> bool:
        # PayPal 授权流程
        pass

class WeChatPayPayment(PaymentStrategy):
    def pay(self, amount: float) -> bool:
        # 微信支付扫码流程
        pass

class ShoppingCart:
    def set_payment(self, strategy: PaymentStrategy):
        self._payment_strategy = strategy

    def checkout(self) -> bool:
        return self._payment_strategy.pay(self.total)
```

每个支付策略封装了完整的支付流程（卡号验证、第三方授权、二维码生成等），ShoppingCart 完全不关心支付细节，只需调用 `pay()` 即可。

### 5.3 Pythonic 方式：函数作为策略

Python 中函数是一等公民（first-class citizen），可以直接将函数作为策略传递：

```python
from typing import Callable

class FunctionSorter:
    def __init__(self, strategy: Callable[[list[int]], list[int]] | None = None):
        self._strategy = strategy or (lambda d: sorted(d))

    def set_strategy(self, strategy: Callable[[list[int]], list[int]]):
        self._strategy = strategy

    def sort(self, data: list[int]) -> list[int]:
        return self._strategy(data)

# 使用
sorter = FunctionSorter()
sorter.set_strategy(bubble_sort_func)  # 传入函数引用
sorter.set_strategy(quick_sort_func)
sorter.set_strategy(lambda d: sorted(d, reverse=True))  # 直接传入 lambda
```

**优势**：
- 无需定义接口和子类，代码量大幅减少
- 支持 lambda、functools.partial、类方法等所有可调用对象
- 更符合 Python 的"鸭子类型"哲学

**适用场景**：策略逻辑简单（单一函数）、团队偏好函数式风格、原型开发。

### 5.4 类策略 vs 函数策略对比

| 维度 | 类策略（OOP） | 函数策略（Pythonic） |
|------|-------------|---------------------|
| **代码量** | 较多（接口 + 子类） | 较少（纯函数） |
| **类型安全** | 强（ABC 约束） | 弱（依赖 Callable 类型注解） |
| **状态维护** | 可持有实例属性（如信用卡号） | 需闭包或 partial 实现 |
| **可扩展性** | 易于添加新方法（如 `validate()`） | 单一函数，扩展需修改签名 |
| **IDE 支持** | 自动补全、跳转定义 | 支持，但不如类精确 |
| **适用团队** | 大型团队、严格规范 | 小型团队、快速迭代 |
| **Python 哲学** | 传统 OOP 风格 | 更 Pythonic |

**建议**：策略需要维护状态（如支付凭据、配置参数）时用类策略；策略是纯算法无状态时用函数策略。

## 六、优缺点

### 优点

| 优点 | 说明 |
|------|------|
| **开闭原则** | 新增策略无需修改 Context 和已有策略，只需添加新类/函数 |
| **单一职责** | Context 负责调度，Strategy 负责算法实现，各司其职 |
| **运行时切换** | 可以在程序运行期间动态更换算法，无需重启 |
| **消除条件分支** | 替代大量 `if-else` / `switch-case`，代码更清晰 |
| **策略复用** | 同一策略可被多个 Context 共享使用 |
| **易于测试** | 每个策略可独立进行单元测试 |

### 缺点

| 缺点 | 说明 |
|------|------|
| **类爆炸** | 使用 OOP 方式时每个策略需要一个类，策略多时类数量激增 |
| **客户端必须了解策略** | 客户端需要知道有哪些策略可用，并选择合适的策略 |
| **Context 与 Strategy 通信开销** | 如果策略需要 Context 的数据，需要额外的参数传递设计 |
| **过度设计风险** | 只有两三种固定算法时，策略模式可能增加不必要的复杂度 |
| **策略间可能重复** | 不同的具体策略可能包含相似的代码片段 |

## 七、Python 生态中的策略模式

策略模式的思想在 Python 生态中无处不在，很多内置功能本身就是策略模式的体现：

### 7.1 `sorted(key=)` —— 最经典的策略模式

Python 内置的 `sorted()` 函数通过 `key` 参数接受一个"策略函数"来决定排序依据：

```python
# key 参数就是一个策略函数，决定了"如何比较"
words = ["Python", "Go", "Rust", "JavaScript", "C"]
sorted(words, key=len)       # 按长度排序  → ['C', 'Go', 'Rust', 'Python', 'JavaScript']
sorted(words, key=str.lower)  # 按小写字母序  → ['C', 'Go', 'JavaScript', 'Python', 'Rust']
sorted(words, key=lambda w: w[-1])  # 按最后一个字母排序 → ['Go', 'Python', 'C', 'JavaScript', 'Rust']
```

`key` 本质上就是一个策略（Strategy），而 `sorted()` 就是 Context。每次调用可以传入不同的策略函数。

### 7.2 `functools.partial` —— 最轻量级的策略对象

`functools.partial` 可以将函数及其部分参数"预绑定"为一个新的可调用对象（策略对象）：

```python
from functools import partial

def sort_by(data, key_func):
    return sorted(data, key=key_func)

# 预绑定不同的 key_func，生成不同的"策略"
sort_by_len = partial(sort_by, key_func=len)
sort_by_last = partial(sort_by, key_func=lambda w: w[-1])

# 统一调用
words = ["Python", "Go", "Rust"]
print(sort_by_len(words))   # ['Go', 'Rust', 'Python']
print(sort_by_last(words))  # ['Go', 'Python', 'Rust']
```

### 7.3 SQLAlchemy Query Strategy

SQLAlchemy 的查询加载策略（Lazy Loading / Eager Loading）是策略模式的典型应用：

```python
from sqlalchemy.orm import joinedload, selectinload, subqueryload

# 不同的加载策略（Strategy），但使用方式完全一样
session.query(User).options(joinedload(User.posts)).all()     # JOIN 加载
session.query(User).options(selectinload(User.posts)).all()   # IN 查询加载
session.query(User).options(subqueryload(User.posts)).all()   # 子查询加载
```

### 7.4 Django Authentication Backends

Django 的认证后端系统是策略模式的直接体现：可以定义多个认证策略，Django 会按顺序尝试：

```python
# settings.py
AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',       # 默认：数据库认证
    'myapp.backends.LDAPBackend',                       # LDAP 认证
    'myapp.backends.OAuth2Backend',                     # OAuth2 认证
]

# Django 内部会依次尝试每个 backend.authenticate()
# 直到某个 backend 返回 User 对象
from django.contrib.auth import authenticate
user = authenticate(username='john', password='secret')
```

每个 backend 都实现了相同的 `authenticate()` 和 `get_user()` 接口，这就是 Strategy 接口；Django 的认证系统就是 Context。

### 7.5 `concurrent.futures.Executor` —— 任务执行策略

不同的 Executor 代表不同的任务执行策略：

```python
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

# 策略 1: 多线程执行
with ThreadPoolExecutor(max_workers=4) as executor:
    results = executor.map(heavy_task, data)

# 策略 2: 多进程执行（切换策略只需改一行）
with ProcessPoolExecutor(max_workers=4) as executor:
    results = executor.map(heavy_task, data)
```

### 7.6 HTTP 客户端库的请求策略

`requests` 库的 Session 可以配置不同的认证策略和重试策略：

```python
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# 不同的重试策略
retry_strategy = Retry(total=3, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
adapter = HTTPAdapter(max_retries=retry_strategy)

session = requests.Session()
session.mount("https://", adapter)   # 绑定策略
session.mount("http://", adapter)
```

### 7.7 数据压缩策略

Python 标准库的压缩模块各自实现了类似的 `compress()` / `decompress()` 接口（虽然未用统一基类约束），本质上也可以视为策略：

```python
import zlib, gzip, bz2, lzma

data = b"large data to compress" * 1000

# 不同的压缩策略，但调用方式类似
result_zlib = zlib.compress(data)
result_gzip = gzip.compress(data)
result_bz2  = bz2.compress(data)
result_lzma = lzma.compress(data)
```

## 八、运行与测试

```bash
# 运行 demo
cd behavioral/strategy
python strategy.py

# 运行所有测试
pytest test_strategy.py -v

# 运行测试并显示 print 输出
pytest test_strategy.py -v -s

# 运行特定测试类
pytest test_strategy.py::TestBubbleSort -v
pytest test_strategy.py::TestShoppingCart -v
pytest test_strategy.py::TestFunctionSorter -v
```

## 九、扩展方向

以下是可以基于当前实现进一步扩展的方向：

- **策略注册表**：用字典注册所有可用策略，支持按名称查找和切换
- **策略链**：将多个策略串联为一条处理链（类似中间件模式）
- **带优先级的策略选择**：根据数据特征（大小、类型）自动选择最优策略
- **策略性能监控**：记录每种策略的执行时间和资源消耗，用于决策
- **A/B 测试策略**：随机或按比例选择不同策略，收集效果数据
- **策略的序列化/反序列化**：将策略配置持久化到数据库或配置文件
- **策略组合**：允许多个策略同时参与决策（投票、加权等），类似集成学习
- **异步策略**：支持 `async pay()` / `async sort()`，适配 asyncio 生态
