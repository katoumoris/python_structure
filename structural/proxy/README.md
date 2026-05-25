# 代理模式（Proxy Pattern）

## 一、问题背景

在软件开发中，我们经常需要**控制对某个对象的访问**，而不是直接暴露该对象。直接访问可能存在以下问题：

- **性能问题**：对象创建开销很大（如加载大图片、建立数据库连接），但未必每次都会用到
- **安全问题**：某些操作只有特定权限的用户才能执行
- **可观测性问题**：需要记录每次操作的日志，但又不想污染业务代码
- **网络问题**：对象位于远程服务器，需要本地代理来隐藏网络通信细节

代理模式的核心思想是：**创建一个代理对象作为真实对象的替身，由代理控制对真实对象的访问**。客户端通过代理间接操作真实对象，代理在转发请求的前后可以插入额外逻辑。

```
┌──────────┐         ┌──────────┐         ┌──────────────┐
│  客户端   │ ──────→ │   代理    │ ──────→ │   真实对象    │
│ (Client)  │         │ (Proxy)   │         │ (RealSubject) │
└──────────┘         └──────────┘         └──────────────┘
                           │
                    ┌──────┴──────┐
                    │  额外逻辑：   │
                    │  懒加载/鉴权  │
                    │  日志/缓存    │
                    └─────────────┘
```

代理模式和装饰器模式结构相似，但**意图不同**：

| 维度 | 代理模式 | 装饰器模式 |
|------|---------|-----------|
| **目的** | 控制对对象的访问 | 动态增强对象功能 |
| **关注点** | 访问控制（何时、是否允许访问） | 功能叠加（透明地添加职责） |
| **创建时机** | 代理通常在编译时确定 | 装饰器可在运行时动态组合 |
| **代理数量** | 通常一个代理对应一个真实对象 | 可以嵌套多个装饰器 |

---

## 二、代理模式的四种变体

### 2.1 虚拟代理（Virtual Proxy）—— 延迟加载

**场景**：对象创建开销很大（加载大文件、建立数据库连接），但客户端可能根本不需要访问它。

**做法**：代理在创建时不做任何重操作，直到客户端第一次调用业务方法时才创建真实对象。

```mermaid
classDiagram
    class Image {
        <<abstract>>
        +display() str*
    }

    class RealImage {
        -_filename: str
        -_load_count: int
        +display() str
        +filename: str
        +load_count: int
    }

    class ImageProxy {
        -_filename: str
        -_real_image: RealImage | None
        +display() str
        +is_loaded() bool
        +load_count: int
    }

    Image <|-- RealImage
    Image <|-- ImageProxy
    ImageProxy o-- RealImage : 懒创建
```

**时序图**：

```mermaid
sequenceDiagram
    participant Client as 客户端
    participant Proxy as ImageProxy
    participant Real as RealImage

    Client->>Proxy: 创建 ImageProxy("photo.jpg")
    Note over Proxy: 只保存文件名<br/>RealImage 未创建

    Client->>Proxy: display()
    Proxy->>Real: 创建 RealImage("photo.jpg")
    Note over Real: 从磁盘加载图片<br/>（耗时操作）
    Real-->>Proxy: RealImage 实例
    Proxy->>Real: display()
    Real-->>Proxy: "显示图片: photo.jpg"
    Proxy-->>Client: "显示图片: photo.jpg"

    Client->>Proxy: display()
    Note over Proxy: 复用缓存的 RealImage<br/>不重复加载
    Proxy->>Real: display()
    Real-->>Proxy: "显示图片: photo.jpg"
    Proxy-->>Client: "显示图片: photo.jpg"
```

### 2.2 保护代理（Protection Proxy）—— 权限控制

**场景**：不是所有客户端都有权限访问真实对象。

**做法**：代理在转发请求前进行权限校验，只有通过验证的请求才会被转发。

```mermaid
classDiagram
    class Door {
        <<abstract>>
        +open() str*
        +close() str*
    }

    class RealDoor {
        -_name: str
        -_is_open: bool
        +open() str
        +close() str
        +name: str
        +is_open: bool
    }

    class ProtectedDoor {
        -_door: RealDoor
        -_password: str
        -_access_attempts: int
        +open(password) str
        +close(password) str
        +access_attempts: int
        -_check_permission(password) bool
    }

    Door <|-- RealDoor
    Door <|-- ProtectedDoor
    ProtectedDoor o-- RealDoor : 代理
```

**时序图**：

```mermaid
sequenceDiagram
    participant Client as 客户端
    participant Proxy as ProtectedDoor
    participant Real as RealDoor

    Client->>Proxy: open("wrong_password")
    Proxy->>Proxy: _check_permission("wrong_password")
    Note over Proxy: 密码错误 → 拒绝
    Proxy-->>Client: "权限不足：密码错误"

    Client->>Proxy: open("secret")
    Proxy->>Proxy: _check_permission("secret")
    Note over Proxy: 密码正确 → 放行
    Proxy->>Real: open()
    Real-->>Proxy: "门已打开"
    Proxy-->>Client: "门已打开"
```

### 2.3 日志代理（Logging Proxy）—— 调用记录

**场景**：需要记录对某个对象的所有操作日志（审计、调试、性能监控），但不应在业务代码中混入日志逻辑。

**做法**：代理在每次方法调用前后记录日志，真实对象完全不感知日志的存在。

```mermaid
classDiagram
    class Service {
        <<abstract>>
        +execute(task) str*
        +get_status() str*
    }

    class RealService {
        -_name: str
        -_task_count: int
        +execute(task) str
        +get_status() str
        +name: str
    }

    class LoggedService {
        -_service: RealService
        -_logs: list
        +execute(task) str
        +get_status() str
        +logs: list
        -_log_call(method, args, kwargs, result)
    }

    Service <|-- RealService
    Service <|-- LoggedService
    LoggedService o-- RealService : 代理
```

**时序图**：

```mermaid
sequenceDiagram
    participant Client as 客户端
    participant Proxy as LoggedService
    participant Real as RealService

    Client->>Proxy: execute("处理订单")
    Proxy->>Real: execute("处理订单")
    Real-->>Proxy: "执行完毕"
    Proxy->>Proxy: _log_call("execute", args, result)
    Note over Proxy: 记录日志：方法/参数/结果/时间戳
    Proxy-->>Client: "执行完毕"

    Client->>Proxy: get_status()
    Proxy->>Real: get_status()
    Real-->>Proxy: "运行中"
    Proxy->>Proxy: _log_call("get_status", args, result)
    Proxy-->>Client: "运行中"
```

### 2.4 远程代理（Remote Proxy）—— 网络透明

**场景**：真实对象位于不同的地址空间（另一台服务器、另一个进程）。

**做法**：本地代理封装网络通信细节（序列化、传输、反序列化），让客户端感觉像是在调用本地对象。

> 本实现未包含远程代理的具体代码。Python 生态中典型的远程代理包括 RPyC、Pyro 等。

---

## 三、实现细节

### 3.1 三种代理对比

| 对比维度 | 虚拟代理 | 保护代理 | 日志代理 |
|---------|---------|---------|---------|
| **控制目标** | **何时**创建对象 | **是否**允许访问 | **如何**记录访问 |
| **横切逻辑** | 懒加载判断 | 权限校验 | 日志记录 |
| **真实对象创建时机** | 代理内按需创建 | 构造函数注入 | 构造函数注入 |
| **对客户端透明性** | 完全透明（接口一致） | 部分透明（密码参数） | 完全透明（接口一致） |
| **开闭原则** | ✅ 不修改 RealImage | ✅ 不修改 RealDoor | ✅ 不修改 RealService |
| **典型应用** | ORM 懒加载、大图预览 | API 鉴权中间件、文件权限 | AOP 日志、性能监控 |

### 3.2 `__getattr__` 通用代理

Python 的 `__getattr__` 魔术方法可以创建**通用代理**，无需为每个方法手动编写代理代码：

```python
class GenericLoggingProxy:
    def __init__(self, target):
        self._target = target
        self._logs = []

    def __getattr__(self, attr_name):
        attr = getattr(self._target, attr_name)
        if callable(attr):
            def wrapper(*args, **kwargs):
                result = attr(*args, **kwargs)
                self._logs.append({
                    "method": attr_name,
                    "args": args,
                    "result": result,
                })
                return result
            return wrapper
        return attr
```

**工作原理**：

1. 当访问 `proxy.some_method()` 时，Python 首先查找 `proxy` 自身的 `some_method` 属性
2. 如果找不到（代理没有定义该方法），Python 调用 `__getattr__("some_method")`
3. `__getattr__` 从目标对象获取真实的 `some_method` 属性
4. 如果它是可调用的（方法），包装一个日志记录函数并返回
5. 如果它是普通属性，直接返回原始值

**局限性**：

- 每次访问都会创建新的包装函数，有一定性能开销
- 无法拦截 `__dunder__` 魔术方法（Python 直接在类上查找，不走 `__getattr__`）
- 不适合需要高频调用的场景

**更完善的替代方案**：

```python
# 使用 __getattribute__ 拦截所有属性访问（包括 dunder 方法）
# 但实现更复杂，容易出错
class BetterProxy:
    def __init__(self, target):
        object.__setattr__(self, '_target', target)  # 避免递归

    def __getattribute__(self, name):
        target = object.__getattribute__(self, '_target')
        attr = getattr(target, name)
        # ... 包装逻辑
```

### 3.3 缓存代理（Caching Proxy）变体

虚拟代理的升级版：在懒加载基础上增加**结果缓存**：

```python
class CachedImageProxy(ImageProxy):
    def __init__(self, filename: str):
        super().__init__(filename)
        self._display_cache: str | None = None

    def display(self) -> str:
        if self._display_cache is not None:
            return self._display_cache + " (缓存)"
        result = super().display()
        self._display_cache = result
        return result
```

### 3.4 智能引用代理（Smart Reference Proxy）

跟踪真实对象的引用计数，在没有引用时自动释放资源：

```python
class SmartReferenceProxy:
    def __init__(self, real_obj):
        self._real = real_obj
        self._ref_count = 1

    def acquire(self):
        self._ref_count += 1

    def release(self):
        self._ref_count -= 1
        if self._ref_count == 0:
            self._real.close()  # 释放资源
            self._real = None
```

---

## 四、适用场景

| 场景 | 代理类型 | 说明 |
|------|---------|------|
| **ORM 懒加载** | 虚拟代理 | Django ORM 的 QuerySet 是懒执行的，直到遍历时才执行 SQL |
| **大图/文件预览** | 虚拟代理 | 文件管理器先显示缩略图（代理），点击时才加载原图 |
| **数据库连接池** | 虚拟代理 | 连接池返回一个代理，直到执行 SQL 时才真正获取连接 |
| **API 限流/鉴权** | 保护代理 | API Gateway 在转发请求前验证 Token、检查速率限制 |
| **文件系统权限** | 保护代理 | 操作系统对文件读/写/执行的权限检查 |
| **AOP 日志/监控** | 日志代理 | Spring AOP、Python 装饰器，在不修改业务代码的情况下添加日志 |
| **RPC / REST 客户端** | 远程代理 | gRPC stub、Feign Client，本地代理隐藏网络调用细节 |
| **CDN / 缓存** | 缓存代理 | CDN 边缘节点缓存源站内容，减少回源请求 |
| **Mock / Stub 测试** | 虚拟代理 | `unittest.mock.MagicMock` 替代真实对象参与测试 |

---

## 五、优点与缺点

### 优点

| 优点 | 说明 |
|------|------|
| **开闭原则** | 不修改真实对象即可为其添加访问控制、日志等横切关注点 |
| **单一职责** | 真实对象专注业务逻辑，代理负责横切关注点，职责清晰分离 |
| **延迟加载** | 虚拟代理避免不必要的资源消耗，提升启动速度 |
| **访问控制** | 保护代理集中管理权限逻辑，避免权限代码散落在各处 |
| **透明性** | 客户端通常不知道（也不关心）使用的是代理还是真实对象 |

### 缺点

| 缺点 | 说明 |
|------|------|
| **复杂度增加** | 引入额外的抽象层，简单场景下可能是过度设计 |
| **响应延迟** | 代理增加了一层间接调用，可能影响性能（尤其是远程代理） |
| **调试困难** | 异常堆栈中多了一层代理调用，定位问题更复杂 |
| **接口同步** | 真实对象接口变化时，代理需要同步更新（除非使用通用代理） |
| **代理地狱** | 多层代理嵌套可能导致调用链过长，难以追踪 |

---

## 六、Python 生态举例

### 6.1 `unittest.mock.MagicMock` —— 测试替身代理

标准库中最常见的代理模式应用：

```python
from unittest.mock import MagicMock

# MagicMock 是一个通用代理，可以模拟任何对象的行为
mock_db = MagicMock()
mock_db.query.return_value = [{"id": 1, "name": "Alice"}]

# 客户端代码完全不知情，正常调用
result = mock_db.query("SELECT * FROM users")
assert result == [{"id": 1, "name": "Alice"}]

# 代理记录了所有调用历史
print(mock_db.query.call_count)      # 1
print(mock_db.query.call_args)       # call('SELECT * FROM users')
```

### 6.2 Django ORM 懒查询（Lazy QuerySet）

Django ORM 的 QuerySet 是虚拟代理的经典实现：

```python
from myapp.models import User

# 创建 QuerySet 时并不执行 SQL 查询（代理行为）
qs = User.objects.filter(is_active=True).order_by("-created_at")

# 直到以下操作才真正执行数据库查询：
# 1. 迭代：
for user in qs:    # ← 此处才执行 SQL
    print(user.name)

# 2. 切片：
first_five = qs[:5]  # ← 执行 SQL: LIMIT 5

# 3. len()：
count = len(qs)       # ← 执行 SQL: SELECT COUNT(*)
```

### 6.3 `lazy_object_proxy` 库

第三方库，提供更完善的懒加载代理：

```python
import lazy_object_proxy

def load_expensive_config():
    """模拟加载耗时配置"""
    import time
    time.sleep(2)
    return {"key": "value"}

# 代理创建时配置尚未加载
config = lazy_object_proxy.Proxy(load_expensive_config)

# 第一次访问时才真正加载
print(config["key"])  # ← 这里触发 load_expensive_config()
# 后续访问使用缓存结果
print(config["key"])  # ← 直接返回缓存，不再调用工厂函数
```

### 6.4 `weakref.proxy` —— 弱引用代理

标准库 `weakref.proxy` 创建透明的弱引用代理：

```python
import weakref

class ExpensiveObject:
    def compute(self):
        return "heavy computation result"

obj = ExpensiveObject()
proxy = weakref.proxy(obj)

# 透明使用，和直接操作原对象无异
print(proxy.compute())  # "heavy computation result"

# 当原对象被回收后，代理抛出 ReferenceError
del obj
# proxy.compute()  # ReferenceError: weakly-referenced object no longer exists
```

### 6.5 标准库中的其他代理

| 模块/类型 | 代理类型 | 说明 |
|----------|---------|------|
| **`functools.lru_cache`** | 缓存代理 | 缓存函数调用结果，避免重复计算 |
| **`functools.cached_property`** | 虚拟代理 | 属性值在首次访问时计算并缓存 |
| **`contextlib.ContextDecorator`** | 保护代理 | 控制资源的获取和释放时机 |
| **`shelve`** | 虚拟代理 | 字典接口，但数据存储在磁盘文件中 |
| **`xmlrpc.client.ServerProxy`** | 远程代理 | XML-RPC 客户端代理，隐藏网络通信 |
| **`multiprocessing.managers.SyncManager`** | 远程代理 | 跨进程共享 Python 对象的代理 |

---

## 七、代理模式 vs 其他结构型模式

| 模式 | 结构相似性 | 意图区别 |
|------|-----------|---------|
| **装饰器** | 持有另一个对象的引用，实现相同接口 | 代理控制**访问**；装饰器**增强功能** |
| **适配器** | 包装一个对象，转发请求 | 代理保持接口不变；适配器**改变接口**以适配客户端 |
| **外观** | 作为中间层屏蔽内部复杂性 | 代理是一对一；外观是一对多，简化子系统接口 |
| **享元** | 都可能涉及共享/缓存 | 代理延迟创建；享元**共享实例**以减少内存 |

---

## 八、运行测试

```bash
cd /Users/katoumori/code/Learn_py/python_structure/structural/proxy
pytest test_proxy.py -v -s
```

预期输出：

```
test_proxy.py::TestVirtualProxy::test_image_not_loaded_on_creation PASSED
test_proxy.py::TestVirtualProxy::test_image_loaded_on_first_display PASSED
test_proxy.py::TestVirtualProxy::test_second_display_does_not_reload PASSED
test_proxy.py::TestVirtualProxy::test_proxy_isinstance_of_image_interface PASSED
test_proxy.py::TestProtectionProxy::test_correct_password_allows_open PASSED
test_proxy.py::TestProtectionProxy::test_wrong_password_denies_open PASSED
test_proxy.py::TestProtectionProxy::test_correct_password_allows_close PASSED
test_proxy.py::TestProtectionProxy::test_wrong_password_denies_close PASSED
test_proxy.py::TestProtectionProxy::test_access_attempts_tracks_both_success_and_failure PASSED
test_proxy.py::TestProtectionProxy::test_real_door_has_no_protection PASSED
test_proxy.py::TestProtectionProxy::test_interface_consistency PASSED
test_proxy.py::TestLoggingProxy::test_execute_is_logged PASSED
test_proxy.py::TestLoggingProxy::test_get_status_is_logged PASSED
test_proxy.py::TestLoggingProxy::test_all_calls_are_logged PASSED
test_proxy.py::TestLoggingProxy::test_logs_are_returned_as_copy PASSED
test_proxy.py::TestLoggingProxy::test_timestamp_in_log PASSED
test_proxy.py::TestLoggingProxy::test_real_service_still_works_independently PASSED
test_proxy.py::TestGenericLoggingProxy::test_proxy_logs_service_methods PASSED
test_proxy.py::TestGenericLoggingProxy::test_proxy_logs_property_access PASSED
test_proxy.py::TestGenericLoggingProxy::test_proxy_with_multiple_methods PASSED
```

---

## 九、参考与延伸

- GoF 设计模式：第 4 章 —— 结构型模式 / Proxy
- Python `unittest.mock` 官方文档 —— 测试替身的代理实现
- [lazy-object-proxy](https://github.com/ionelmc/python-lazy-object-proxy) —— 高性能懒加载代理库
- [wrapt](https://github.com/GrahamDumpleton/wrapt) —— 高质量的对象代理库，解决了许多边界情况
- [Django ORM QuerySet Are Lazy](https://docs.djangoproject.com/en/stable/topics/db/queries/#querysets-are-lazy)
