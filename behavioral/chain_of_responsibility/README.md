# 责任链模式（Chain of Responsibility Pattern）

## 问题背景

在现实业务中，很多场景需要**多级审批**：员工提交费用报销，组长审批 1000 元以内，经理审批 5000 元以内，总监审批 20000 元以内，超过的由 CEO 审批。如果每级审批逻辑硬编码在客户端，客户端就需要了解完整的审批层级结构，导致**请求发送者与接收者之间紧密耦合**。

类似的问题还出现在前端开发的**事件冒泡**中：点击一个按钮，事件从按钮本身开始，逐级向上传递到父元素、祖父元素，直到有元素处理该事件或到达文档根节点。

责任链模式的核心思想是：**将多个处理器对象连成一条链，请求沿链传递，直到有处理器处理它为止**。这样：
- 请求发送者不需要知道谁会处理请求
- 处理器的顺序可以动态调整
- 新增处理器不影响已有代码

## 适用场景

- **多级审批流**：费用报销、请假审批、合同签署等需要多级审批的业务流程
- **中间件管道**：Web 框架中请求经过多个中间件依次处理（认证 → 日志 → 限流 → 路由）
- **异常处理链**：try-catch 的多层 catch 块，从具体异常到通用异常逐级匹配
- **事件冒泡**：GUI 或前端框架中事件从子元素向父元素传播
- **过滤器链**：Servlet Filter、Spring Interceptor 等请求过滤链
- **日志处理链**：logging 模块的多个 Handler 依次尝试处理日志

## 架构图

```mermaid
sequenceDiagram
    participant Client as 客户端
    participant TL as 王组长<br/>(<= ¥1000)
    participant Mgr as 李经理<br/>(<= ¥5000)
    participant Dir as 张总监<br/>(<= ¥20000)
    participant CEO as 陈总<br/>(任意金额)

    Note over Client,CEO: 场景一：¥800 办公用品采购（组长审批）

    Client->>TL: 提交审批 ¥800
    TL-->>Client: ✓ 审批通过（组长处理）

    Note over Client,CEO: 场景二：¥3000 部门团建（经理审批）

    Client->>TL: 提交审批 ¥3000
    TL->>Mgr: ↪ 超过权限，转交上级
    Mgr-->>Client: ✓ 审批通过（经理处理）

    Note over Client,CEO: 场景三：¥15000 服务器采购（总监审批）

    Client->>TL: 提交审批 ¥15000
    TL->>Mgr: ↪ 超过权限，转交上级
    Mgr->>Dir: ↪ 超过权限，转交上级
    Dir-->>Client: ✓ 审批通过（总监处理）

    Note over Client,CEO: 场景四：¥50000 办公室装修（CEO 审批）

    Client->>TL: 提交审批 ¥50000
    TL->>Mgr: ↪ 超过权限，转交上级
    Mgr->>Dir: ↪ 超过权限，转交上级
    Dir->>CEO: ↪ 超过权限，转交上级
    CEO-->>Client: ✓ 审批通过（CEO 处理）
```

## 实现细节

### 核心结构：链表

```python
class Approver(ABC):
    def __init__(self, name: str):
        self._next: Optional["Approver"] = None  # 指向下一个审批者

    def set_next(self, handler: "Approver") -> "Approver":
        self._next = handler
        return handler  # 返回 handler 支持链式调用

    def handle(self, request):
        if self._handle_internal(request):
            return f"{self.name} 审批通过"
        elif self._next is not None:
            return self._next.handle(request)  # 传递给下一个
        else:
            return None  # 链结束，无人能处理
```

每个 `Approver` 持有指向下一个 `Approver` 的引用（`_next`），形成**单向链表**。当自身无法处理时，调用 `self._next.handle(request)` 将请求传递下去。

### 链式构建

```python
team_leader.set_next(manager).set_next(director).set_next(ceo)
```

`set_next()` 返回传入的 handler，使得构建链时可以流畅地链式调用。

### 提前终止 vs 全链执行

| 模式 | 描述 | 适用场景 |
|---|---|---|
| **提前终止**（本示例） | 请求被一个处理器处理后即停止传递 | 审批流、异常处理 |
| **全链执行** | 请求经过链中所有处理器，每个都执行 | 中间件管道、过滤器链 |

本实现采用**提前终止**模式：

```python
if result is not None:
    return ...              # 处理成功，立即返回，不再传递
elif self._next is not None:
    return self._next.handle(request)  # 无法处理，继续传递
```

若要改为**全链执行**模式，只需移除提前返回，改为：

```python
def handle(self, request):
    self._handle_internal(request)  # 每个处理器都执行
    if self._next is not None:
        self._next.handle(request)  # 继续传递
```

### Pythonic 协程方式

除了经典 OOP 实现，本示例还提供了基于 Python 生成器的**协程（coroutine）方式**：

```python
def coroutine_approver(max_amount, name):
    while True:
        request = yield           # 等待接收请求
        if request.amount <= max_amount:
            yield f"{name} 审批通过"  # 返回处理结果
        else:
            yield False            # 返回无法处理标志
```

协程方式的优点：
- **避免类继承**：每个审批者就是一个生成器函数
- **代码更紧凑**：不需要为每种审批者创建子类
- **启动直观**：通过 `next(coro)` 将协程推进到第一个 `yield`

### 角色对应

| GoF 角色 | 本示例中的类 | 职责 |
|---|---|---|
| Handler | `Approver`（抽象类） | 定义处理请求的接口，持有后继引用 |
| ConcreteHandler | `TeamLeader`, `Manager`, `Director`, `CEO` | 实现具体处理逻辑 |
| Client | 调用 `handle()` 的代码 | 向链的第一个处理器提交请求 |

## 优点

- **解耦发送者与接收者**：客户端只需将请求交给链的入口，无需关心最终由谁处理
- **动态组合链**：可以在运行时灵活调整处理器的顺序和组成（如跳过请假人员）
- **符合开闭原则**：新增处理器只需创建新的 ConcreteHandler 并插入链中，无需修改已有代码
- **简化对象职责**：每个处理器只需关心自己能处理的范围，不处理的传递给下一个
- **自然的优先级系统**：链的顺序天然形成优先级

## 缺点

- **可能未被处理**：如果链的末端没有设置兜底处理器，请求可能无人处理而丢失
- **调试困难**：请求在链中传递时，追踪其路径需要额外的日志
- **性能开销**：长链传递会带来一定的性能损耗（但通常可忽略）
- **责任不明确**：请求发出后，发送者不知道请求最终状态，不适合需要同步确认结果的场景

## Python 生态举例

### 1. Django / Flask 中间件

Web 框架中最经典的责任链模式应用：

```python
# Django 中间件 — 请求沿中间件链依次处理
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",      # 安全处理
    "django.contrib.sessions.middleware.SessionMiddleware", # Session 处理
    "django.middleware.common.CommonMiddleware",           # 通用处理
    "django.middleware.csrf.CsrfViewMiddleware",           # CSRF 校验
    "django.contrib.auth.middleware.AuthenticationMiddleware",  # 身份认证
    "django.contrib.messages.middleware.MessageMiddleware",     # 消息处理
]
```

每个中间件处理完请求后，决定是否继续传递给下一个。如果某个中间件（如认证中间件）拒绝请求，后续中间件不会被调用。

### 2. logging 模块的 Handler 链

Python 标准库 `logging` 模块实现了**全链执行**模式的责任链：

```python
import logging

logger = logging.getLogger("app")
logger.setLevel(logging.DEBUG)

# 添加多个 Handler，每个都会处理日志
logger.addHandler(logging.StreamHandler())       # 输出到控制台
logger.addHandler(logging.FileHandler("app.log")) # 写入文件
logger.addHandler(logging.handlers.SMTPHandler(   # 发送邮件
    mailhost="smtp.example.com",
    fromaddr="app@example.com",
    toaddrs=["admin@example.com"],
    subject="Application Error"
))

logger.error("Something went wrong")
# ↑ 这条日志会被所有 Handler 处理：控制台输出 + 文件写入 + 邮件发送
```

不同于本示例的"提前终止"模式，logging 采用的是"全链执行"：每条日志都会被所有 Handler 依次处理。同时 logging 也支持按日志级别过滤（类似责任链中的条件判断）。

### 3. pytest 插件链

pytest 的插件系统也是责任链模式的一个变体：

```python
# conftest.py — 多个 pytest hook 形成处理链
def pytest_collection_modifyitems(config, items):
    """修改收集到的测试项 — 用 marker 给测试打标签"""
    for item in items:
        if "slow" in item.keywords:
            item.add_marker(pytest.mark.slow)
```

pytest 的每个 hook 都相当于链中的一个处理器，框架依次调用已注册的 hook 函数。区别在于 pytest 的 hook 链中**所有处理器都会被执行**（除非某个 hook 显式停止），而非提前终止。

### 4. werkzeug 中间件

Flask 底层使用的 werkzeug 库也使用了责任链模式处理中间件：

```python
from werkzeug.wrappers import Request, Response
from werkzeug.middleware.dispatcher import DispatcherMiddleware

# 每个中间件在处理后决定是否传递
class AuthMiddleware:
    def __init__(self, app):
        self.app = app

    def __call__(self, environ, start_response):
        if not self._authenticated(environ):
            return Response("Unauthorized", status=401)(environ, start_response)
        return self.app(environ, start_response)  # 传递给下一个
```
