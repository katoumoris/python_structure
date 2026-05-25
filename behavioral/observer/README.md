# 观察者模式 (Observer Pattern)

## 一、模式概述

**观察者模式**是一种行为型设计模式，它定义了对象之间的一对多依赖关系，当一个对象（Subject）的状态发生变化时，所有依赖于它的对象（Observer）都会得到通知并自动更新。

**核心思想**：将"状态持有者"与"状态消费者"解耦，Subject 不关心谁在观察自己，Observer 不关心谁来触发更新，双方只通过统一的接口交互。

## 二、问题背景

在软件开发中，**一对多依赖通知**是一个出现频率极高的问题：

```
┌──────────────┐     ┌──────────────┐
│   气象站      │────▶│  当前状况面板  │
│  (数据源)    │────▶│  统计面板      │
│              │────▶│  预报面板      │
│  一个 Subject │     │  多个 Observer  │
└──────────────┘     └──────────────┘
```

如果在 Subject 内部硬编码对每个 Observer 的调用：

```python
class WeatherStation:
    def measurements_changed(self):
        # ❌ 紧密耦合：每增加一个面板都要修改气象站代码
        self.current_display.update(self.temp, self.humidity, self.pressure)
        self.stats_display.update(self.temp, self.humidity, self.pressure)
        self.forecast_display.update(self.temp, self.humidity, self.pressure)
        # 新增面板？改代码！移除面板？改代码！
```

观察者模式解决了这个问题：

```python
class WeatherStation:
    def __init__(self):
        self._observers = []

    def measurements_changed(self):
        # ✅ 解耦：遍历观察者列表，统一调用 update()
        for observer in self._observers:
            observer.update(self.temp, self.humidity, self.pressure)
```

## 三、适用场景

| 场景 | 说明 |
|------|------|
| **事件系统** | GUI 按钮点击、窗口关闭等事件，多个监听器响应同一事件 |
| **数据绑定** | MVVM 框架中 ViewModel 属性变化自动更新 View（如 Vue 的响应式系统） |
| **发布-订阅** | 消息队列、事件总线：发布者与订阅者通过 Topic 解耦 |
| **实时监控** | 传感器数据变化自动触发告警、日志、仪表盘更新 |
| **股票行情** | 股价变化同时推送到多个终端、App、邮件 |
| **游戏开发** | 玩家状态变化（血量、分数）通知 UI、音效、成就系统 |
| **缓存失效** | 数据更新时通知所有缓存层刷新 |

## 四、架构时序图

```mermaid
sequenceDiagram
    participant Client as 客户端 (Client)
    participant Subject as 被观察者<br/>(WeatherStation)
    participant DisplayA as 当前状况面板<br/>(CurrentConditionsDisplay)
    participant DisplayB as 统计面板<br/>(StatisticsDisplay)
    participant DisplayC as 预报面板<br/>(ForecastDisplay)

    Client->>Subject: attach(display_a)
    Client->>Subject: attach(display_b)
    Client->>Subject: attach(display_c)

    Note over Client,DisplayC: --- 推模型通知流程 ---

    Client->>Subject: set_measurements(28°C, 55%, 1012hPa)
    Subject->>Subject: 更新内部状态
    Subject->>Subject: notify()

    par 同步遍历通知
        Subject->>DisplayA: update(28, 55, 1012)
        DisplayA->>DisplayA: 保存温度、刷新显示
    and
        Subject->>DisplayB: update(28, 55, 1012)
        DisplayB->>DisplayB: 记录样本、计算统计
    and
        Subject->>DisplayC: update(28, 55, 1012)
        DisplayC->>DisplayC: 比较气压、预测趋势
    end

    Note over Client,DisplayC: --- 注销观察者 ---

    Client->>Subject: detach(display_a)
    Subject->>Subject: 从通知列表移除 display_a

    Client->>Subject: set_measurements(22°C, 90%, 1007hPa)
    Subject->>Subject: notify()

    par display_a 不再收到通知
        Subject-->>DisplayB: update(22, 90, 1007)
        Subject-->>DisplayC: update(22, 90, 1007)
    end
```

## 五、类图结构

```mermaid
classDiagram
    class Subject {
        <<abstract>>
        +attach(observer)
        +detach(observer)
        +notify()
    }

    class Observer {
        <<abstract>>
        +update(temperature, humidity, pressure)
    }

    class WeatherStation {
        -observers: list[Observer]
        -temperature: float
        -humidity: float
        -pressure: float
        +attach(observer)
        +detach(observer)
        +notify()
        +set_measurements(t, h, p)
    }

    class CurrentConditionsDisplay {
        -temperature: float
        -humidity: float
        +update(t, h, p)
        -display()
    }

    class StatisticsDisplay {
        -temperatures: list[float]
        +update(t, h, p)
        +sample_count: int
        +average_temperature: float
        -display()
    }

    class ForecastDisplay {
        -last_pressure: float
        -current_pressure: float
        +update(t, h, p)
        +current_pressure: float
        -display()
    }

    Subject <|-- WeatherStation
    Observer <|-- CurrentConditionsDisplay
    Observer <|-- StatisticsDisplay
    Observer <|-- ForecastDisplay

    WeatherStation --> Observer : notifies *

    class PullWeatherStation {
        -observers: list[PullObserver]
        -temperature: float
        -humidity: float
        -pressure: float
        -wind_speed: float
        +attach(observer)
        +detach(observer)
        +notify()
        +set_measurements()
    }

    class PullObserver {
        <<abstract>>
        +update(subject)
    }

    class PullTemperatureDisplay {
        -temperature: float
        +update(subject)
        +temperature: float
    }

    class PullWindDisplay {
        -wind_speed: float
        +update(subject)
        +wind_speed: float
    }

    Subject <|-- PullWeatherStation
    PullObserver <|-- PullTemperatureDisplay
    PullObserver <|-- PullWindDisplay
    PullWeatherStation --> PullObserver : notifies *

    class EventSubject {
        -callbacks: list[Callable]
        +subscribe(callback)
        +unsubscribe(callback)
        +notify()
        +set_measurements()
    }

    class SimpleEventSystem {
        -events: dict[str, list[Callable]]
        +on(event_name, callback)
        +off(event_name, callback)
        +emit(event_name, *args, **kwargs)
        +clear()
        +listener_count(event_name)
    }
```

## 六、实现细节

### 6.1 推模型 vs 拉模型

两种通知策略各有优劣，选择合适的模型取决于具体场景：

```
┌─────────────────────────────────────────────────────────────────┐
│                        推模型 (Push)                            │
│                                                                 │
│  Subject ──[temp, humidity, pressure]──▶ Observer              │
│          将所有数据打包推送                                    │
│                                                                 │
│  优点：Observer 无需持有 Subject 引用，耦合度更低              │
│  优点：数据随通知一次性到达，不需要二次查询                    │
│  缺点：Observer 被迫接收所有字段，即使只关心其中一个           │
│  适用：Observer 需要的数据集合大致相同                        │
├─────────────────────────────────────────────────────────────────┤
│                        拉模型 (Pull)                            │
│                                                                 │
│  Subject ──[状态已变化]──▶ Observer                            │
│  Observer ──[我要温度]──▶ Subject.temperature                  │
│          主动按需拉取                                          │
│                                                                 │
│  优点：Observer 只获取自已关心的字段，减少不必要的数据传输     │
│  优点：Subject 新增字段无需修改已有 Observer                   │
│  缺点：Observer 需要持有 Subject 引用，耦合度更高              │
│  缺点：需要多次方法调用才能获取全部所需数据                    │
│  适用：Observer 各自关心的数据字段不同                         │
└─────────────────────────────────────────────────────────────────┘
```

**推模型示例（Python）**：

```python
class WeatherStation(Subject):
    def notify(self):
        # Subject 主动将数据推送给 Observer
        for observer in self._observers:
            observer.update(self._temperature, self._humidity, self._pressure)

class CurrentConditionsDisplay(Observer):
    def update(self, temperature, humidity, pressure):
        # 被动接收所有三个字段（可能只关心温度和湿度）
        self._temperature = temperature
        self._humidity = humidity
        self._display()
```

**拉模型示例（Python）**：

```python
class PullWeatherStation(Subject):
    def notify(self):
        # Subject 只告知"状态变化"，把自身引用传给 Observer
        for observer in self._observers:
            observer.update(self)

class PullTemperatureDisplay(PullObserver):
    def update(self, subject):
        # Observer 主动从 Subject 拉取自己关心的字段
        self._temperature = subject.temperature  # 只拉温度
        # 忽略 humidity, pressure, wind_speed
```

### 6.2 同步通知 vs 异步通知

本实现采用**同步通知**（遍历 observer 列表逐个调用 `update()`），这是最直观的方式，但需要注意：

| 通知方式 | 优点 | 缺点 | 适用场景 |
|----------|------|------|----------|
| **同步** | 实现简单，通知顺序确定 | Observer 耗时操作会阻塞 Subject | 通知逻辑轻量、需要严格顺序 |
| **异步** | 不阻塞 Subject，吞吐量高 | 顺序不确定，错误处理复杂 | Observer 可能耗时或数量大 |

同步通知中的注意事项：
- 某个 Observer 抛出异常会中断后续通知 → 可用 `try/except` 包裹
- 遍历期间不能修改 `_observers` 列表（否则 `RuntimeError`）→ 遍历副本或使用队列延迟处理
- Observer 的 `update()` 中不应再触发 `attach()`/`detach()` → 容易造成死循环或状态不一致

### 6.3 Pythonic 回调风格

Python 作为动态语言，不需要严格定义 `Observer` 接口类即可实现观察者模式。利用一等函数特性，任何可调用对象都可以成为"观察者"：

```python
class EventSubject:
    def __init__(self):
        self._callbacks: list[Callable] = []

    def subscribe(self, callback: Callable):
        """注册任意可调用对象"""
        self._callbacks.append(callback)

    def notify(self):
        for cb in self._callbacks:
            cb(self._data)

# ── 使用方式 ──
subject = EventSubject()

# 注册普通函数
def log(data):
    print(f"日志: {data}")

subject.subscribe(log)

# 注册 lambda（注意：lambda 无法从外部卸载）
subject.subscribe(lambda data: save_to_db(data))

# Subject 状态变化
subject.notify()
```

**局限性**：lambda 匿名函数无法从外部 `unsubscribe()`（没有引用），因此生产环境建议使用具名函数或方法的弱引用。

### 6.4 简单事件系统（Event Bus）

基于字典的多事件类型系统，本质上是一个**进程内发布-订阅总线**：

```python
class SimpleEventSystem:
    def __init__(self):
        self._events: dict[str, list[Callable]] = {}

    def on(self, event_name: str, callback: Callable):
        if event_name not in self._events:
            self._events[event_name] = []
        self._events[event_name].append(callback)

    def emit(self, event_name: str, *args, **kwargs):
        for cb in self._events.get(event_name, []):
            cb(*args, **kwargs)
```

与经典观察者模式的区别：
- 经典模式：Observer 直接注册到 Subject，一个 Subject 对应一类事件
- 事件系统：回调按事件名分组注册到总线，一个总线管理多类事件
- 事件系统更适合跨模块通信：模块 A 只 `emit()`，模块 B 只 `on()`，互不知晓对方存在

## 七、优缺点

### 优点

| 优点 | 说明 |
|------|------|
| **松耦合** | Subject 只知道 Observer 接口，不关心具体实现；新增 Observer 无需修改 Subject |
| **一对多通知** | Subject 状态变化一次，自动广播给所有观察者 |
| **开闭原则** | 新增观察者只需实现 Observer 接口并注册，现有代码零改动 |
| **运行时订阅** | 可以在运行时动态添加或移除观察者，灵活性极高 |
| **广播通信** | 无需建立点对点连接，一个状态变化自动扩散到所有依赖方 |

### 缺点

| 缺点 | 说明 |
|------|------|
| **内存泄漏风险** | ⚠️ 观察者使用完毕后若未调用 `detach()`，Subject 持有其强引用，导致 GC 无法回收 |
| **通知顺序不可控** | 观察者之间可能产生隐式的执行顺序依赖，需额外设计优先级机制 |
| **级联更新** | Observer 的 `update()` 中修改 Subject 状态，可能触发链式更新甚至无限循环 |
| **性能开销** | 大量观察者时，同步通知会显著延迟 Subject 的状态更新 |
| **调试困难** | 异步通知或事件总线中，状态变化和 Observer 执行的因果关系不直观 |

**内存泄漏示例与解决方案**：

```python
# ❌ 潜在内存泄漏：Observer 忘记注销
class Dashboard:
    def __init__(self, station):
        self.station = station
        station.attach(self)  # 注册自己
    # 当 Dashboard 对象不再使用时，如果未调用 station.detach(self)，
    # WeatherStation._observers 列表仍然持有 Dashboard 的强引用
    # → Dashboard 无法被 GC 回收 → 内存泄漏！

# ✅ 解决方案 1：显式注销（需要调用方遵守约定）
class Dashboard:
    def close(self):
        self.station.detach(self)

# ✅ 解决方案 2：弱引用（Pythonic，推荐）
import weakref

class SafeSubject:
    def __init__(self):
        self._observers: list[weakref.ref] = []

    def attach(self, observer):
        self._observers.append(weakref.ref(observer))

    def notify(self):
        dead = []
        for ref in self._observers:
            obs = ref()
            if obs is not None:
                obs.update(self._data)
            else:
                dead.append(ref)
        for ref in dead:
            self._observers.remove(ref)  # 清理已销毁的观察者
```

## 八、Python 生态中的观察者模式

观察者模式是 Python 生态中最普遍存在的行为模式之一，大量框架和库内建了该模式的实现。

### 8.1 Qt/PySide/PyQt — Signal & Slot

Qt 的 signal/slot 机制是观察者模式在 GUI 框架中的经典实现，信号发出者（类似 Subject）和槽函数（类似 Observer）完全解耦：

```python
from PySide6.QtCore import QObject, Signal

class Counter(QObject):
    value_changed = Signal(int)  # 定义一个信号（类似 Subject.notify）

    def __init__(self):
        super().__init__()
        self._value = 0

    def increment(self):
        self._value += 1
        self.value_changed.emit(self._value)  # 触发信号

counter = Counter()
counter.value_changed.connect(lambda v: print(f"新值: {v}"))  # 连接槽
counter.increment()  # 输出: 新值: 1
```

### 8.2 Blinker — 进程内信号库

`blinker` 是 Flask 团队维护的轻量级信号库，提供命名信号和弱引用支持：

```python
from blinker import signal

# 创建一个命名信号
user_registered = signal("user-registered")

# 注册观察者（支持弱引用，自动避免内存泄漏）
@user_registered.connect_via(sender="auth")
def send_welcome_email(sender, **kwargs):
    user = kwargs["user"]
    print(f"发送欢迎邮件给 {user.email}")

# Subject 触发通知
user_registered.send("auth", user=new_user)
```

### 8.3 Django Signals — 模型生命周期信号

Django 的 signals 模块是观察者模式在 Web 框架中的典范，允许在模型生命周期的各个阶段注册回调：

```python
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User

# 观察者：用户创建后自动创建关联的 Profile
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
        print(f"为用户 {instance.username} 创建了 Profile")

# Django 内部在 User.save() 后自动触发 post_save 信号
# user.save() → User 不需要知道 Profile 的存在
```

### 8.4 `logging.handlers` — 日志 Handler 链

Python 标准库 `logging` 本身就是观察者模式的实现：Logger 是 Subject，Handler 是 Observer：

```python
import logging

logger = logging.getLogger("myapp")
logger.setLevel(logging.INFO)

# 注册观察者（Handler）
console_handler = logging.StreamHandler()  # Observer: 输出到控制台
file_handler = logging.FileHandler("app.log")  # Observer: 写入文件

logger.addHandler(console_handler)
logger.addHandler(file_handler)

# Subject 发出日志 → 所有 Handler 收到通知
logger.info("应用启动")  # 同时写入控制台和文件
```

### 8.5 RxPy (ReactiveX for Python) — 响应式编程

`RxPy` 将观察者模式推向了极致，Observable（可观察对象）和 Observer 构成数据流管道：

```python
import rx
from rx import operators as ops

# Observable: 温度传感器数据流 (Subject)
temperature_stream = rx.from_iterable([25, 27, 30, 32, 28, 26])

# Observer 链：过滤 + 转换 + 订阅
temperature_stream.pipe(
    ops.filter(lambda t: t > 28),       # 只关心高温
    ops.map(lambda t: f"⚠️ 高温: {t}°C"),  # 格式化
).subscribe(
    on_next=lambda msg: print(msg),     # Observer.on_next
    on_error=lambda e: print(f"错误: {e}"),
    on_completed=lambda: print("数据流结束")
)
# 输出:
# ⚠️ 高温: 30°C
# ⚠️ 高温: 32°C
# 数据流结束
```

### 8.6 `concurrent.futures` — Future 的回调通知

`Future.add_done_callback()` 是观察者模式的异步版本：Future 完成时通知所有注册的回调：

```python
from concurrent.futures import ThreadPoolExecutor

def compute():
    return sum(range(10_000_000))

with ThreadPoolExecutor() as pool:
    future = pool.submit(compute)  # Subject
    future.add_done_callback(lambda f: print(f"计算结果: {f.result()}"))
    # ↑ Observer: Future 完成后自动调用

# Future 内部在计算完成后遍历所有 callback 并调用它们
```

### 8.7 各实现对比总结

| 库/框架 | 粒度 | 弱引用 | 异步 | 使用场景 |
|---------|------|--------|------|----------|
| **Qt Signal/Slot** | 信号级 | 否 | 跨线程 | GUI 事件处理 |
| **Blinker** | 命名信号 | ✅ 可选 | 否 | Web 应用内部事件 |
| **Django Signals** | 信号类 + sender | 否 | 否 | ORM 模型生命周期 |
| **logging Handlers** | Logger 级 | 内部管理 | 否 | 日志分发 |
| **RxPy** | Observable 对象 | 自动 | ✅ | 响应式数据流 |
| **本实现** | Subject 级 | 手动实现 | 否 | 学习与轻量级应用 |

## 九、运行测试

```bash
# 运行 demo
cd behavioral/observer
python observer.py

# 运行所有测试
pytest test_observer.py -v

# 运行测试并显示 print 输出
pytest test_observer.py -v -s

# 运行特定测试类
pytest test_observer.py::TestPushModelBasic -v
pytest test_observer.py::TestWeatherStationIntegration -v -s
```

## 十、扩展方向

以下是可以基于当前实现进一步扩展的方向：

- **弱引用支持**：使用 `weakref.ref` 自动清理已销毁的 Observer，防止内存泄漏
- **通知优先级**：为 Observer 赋予优先级，按优先级顺序通知
- **异步通知**：使用 `asyncio` 或线程池实现非阻塞通知
- **事件过滤器**：Observer 可以声明只接收特定条件的事件（如"温度 > 30°C 时才通知我"）
- **条件订阅**：支持 `subscribe_if(condition, callback)`，只在满足条件时触发回调
- **通知合并**：短时间内多次状态变化合并为一次通知（debounce/throttle）
- **线程安全**：添加锁保护 `_observers` 列表，支持多线程环境下的并发注册/通知
