# 命令模式 (Command Pattern)

## 一、模式概述

**命令模式**是一种行为型设计模式，它将一个请求（操作）封装为一个独立的对象，从而使你可以用不同的请求对客户端进行参数化、对请求进行排队或记录日志，以及支持可撤销的操作。

**核心思想**：将"发出请求的对象（Invoker）"与"执行请求的对象（Receiver）"解耦，通过中间的"命令对象（Command）"来桥接两者。

## 二、问题背景

在软件开发中，经常遇到以下场景：

- **请求参数化**：同一个按钮在不同情境下需要执行不同的操作，直接 `if-else` 绑定会导致代码臃肿且难以扩展。
- **支持撤销 (Undo)**：文本编辑器、绘图软件中需要撤销上一步操作，如果操作直接耦合在触发上，撤销逻辑难以实现。
- **队列与任务调度**：某些操作需要排队执行、异步执行或定时执行，直接调用函数无法满足需求。
- **事务与日志**：需要在操作执行前后记录日志，甚至支持回滚（类似数据库事务）。

命令模式通过将"操作本身"抽象为对象，完美解决了上述问题。

## 三、适用场景

| 场景 | 说明 |
|------|------|
| **GUI 按钮动作** | 按钮不直接持有业务逻辑，而是持有一个 Command 对象，点击即执行 `command.execute()` |
| **菜单操作** | 每个菜单项绑定一个命令，支持快捷键、工具栏同步触发 |
| **事务系统** | 将一组数据库操作封装为 Command，支持 commit/rollback |
| **任务队列** | 将任务（命令）存入队列，由工作线程依次取出执行 |
| **宏录制** | 将一系列用户操作录制成宏命令，支持回放和批量执行 |
| **智能家居控制** | 遥控器（Invoker）发送命令，灯/风扇/空调（Receiver）执行 |
| **编辑器撤销** | 每个编辑操作都是 Command，存入 history stack，按 Ctrl+Z 即 `undo()` |

## 四、架构时序图

```mermaid
sequenceDiagram
    participant Client as 客户端 (Client)
    participant Invoker as 调用者 (RemoteControl)
    participant Command as 命令对象 (Command)
    participant Receiver as 接收者 (Light/Fan)

    Client->>Receiver: 创建接收者实例
    Client->>Command: 创建命令对象，注入接收者
    Client->>Invoker: set_command(command)

    Client->>Invoker: press_button()
    Invoker->>Command: execute()
    Command->>Receiver: on() / off()
    Invoker-->>Invoker: 将命令压入 history stack

    Note over Client,Receiver: --- 撤销操作 ---

    Client->>Invoker: press_undo()
    Invoker->>Invoker: 从 history stack 弹出最后一条命令
    Invoker->>Command: undo()
    Command->>Receiver: off() / on()
```

## 五、类图结构

```mermaid
classDiagram
    class Command {
        <<abstract>>
        +execute()
        +undo()
    }

    class LightOnCommand {
        -light: Light
        +execute()
        +undo()
    }

    class LightOffCommand {
        -light: Light
        +execute()
        +undo()
    }

    class FanOnCommand {
        -fan: Fan
        +execute()
        +undo()
    }

    class FanOffCommand {
        -fan: Fan
        +execute()
        +undo()
    }

    class MacroCommand {
        -commands: list[Command]
        +execute()
        +undo()
        +add(command)
    }

    class NoCommand {
        +execute()
        +undo()
    }

    class Light {
        +on()
        +off()
    }

    class Fan {
        +on()
        +off()
    }

    class RemoteControl {
        -history: list[Command]
        -redo_stack: list[Command]
        +set_command(command)
        +press_button()
        +press_undo()
        +press_redo()
    }

    Command <|-- LightOnCommand
    Command <|-- LightOffCommand
    Command <|-- FanOnCommand
    Command <|-- FanOffCommand
    Command <|-- MacroCommand
    Command <|-- NoCommand

    LightOnCommand --> Light
    LightOffCommand --> Light
    FanOnCommand --> Fan
    FanOffCommand --> Fan
    MacroCommand --> Command
    RemoteControl --> Command
```

## 六、实现细节

### 6.1 三层解耦：Invoker → Command → Receiver

```
┌──────────────┐       ┌─────────────────┐       ┌──────────────────┐
│ RemoteControl │──────▶│  LightOnCommand  │──────▶│      Light        │
│  (Invoker)   │ 调用   │   (Command)      │ 委托   │   (Receiver)      │
│              │◀──────│                  │       │                  │
│ 不知道灯的存在 │       │ 知道如何调用灯     │       │ 只知道如何开关灯    │
└──────────────┘       └─────────────────┘       └──────────────────┘
```

- **Invoker（RemoteControl）**：只持有 Command 接口的引用，完全不关心具体 Receiver 是什么。新增加设备时无需修改 Invoker。
- **Command（LightOnCommand）**：将一次操作封装为对象，包含 Receiver 的引用和要调用的方法。同时知道如何反向操作（undo）。
- **Receiver（Light）**：真正的业务逻辑所在，提供原子操作（on/off），但不关心是谁调用它。

### 6.2 宏命令 (MacroCommand)

`MacroCommand` 是命令模式与**组合模式 (Composite Pattern)** 的结合：

- 它本身实现了 `Command` 接口，因此可以和普通命令一样被 Invoker 调用
- 内部持有一个子命令列表，`execute()` 时顺序执行，`undo()` 时逆序撤销
- 支持动态添加子命令（`add()`）
- 宏命令可以嵌套宏命令，构建多层级命令树

```python
# 晚安模式：一键关闭所有设备
goodnight = MacroCommand([
    LightOffCommand(living_room_light),
    LightOffCommand(kitchen_light),
    FanOffCommand(ceiling_fan),
])
remote.set_command(goodnight)
remote.press_button()  # 一键关闭所有
```

### 6.3 撤销栈 (Undo Stack)

撤销通过维护一个命令历史栈实现：

```
执行顺序:  Cmd1 → Cmd2 → Cmd3
          ┌─────────────────┐
history:  │ Cmd1 │ Cmd2 │ Cmd3 │
          └─────────────────┘
撤销顺序:  Cmd3 → Cmd2 → Cmd1  (LIFO)
```

- 每次 `press_button()` 将命令推入历史栈
- 每次 `press_undo()` 从栈顶弹出最近命令并调用其 `undo()`
- 额外维护 `_redo_stack` 支持重做操作

### 6.4 空命令 (Null Object) —— NoCommand

使用空对象模式避免空指针检查，`RemoteControl` 初始化时默认持有 `NoCommand` 实例，确保调用 `execute()` 或 `undo()` 时不会抛出异常。

## 七、优缺点

### 优点

| 优点 | 说明 |
|------|------|
| **单一职责** | 将"发起操作"和"执行操作"解耦，各司其职 |
| **开闭原则** | 新增命令无需修改现有代码，只需添加新的 Command 子类 |
| **支持撤销/重做** | 每个命令携带自己的逆向操作（undo），天然支持撤销和重做 |
| **命令组合** | 通过 MacroCommand 可以将简单命令组合为复杂命令 |
| **延迟执行** | 命令对象可以被存储、排队、定时执行，与调用时机解耦 |
| **日志/审计** | 可以在 Command 层统一记录操作日志，无需侵入 Receiver |

### 缺点

| 缺点 | 说明 |
|------|------|
| **类爆炸** | 每个操作都需要一个 Command 子类，可能导致类数量激增 |
| **过度设计** | 对于简单的调用场景，引入命令模式可能增加不必要的复杂度 |
| **内存开销** | 维护历史栈会占用内存，长时间运行可能需要限制栈大小 |
| **撤销复杂度** | 某些操作的撤销不是简单的逆操作（如涉及副作用的外部调用），需要额外设计 |

## 八、Python 生态中的命令模式

Python 虽然是动态语言，但命令模式的思想在生态中随处可见：

### 8.1 `threading.Thread(target=func)`

`Thread` 本身就是一个 Invoker，`target` 参数相当于将操作封装为可延后执行的命令：

```python
import threading

# func 就是"命令"，Thread 就是"调用者"
t = threading.Thread(target=my_background_task, args=(data,))
t.start()  # 相当于 execute()
```

### 8.2 Celery 任务队列

Celery 将任务函数封装为可延迟、可重试、可排队执行的任务（命令对象）：

```python
from celery import Celery

app = Celery('tasks')

@app.task
def send_email(to, body):
    # 实际业务逻辑（Receiver）
    pass

# 将任务加入队列（相当于 Command 入队）
send_email.delay('user@example.com', 'Hello!')
```

### 8.3 Django Management Commands

Django 的自定义管理命令本质上是命令模式的体现：每个命令都是 `BaseCommand` 的子类，实现了统一的 `handle()` 接口：

```python
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = '导出用户数据'

    def handle(self, *args, **options):
        # 具体业务逻辑
        pass

# 通过命令行调用：python manage.py export_users
```

### 8.4 GitPython

GitPython 库将 Git 命令封装为 Python 对象，每个 Git 操作都是一个"命令"：

```python
from git import Repo

repo = Repo('/path/to/repo')
# commit、pull、push 都是独立的对象化操作
repo.git.commit('-m', 'Initial commit')
repo.git.push('origin', 'main')
```

### 8.5 `concurrent.futures` 中的 Future

`Future` 对象代表了异步操作的结果，本质上也是将操作封装为可调度、可取消的命令：

```python
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor() as executor:
    future = executor.submit(heavy_computation, data)  # 提交命令
    result = future.result()  # 等待结果
```

### 8.6 `functools.partial`

Python 的 `functools.partial` 是最轻量级的命令模式实现：将函数及其参数打包为一个可调用对象：

```python
from functools import partial

def turn_on(device):
    device.on()

# partial 创建了一个"预设参数的调用对象"
turn_on_light = partial(turn_on, device=light)
turn_on_fan = partial(turn_on, device=fan)

# 统一调用
for action in [turn_on_light, turn_on_fan]:
    action()
```

## 九、运行测试

```bash
# 运行 demo
cd behavioral/command
python command.py

# 运行所有测试
pytest test_command.py -v

# 运行测试并显示 print 输出
pytest test_command.py -v -s
```

## 十、扩展方向

以下是可以基于当前实现进一步扩展的方向：

- **命令持久化**：将命令序列化到文件/数据库，实现崩溃恢复
- **命令限流**：在 Invoker 层加入速率限制，防止命令过于频繁
- **异步命令**：Command 支持 `async execute()`，适配 asyncio 生态
- **命令审计日志**：在 Command 基类统一注入日志记录逻辑（装饰器/AOP）
- **带参数的动态命令**：支持运行时传入参数，而不仅是构造时绑定
- **栈深度限制**：为 history stack 设置最大长度，避免内存溢出
