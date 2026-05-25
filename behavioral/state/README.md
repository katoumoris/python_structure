# 状态模式 (State Pattern)

## 一、模式概述

**状态模式**是一种行为型设计模式，它允许一个对象在其内部状态改变时改变它的行为，对象看起来似乎修改了它的类。

**核心思想**：将每个状态的行为封装到一个独立的状态类中，上下文（Context）维护一个指向当前状态对象的引用，并将所有与状态相关的请求委托给该对象处理。当状态发生变化时，Context 替换内部的状态对象，从而改变行为。

```
┌─────────────────┐          ┌──────────────────────┐
│   VendingMachine │─────────▶│ VendingMachineState   │
│    (Context)     │  委托     │    (State 接口)       │
│                 │          ├──────────────────────┤
│ - state          │          │ + insert_coin()       │
│ + insert_coin()  │          │ + eject_coin()        │
│ + eject_coin()   │          │ + select_item()       │
│ + select_item()  │          │ + dispense()          │
│ + dispense()     │          └──────────────────────┘
└─────────────────┘                    △
                                    ┌──┴───────────────┐
                                    │                   │
                    ┌───────────────┴──┐    ┌──────────┴──────┐
                    │  NoCoinState     │    │  HasCoinState    │
                    │  SoldState       │    │  SoldOutState    │
                    └──────────────────┘    └─────────────────┘
```

## 二、问题背景

在实际开发中，经常会遇到**对象的行为随内部状态改变而变化**的场景：

- **条件分支爆炸**：使用大量的 `if-elif-else` 或 `switch-case` 根据状态值选择不同的行为逻辑，导致代码臃肿、难以维护
- **状态迁移逻辑分散**：状态切换的条件和结果散落在各处，导致状态迁移规则不透明，难以追踪和验证
- **新增状态困难**：每增加一种新状态，需要在所有相关的方法中添加新的条件分支，违反开闭原则
- **状态一致性难保证**：状态迁移过程中如果没有原子性保证，容易出现不一致的中间状态

**经典例子——自动售货机**：

```python
# ❌ 不使用状态模式 —— 大量条件分支，难以维护
class VendingMachine:
    def insert_coin(self):
        if self.state == "no_coin":
            self.state = "has_coin"
            return "硬币已投入"
        elif self.state == "has_coin":
            return "已投入硬币"
        elif self.state == "sold":
            return "请稍候..."
        elif self.state == "sold_out":
            return "已售罄"
        # ... 每个方法都要写一遍相同的 if-elif 链
```

状态模式通过**将每种状态的行为封装到独立的类**中，彻底消除了条件分支：

```python
# ✅ 使用状态模式 —— 每种状态独立，扩展无需修改现有代码
class NoCoinState:
    def insert_coin(self):
        self.machine.set_state(self.machine.has_coin_state)
        return "硬币已投入"
```

## 三、适用场景

| 场景 | 说明 |
|------|------|
| **有限状态机 (FSM)** | 对象在有穷个状态之间迁移，每个状态下对输入事件的响应不同 |
| **工作流引擎** | 审批流程（草稿→审批中→已通过→已驳回），每个节点有不同的操作权限 |
| **订单生命周期** | 待支付→已支付→已发货→已签收→已完成/已取消，每个状态支持不同的操作 |
| **游戏角色状态** | 站立→行走→跑步→跳跃→攻击，状态间有互斥和切换规则 |
| **网络连接管理** | TCP 连接状态：CLOSED→LISTEN→SYN_SENT→ESTABLISHED→FIN_WAIT 等 |
| **UI 控件状态** | 按钮的 normal/hover/pressed/disabled 四种状态下外观和响应不同 |
| **播放器状态** | 停止→播放→暂停→缓冲，每种状态下的操作行为不同 |
| **用户会话管理** | 未登录→已登录→已过期→被锁定，不同状态下可执行的操作不同 |

## 四、状态转移图

### 4.1 自动售货机状态图

```mermaid
stateDiagram-v2
    [*] --> NoCoinState : 初始化（有库存）
    [*] --> SoldOutState : 初始化（无库存）

    NoCoinState --> HasCoinState : insert_coin()
    NoCoinState --> NoCoinState : eject_coin() / select_item() / dispense()

    HasCoinState --> NoCoinState : eject_coin()
    HasCoinState --> SoldState : select_item() [有库存]
    HasCoinState --> SoldOutState : select_item() [无库存]
    HasCoinState --> HasCoinState : insert_coin()

    SoldState --> NoCoinState : dispense() [库存 > 0]
    SoldState --> SoldOutState : dispense() [库存 == 0]
    SoldState --> SoldState : insert_coin() / eject_coin() / select_item()

    SoldOutState --> SoldOutState : insert_coin() / eject_coin() / select_item() / dispense()
    SoldOutState --> NoCoinState : refill() [管理员补货]
```

### 4.2 交通信号灯状态图

```mermaid
stateDiagram-v2
    [*] --> RedLight : 上电初始化

    RedLight --> GreenLight : tick() / 5秒后切换
    GreenLight --> YellowLight : tick() / 4秒后切换
    YellowLight --> RedLight : tick() / 2秒后切换
```

## 五、实现细节

### 5.1 状态模式 vs 条件分支

状态模式解决的核心问题是**消除基于状态的条件分支**：

| 维度 | 条件分支方式 | 状态模式 |
|------|-------------|---------|
| **代码组织** | 所有状态逻辑集中在一个类的多个方法中 | 每种状态独立成类，职责清晰 |
| **扩展性** | 新增状态需要修改所有方法 | 新增状态只需添加一个新类 |
| **状态迁移** | 迁移逻辑散落在各处，难以追踪 | 每个状态明确知道可迁移的目标状态 |
| **可测试性** | 需要模拟各种状态组合 | 每个状态类可独立单元测试 |
| **可读性** | 长 if-else 链难以阅读 | 状态名即文档，语义清晰 |
| **类型安全** | 状态通常是字符串或枚举 | 每个状态是独立类型，IDE 可追踪 |

### 5.2 Context（上下文）职责

**VendingMachine** 作为 Context 负责：

1. **持有当前状态引用**：`self._state` 指向当前的状态对象
2. **请求委托**：每个操作方法（`insert_coin()`, `eject_coin()` 等）都委托给 `self._state` 的同名方法
3. **共享数据维护**：维护库存 `_inventory`、售出计数 `_total_sold` 等跨状态共享的数据
4. **状态切换接口**：提供 `set_state()` 方法供状态对象调用，实现状态自转移

### 5.3 状态自转移（Self-Transition）

这是状态模式的核心机制——**状态对象自己决定何时以及切换到哪个状态**：

```python
class NoCoinState(VendingMachineState):
    def insert_coin(self) -> str:
        # 执行动作后，主动切换 Context 的状态
        self._machine.set_state(self._machine.has_coin_state)
        return "✅ 硬币已投入，请选择商品"
```

Context 只需要提供 `set_state()` 接口，状态对象在其中完成：
- 业务逻辑执行
- 状态迁移决策
- 调用 Context 切换状态

### 5.4 状态实例管理

状态实例可以有两种管理策略：

**本实现采用的方式 —— 预创建（静态实例）**：
- 在 Context 初始化时创建所有状态实例
- 状态切换时直接引用已存在的实例
- 优点：避免频繁创建销毁对象，状态实例可在构造时持有共享数据引用
- 适用于：状态数量固定且有限的场景

```python
class VendingMachine:
    def __init__(self):
        self.no_coin_state = NoCoinState(self)
        self.has_coin_state = HasCoinState(self)
        # ...
```

**另一种方式 —— 按需创建（动态实例）**：
- 每次切换状态时创建新的状态实例
- 优点：状态实例可以持有临时数据，切换即释放
- 适用于：状态带有大量临时上下文数据的场景

### 5.5 状态模式的两种变体

| 变体 | 谁决定状态切换 | 依赖关系 |
|------|-------------|---------|
| **状态驱动**（本实现采用） | 状态对象自身决定切换 | 状态类依赖 Context |
| **Context 驱动** | Context 根据状态方法返回值决定切换 | 状态类不依赖 Context |

状态驱动更适合状态迁移逻辑复杂的场景（状态知道"下一步去哪"），Context 驱动更适合迁移规则由外部控制的场景（如工作流引擎的规则引擎）。

## 六、优缺点

### 优点

| 优点 | 说明 |
|------|------|
| **单一职责** | 每个状态类只负责一种状态下的行为，符合单一职责原则 |
| **开闭原则** | 新增状态无需修改现有状态类和 Context，只需添加新的状态类 |
| **消除条件分支** | 用多态替代冗长的 if-else/switch-case，代码更清晰 |
| **状态迁移显式化** | 状态转移路径清晰可见，易于理解和维护 |
| **状态局部化** | 与特定状态相关的行为集中在一个类中，修改影响范围可控 |
| **可测试性** | 每个状态类可以独立进行单元测试 |

### 缺点

| 缺点 | 说明 |
|------|------|
| **类数量增加** | 每种状态需要一个类，状态较多时可能导致类爆炸 |
| **状态间耦合** | 具体状态类可能相互引用（如一个状态切换到另一个状态），增加耦合 |
| **Context 膨胀** | Context 需要暴露足够多的接口供状态类调用，可能破坏封装 |
| **过度设计** | 对于状态少、行为简单的场景，条件分支可能更直接 |
| **学习成本** | 相比简单的 if-else，团队需要理解状态模式的设计意图 |

## 七、Python 生态中的状态模式

Python 生态中有许多状态模式的实际应用：

### 7.1 Django Model 状态字段

Django 的 Model 经常配合状态机库管理对象生命周期：

```python
from django.db import models
from django_fsm import FSMField, transition

class Order(models.Model):
    # 使用 FSMField 声明状态字段
    state = FSMField(default='pending')

    @transition(field=state, source='pending', target='paid')
    def pay(self):
        """支付操作 —— 只能从 pending 迁移到 paid"""
        pass

    @transition(field=state, source='paid', target='shipped')
    def ship(self):
        """发货操作 —— 只能从 paid 迁移到 shipped"""
        pass
```

### 7.2 asyncio Task 状态

Python asyncio 中的 Task 对象本身就是状态模式的体现：

```python
import asyncio

async def main():
    task = asyncio.create_task(some_coro())

    # Task 内部状态: PENDING → RUNNING → DONE / CANCELLED
    print(task.done())    # 状态查询
    print(task.cancel())  # 状态迁移
    await task
```

Task 的状态包括：`PENDING`、`RUNNING`、`FINISHED`、`CANCELLED`，每种状态下 `cancel()`、`result()` 等方法的行为不同。

### 7.3 transitions 库

[transitions](https://github.com/pytransitions/transitions) 是 Python 最流行的有限状态机库，本质上是对状态模式的轻量级封装：

```python
from transitions import Machine

class Matter:
    pass

lump = Matter()

# 声明状态和迁移规则
states = ['solid', 'liquid', 'gas', 'plasma']
transitions = [
    {'trigger': 'melt', 'source': 'solid', 'dest': 'liquid'},
    {'trigger': 'evaporate', 'source': 'liquid', 'dest': 'gas'},
    {'trigger': 'sublimate', 'source': 'solid', 'dest': 'gas'},
    {'trigger': 'ionize', 'source': 'gas', 'dest': 'plasma'},
]

machine = Machine(lump, states=states, transitions=transitions, initial='solid')

lump.melt()       # solid → liquid
lump.evaporate()  # liquid → gas
print(lump.state) # gas
```

`transitions` 库支持：
- 条件迁移（`conditions`）
- 进入/退出状态回调（`on_enter` / `on_exit`）
- 状态图自动生成（Graphviz）
- 异步状态机
- 层级状态机（HSM）

### 7.4 TCP 连接状态（socket）

Python `socket` 模块底层连接管理是状态模式的典型应用：

```python
import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# TCP 状态机: CLOSED → (bind) → (listen) → SYN_RCVD → ESTABLISHED → ...
sock.bind(('localhost', 8080))
sock.listen(5)

conn, addr = sock.accept()  # 每个 accept 对应一次状态迁移
data = conn.recv(1024)      # 只能在 ESTABLISHED 状态接收数据
conn.close()                # ESTABLISHED → FIN_WAIT → CLOSED
```

TCP 连接有 11 种状态（CLOSED, LISTEN, SYN_SENT, SYN_RCVD, ESTABLISHED, FIN_WAIT_1, FIN_WAIT_2, CLOSE_WAIT, CLOSING, LAST_ACK, TIME_WAIT），每种状态下可以执行的系统调用不同。

### 7.5 sqlalchemy 的 Session 状态

SQLAlchemy ORM 中，对象有 transient、pending、persistent、detached、deleted 等状态，每个状态下对数据库操作的行为不同：

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

# User 对象的状态:
# transient → pending(add) → persistent(flush) → detached(expunge) → deleted(delete)
session = Session(engine)
user = User(name="Alice")  # transient 状态
session.add(user)           # pending 状态
session.flush()             # persistent 状态
session.expunge(user)       # detached 状态
```

### 7.6 enum + match-case（Python 3.10+）

对于简单的状态场景，Python 3.10+ 的结构化模式匹配提供了轻量级替代：

```python
from enum import Enum, auto

class State(Enum):
    NO_COIN = auto()
    HAS_COIN = auto()
    SOLD = auto()
    SOLD_OUT = auto()

def handle(state: State, action: str) -> State:
    match (state, action):
        case (State.NO_COIN, "insert_coin"):
            return State.HAS_COIN
        case (State.HAS_COIN, "eject_coin"):
            return State.NO_COIN
        case (State.HAS_COIN, "select_item"):
            return State.SOLD
        case _:
            return state  # 非法操作，状态不变
```

当状态数量较少且迁移规则简单时，`match-case` 是状态模式的轻量级替代方案。

## 八、运行测试

```bash
# 运行 demo
cd behavioral/state
python state.py

# 运行所有测试
pytest test_state.py -v

# 运行测试并显示 print 输出（查看状态转移过程）
pytest test_state.py -v -s

# 运行特定测试类
pytest test_state.py::TestVendingMachineInitialState -v
pytest test_state.py::TestTrafficLight -v -s
```

## 九、扩展方向

以下是可以基于当前实现进一步扩展的方向：

- **条件迁移**：为状态迁移添加守卫条件（guard conditions），如"只有金额足够才能选择商品"
- **进入/退出回调**：为每个状态添加 `on_enter()` 和 `on_exit()` 钩子，用于日志记录、统计上报
- **状态历史**：记录状态迁移历史，支持审计和回溯
- **异步状态机**：支持异步状态迁移，适配 asyncio 生态
- **层级状态机 (HSM)**：支持嵌套状态，如"播放状态"包含"正常播放"和"快进播放"子状态
- **状态持久化**：将当前状态序列化到数据库或缓存，支持断点恢复
- **可视化**：根据状态类自动生成状态转移图（配合 Graphviz 或 Mermaid）
- **并发安全**：为 Context 的状态切换加锁，保证多线程环境下的状态一致性
