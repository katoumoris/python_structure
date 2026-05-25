# 中介者模式 (Mediator Pattern)

## 一、模式概述

**中介者模式**是一种行为型设计模式，它用一个中介对象来封装一系列对象之间的交互。中介者使各对象之间不需要显式地相互引用，从而使其耦合松散，并且可以独立地改变它们之间的交互。

**核心思想**：将多对多的网状通信结构，转变为一对多的星形通信结构。所有对象只与中介者通信，由中介者负责消息路由与协调。

## 二、问题背景

### 2.1 网状交互的困境

在没有中介者的情况下，多个对象之间需要相互通信时，会形成复杂的**网状结构**（mesh topology）：

```
┌───────┐
│   A   │
└───┬───┘
    │ 直接持有 B、C、D 的引用
    ├────────┐────────┐
    ▼        ▼        ▼
┌───────┐ ┌───────┐ ┌───────┐
│   B   │ │   C   │ │   D   │
└───┬───┘ └───┬───┘ └───┬───┘
    │         │         │
每个对象都需要知道其他所有对象的存在，耦合度极高
```

**问题**：
- 对象之间相互持有引用，耦合极深
- 新增一个对象时，所有相关对象都需要修改
- 删除一个对象时，所有持有其引用的对象都可能出错
- 通信逻辑分散在各个对象中，难以维护和复用
- 单元测试困难 —— 需要构造完整的协作网络

### 2.2 中介者模式的解决方案：星形结构

引入中介者后，所有对象只与中介者通信，形成**星形结构**（star topology）：

```
         ┌─────────────┐
         │   Mediator  │  ← 唯一的协调中心
         └──┬───┬───┬──┘
            │   │   │
      ┌─────┘   │   └─────┐
      ▼         ▼         ▼
  ┌───────┐ ┌───────┐ ┌───────┐
  │   A   │ │   B   │ │   C   │  ← 同事对象之间互不知晓
  └───────┘ └───────┘ └───────┘
      同事对象只持有中介者的引用，不持有其他同事的引用
```

**优势**：
- 对象之间解耦 —— 只依赖中介者接口
- 新增/删除同事对象时，只需修改中介者，其他对象无需变动
- 通信逻辑集中在中介者，便于复用和维护
- 可以独立测试每个同事对象（mock 中介者即可）

## 三、架构拓扑图

### 3.1 改造前：网状结构 (Mesh Topology)

```mermaid
graph LR
    A((A)) --- B((B))
    A --- C((C))
    A --- D((D))
    B --- C
    B --- D
    C --- D

    style A fill:#ff6b6b,stroke:#c0392b,color:#fff
    style B fill:#ff6b6b,stroke:#c0392b,color:#fff
    style C fill:#ff6b6b,stroke:#c0392b,color:#fff
    style D fill:#ff6b6b,stroke:#c0392b,color:#fff
```

- N 个对象最多有 N×(N-1)/2 条连接
- 每个对象持有 N-1 个其他对象的引用
- 修改一个对象，可能影响所有其他对象

### 3.2 改造后：星形结构 (Star Topology)

```mermaid
graph TD
    M((Mediator<br/>中介者)) --- A((A))
    M --- B((B))
    M --- C((C))
    M --- D((D))

    style M fill:#2ecc71,stroke:#27ae60,color:#fff,stroke-width:3px
    style A fill:#3498db,stroke:#2980b9,color:#fff
    style B fill:#3498db,stroke:#2980b9,color:#fff
    style C fill:#3498db,stroke:#2980b9,color:#fff
    style D fill:#3498db,stroke:#2980b9,color:#fff
```

- N 个对象只有 N 条连接（连接到中介者）
- 每个对象只持有 1 个中介者的引用
- 修改同事对象不影响其他同事
- 新增同事只需在中介者中注册

## 四、适用场景

| 场景 | 说明 |
|------|------|
| **聊天室 / 即时通讯** | 用户发送消息不直接发给目标用户，而是发给聊天室服务器，由服务器路由 |
| **GUI 对话框间交互** | 按钮、输入框、下拉列表之间的联动，通过窗口级中介者协调 |
| **微服务编排 (Orchestration)** | API Gateway / Service Mesh 作为中介者协调各微服务之间的调用 |
| **空中交通管制 (ATC)** | 塔台作为中介者，飞机之间不直接协调，由塔台统一调度跑道 |
| **GUI 表单校验** | 多个字段之间的联动校验规则通过 Form 对象统一管理 |
| **消息中间件 / 事件总线** | Kafka / RabbitMQ / MQTT broker 作为中介者，解耦生产者与消费者 |
| **游戏中的多人对战** | 服务器作为中介者，玩家只与服务器通信，服务器同步状态 |
| **MVC 中的 Controller** | Controller 作为 View 和 Model 之间的中介者 |

## 五、类图结构

```mermaid
classDiagram
    class Mediator {
        <<abstract>>
        +send_message(sender, message, receiver)
    }

    class ConcreteMediator {
        -colleagues: dict
        +register(colleague)
        +send_message(sender, message, receiver)
    }

    class Colleague {
        <<abstract>>
        -mediator: Mediator
        +send(message, receiver)
        +receive(sender, message)
    }

    class ConcreteColleagueA {
        +send(message, receiver)
        +receive(sender, message)
    }

    class ConcreteColleagueB {
        +send(message, receiver)
        +receive(sender, message)
    }

    Mediator <|-- ConcreteMediator
    Colleague <|-- ConcreteColleagueA
    Colleague <|-- ConcreteColleagueB

    ConcreteMediator --> Colleague : manages
    Colleague --> Mediator : sends messages to
    ConcreteColleagueA ..> ConcreteColleagueB : never references directly
```

## 六、时序图

```mermaid
sequenceDiagram
    participant A as Colleague A
    participant M as Mediator
    participant B as Colleague B
    participant C as Colleague C

    Note over A,C: 广播消息流程

    A->>M: send("大家好", receiver=None)
    Note over M: 遍历所有已注册同事
    M->>B: receive("A", "大家好")
    M->>C: receive("A", "大家好")

    Note over A,C: 私聊消息流程

    A->>M: send("你好B", receiver="B")
    Note over M: 查找目标同事
    M->>B: receive("A", "你好B")
    Note over C: C 不会收到私聊消息
```

## 七、实现细节

### 7.1 核心角色

| 角色 | 职责 | 本实现中的类 |
|------|------|-------------|
| **Mediator（中介者接口）** | 定义同事对象间通信的接口 | `ChatRoom` / `AirTrafficControl` |
| **ConcreteMediator（具体中介者）** | 协调各同事对象，实现通信逻辑 | `ChatRoomImpl` / `ControlTower` |
| **Colleague（同事基类）** | 持有中介者引用，通过中介者通信 | `User` / `Aircraft` |
| **ConcreteColleague（具体同事）** | 实现自身业务逻辑 | `ChatUser` / `CommercialAircraft` |

### 7.2 消息路由策略

本实现演示了两种路由策略：

**策略一：广播 (Broadcast)** —— `receiver_name=None`
```python
# 发送给除自身外的所有已注册同事
for name, user in self._users.items():
    if name != sender_name:
        user.receive(sender_name, message)
```

**策略二：点对点 (Unicast)** —— `receiver_name="Bob"`
```python
# 仅发送给指定目标
receiver = self._users.get(receiver_name)
if receiver:
    receiver.receive(sender_name, message)
```

### 7.3 空中交通管制的调度策略

`ControlTower` 实现了带优先级的资源调度：

```python
def _process_next(self):
    # 降落优先于起飞（安全策略）
    if self._landing_queue:
        next_aircraft = self._landing_queue.pop(0)
        # ...
    elif self._takeoff_queue:
        next_aircraft = self._takeoff_queue.pop(0)
        # ...
```

- **互斥资源**：同一时刻只有一架飞机占用跑道
- **先进先出 (FIFO)**：等待队列按到达顺序处理
- **优先级**：降落优先于起飞（安全考量）

### 7.4 Mediator 与 Observer 的区别

| 维度 | 中介者模式 (Mediator) | 观察者模式 (Observer) |
|------|----------------------|----------------------|
| **通信方向** | 双向（同事 ↔ 中介者） | 单向（主题 → 观察者） |
| **耦合方式** | 同事知道中介者，中介者知道同事 | 主题不知道观察者（仅通过接口通知） |
| **控制权** | 中介者集中控制交互逻辑 | 分散——主题只负责通知，不控制响应 |
| **适用场景** | 多个对等对象之间的协调 | 一对多的状态变化通知 |
| **复杂度中心** | 中介者承载交互逻辑（上帝对象风险） | 观察者独立处理通知 |
| **典型用例** | 聊天室、ATC、GUI 对话框 | 事件监听、数据绑定、发布-订阅 |

> **经验法则**：如果对象之间的交互有明确的协作规则（如"B 收到 A 的消息后必须回复 C"），用中介者；如果只是一种"状态变了请自行处理"的通知，用观察者。

### 7.5 同事对象间的约束

一个正确实现的中介者模式中，同事对象必须满足以下约束：

```python
class ChatUser(User):
    def __init__(self, name, chat_room):
        self._chat_room = chat_room  # ✅ 持有中介者引用
        # ❌ 不持有其他同事对象的引用
        # ❌ 没有 self._other_users 这样的属性

    def send(self, message, receiver_name=None):
        self._chat_room.send_message(self, message, receiver_name)
        # ✅ 通过中介者发送，从不直接调用 other.receive()
```

**验证方法**：检查任何两个同事对象之间是否存在直接的属性引用或方法调用——如果存在，说明中介者模式实现不完整。

## 八、优缺点

### 优点

| 优点 | 说明 |
|------|------|
| **松散耦合** | 同事对象只依赖中介者接口，不依赖具体同事实现 |
| **集中控制** | 交互逻辑集中在中介者中，修改交互规则只需改一处 |
| **开闭原则** | 新增同事类无需修改现有同事代码，只需在中介者中注册 |
| **简化协议** | 从多对多降维到一对多，通信复杂度从 O(N²) 降为 O(N) |
| **易于测试** | 每个同事可以独立测试（mock 中介者），中介者也可以独立测试 |
| **可重用性** | 同事对象可以被不同中介者复用 |

### 缺点

| 缺点 | 说明 |
|------|------|
| **上帝对象风险** | 中介者可能因过度集中交互逻辑而变得臃肿、难以维护 |
| **性能瓶颈** | 所有通信经过中介者，高并发下中介者可能成为瓶颈 |
| **间接性开销** | 增加了调用层级，简单的通信也要经过中介者 |
| **调试困难** | 交互逻辑集中在中介者中，出错时需要回溯完整的消息链 |
| **过度设计** | 对象间交互简单时不建议使用，会引入不必要的复杂度 |

### 如何缓解"上帝对象"问题

1. **拆分子中介者**：将不同领域的交互逻辑拆分到不同的中介者中（例如：UI 中介者和业务中介者分离）
2. **职责限定**：中介者只做"路由"和"编排"，不包含具体业务逻辑
3. **事件总线模式**：用事件总线替代庞大中介者，每个同事订阅感兴趣的事件
4. **定期重构**：当中介者超过一定规模时，主动拆分为多个子中介者

## 九、Python 生态中的中介者模式

### 9.1 Django Forms —— 字段校验协调

Django 的 Form/Clean 机制是典型的中介者模式应用。多个字段之间存在联动校验规则，由 Form 对象协调：

```python
from django import forms

class OrderForm(forms.Form):
    product = forms.CharField()
    quantity = forms.IntegerField()
    coupon = forms.CharField(required=False)

    def clean(self):
        # Form 作为中介者，协调多个字段的联动校验
        cleaned_data = super().clean()
        product = cleaned_data.get('product')
        coupon = cleaned_data.get('coupon')

        if coupon and product != 'eligible_product':
            # 两个字段之间的交互规则，由 Form 统一管理
            raise forms.ValidationError('该优惠券不适用于所选商品')
        return cleaned_data
```

### 9.2 asyncio Event Loop —— 协程调度中介者

`asyncio` 的事件循环本质上是协程任务之间的中介者：

```python
import asyncio

async def task_a():
    await asyncio.sleep(1)
    print("Task A done")

async def task_b():
    await asyncio.sleep(2)
    print("Task B done")

async def main():
    # Event Loop 作为中介者，协调多个协程的执行顺序
    # 协程之间不直接通信，完全由 event loop 调度
    await asyncio.gather(task_a(), task_b())

asyncio.run(main())
```

### 9.3 MQTT Broker —— 物联网设备的中介者

MQTT broker 是 IoT 领域最经典的中介者模式实现。传感器、执行器之间从不直接通信，所有消息经过 broker 路由：

```python
import paho.mqtt.client as mqtt

# Broker 充当中介者 —— 设备只连接 broker，不直连其他设备
def on_message(client, userdata, msg):
    print(f"收到消息 [{msg.topic}]: {msg.payload}")

client = mqtt.Client("sensor_001")
client.on_message = on_message
client.connect("mqtt-broker.local", 1883)

# 通过 topic 发布消息，broker 负责路由给订阅者
client.publish("home/livingroom/temperature", "25.5")
client.subscribe("home/livingroom/light/command")
```

### 9.4 Celery + Redis —— 异步任务编排

Celery 的 task + queue 架构将 worker 之间的通信完全委托给消息队列（中介者）：

```python
from celery import Celery, chain, group

app = Celery('tasks', broker='redis://localhost:6379/0')

@app.task
def fetch_data(source):
    return f"数据来自 {source}"

@app.task
def process_data(data):
    return f"已处理: {data}"

@app.task
def save_result(result):
    print(f"保存: {result}")

# 链式编排 —— Redis broker 作为中介者协调任务流转
# 各任务互不知道彼此存在，只与 broker 交互
workflow = chain(
    fetch_data.s('数据库'),
    process_data.s(),
    save_result.s(),
)
workflow.apply_async()
```

### 9.5 Flask / FastAPI 中间件链

中间件/拦截器链也是中介者模式的变体：Request 经过一系列中间件处理，每个中间件只与框架核心交互：

```python
from fastapi import FastAPI, Request

app = FastAPI()

@app.middleware("http")
async def auth_middleware(request: Request, call_next):
    # 每个中间件只与框架核心（中介者）交互
    # 中间件之间互不知晓
    token = request.headers.get("Authorization")
    if token:
        request.state.user = verify_token(token)
    response = await call_next(request)
    return response

@app.middleware("http")
async def log_middleware(request: Request, call_next):
    import time
    start = time.time()
    response = await call_next(request)
    print(f"{request.url} 耗时 {time.time() - start:.2f}s")
    return response
```

### 9.6 Redis Pub/Sub —— 发布-订阅作为中介者

```python
import redis

r = redis.Redis(host='localhost', port=6379)

# 发布者不知道谁在听，订阅者不知道谁在发
# Redis 作为中介者负责消息路由

# 订阅者 1
def subscriber1():
    pubsub = r.pubsub()
    pubsub.subscribe('news')
    for msg in pubsub.listen():
        print(f"订阅者1收到: {msg}")

# 订阅者 2
def subscriber2():
    pubsub = r.pubsub()
    pubsub.subscribe('news')
    for msg in pubsub.listen():
        print(f"订阅者2收到: {msg}")

# 发布者 —— 只连接 Redis，不知道订阅者是谁
r.publish('news', '重大通知！')
```

## 十、运行测试

```bash
# 运行 demo
cd behavioral/mediator
python mediator.py

# 运行所有测试
pytest test_mediator.py -v

# 运行测试并显示 print 输出
pytest test_mediator.py -v -s

# 运行特定测试类
pytest test_mediator.py::TestPrivateMessage -v -s
pytest test_mediator.py::TestAirTrafficControl -v -s
```

## 十一、扩展方向

以下是可以基于当前实现进一步扩展的方向：

- **多个聊天室**：一个用户同时加入多个聊天室，每个聊天室是独立的中介者实例
- **消息持久化**：中介者将消息写入数据库，支持离线消息和历史记录
- **权限管理**：中介者中添加频道权限（管理员/普通用户只读等）
- **消息过滤**：中介者中对敏感词进行过滤
- **ATC 紧急处理**：增加 Mayday 信号优先级，插队处理紧急降落
- **分布式中介者**：用 Redis Pub/Sub 或 Kafka 实现跨进程的中介者
- **中介者监控**：记录消息流转的完整链路，支持链路追踪和性能分析
