# 桥接模式（Bridge Pattern）

## 问题背景

在软件开发中，有时一个类存在**两个独立变化的维度**，如果使用继承来处理，会导致类的数量爆炸。

以"遥控器 × 设备"为例：

| 维度一：遥控器类型 | 维度二：设备类型 |
|---|---|
| 基础遥控器 | 电视（TV） |
| 高级遥控器（带静音） | 收音机（Radio） |

如果使用继承，需要为每种组合创建一个类：

```
RemoteControl
├── TVRemote          ← 电视 + 基础遥控器
├── RadioRemote       ← 收音机 + 基础遥控器
├── AdvancedTVRemote  ← 电视 + 高级遥控器
└── AdvancedRadioRemote ← 收音机 + 高级遥控器
```

当新增一种设备（如投影仪 Projector）时，需要再增加 `ProjectorRemote` 和 `AdvancedProjectorRemote` 两个类。**类数量呈 M × N 爆炸式增长**。

桥接模式将这两个维度分离为：
- **抽象层**：遥控器（RemoteControl / AdvancedRemote）
- **实现层**：设备（TV / Radio / Projector）

通过**组合**代替继承，遥控器持有设备引用，两个维度可以独立扩展。

## 适用场景

- 不希望抽象与实现之间存在**编译期绑定**，希望运行时动态切换
- 抽象和实现都应能通过子类化独立扩展
- 对一个实现的修改不应影响客户端代码
- 想对客户端完全隐藏实现细节
- 类的层次结构在两个维度上都在增长（"嵌套泛化"问题）

## 架构图

```mermaid
classDiagram
    direction TB

    class RemoteControl {
        -_device: Device
        +toggle_power()
        +volume_up()
        +volume_down()
    }

    class AdvancedRemote {
        -_muted_volume: int | None
        +mute()
    }

    class Device {
        <<interface>>
        +is_enabled() bool
        +enable()
        +disable()
        +get_volume() int
        +set_volume(percent)
    }

    class TV {
        -_enabled: bool
        -_volume: int
    }

    class Radio {
        -_enabled: bool
        -_volume: int
    }

    RemoteControl o--> Device : 组合（桥接）
    RemoteControl <|-- AdvancedRemote : 继承（精化）
    Device <|.. TV : 实现
    Device <|.. Radio : 实现
```

## 实现细节

### 核心思想：组合替代多层继承

```python
class RemoteControl:
    def __init__(self, device: Device):
        self._device = device  # 组合，而非继承自 TV 或 Radio
```

遥控器不继承任何具体设备，而是以构造参数的形式接收一个 `Device` 接口实例。这样：

1. **新增遥控器类型**（如 `VoiceRemote`）→ 只需继承 `RemoteControl`，无需触碰任何设备类
2. **新增设备类型**（如 `Projector`）→ 只需实现 `Device` 接口，所有遥控器自动兼容
3. **运行时切换** → 通过 `remote.device = new_device` 即可热替换，无需创建新遥控器

### 角色对应

| GoF 角色 | 本示例中的类 | 职责 |
|---|---|---|
| Abstraction | `RemoteControl` | 定义抽象层接口，持有 Implementor 引用 |
| RefinedAbstraction | `AdvancedRemote` | 扩展抽象层，增加静音功能 |
| Implementor | `Device`（抽象类） | 定义实现层接口 |
| ConcreteImplementor | `TV`, `Radio` | 具体实现 |

## 优点

- **解耦接口与实现**：抽象层不关心底层实现细节，只依赖 `Device` 接口
- **两个维度可独立扩展**：新增遥控器类型不影响设备，新增设备类型不影响遥控器
- **运行时动态绑定**：可以在运行时切换遥控器控制的设备（热插拔）
- **对客户端隐藏实现细节**：客户端只需构造 `RemoteControl(tv)`，不感知设备内部逻辑
- **符合开闭原则**：扩展新遥控器或新设备都无需修改已有代码

## 缺点

- **增加了系统复杂度**：引入额外的接口和抽象层
- **需要正确识别两个独立维度**：如果只有一个变化维度，使用桥接模式是过度设计
- **抽象层的方法必须足够通用**：如果不同设备差异过大，抽象层接口可能难以统一

## 与相关模式对比

| 模式 | 用途 |
|---|---|
| Adapter | 让不兼容接口协同工作（已有类的接口转换） |
| Bridge | 设计之初就分离抽象与实现，让两者独立演化 |
| Strategy | 封装算法族，可在运行时切换算法 |
| State | 对象内部状态改变时改变行为 |

## Python 生态举例

### 1. Tkinter 主题与组件分离

Python 标准库 `tkinter.ttk` 模块是桥接模式的经典应用：

```python
import tkinter as tk
from tkinter import ttk

root = tk.Tk()
# 组件（Button）与主题引擎分离，可独立切换主题
style = ttk.Style()
style.theme_use("clam")    # 可切换: "default", "alt", "clam", "vista" 等
btn = ttk.Button(root, text="点击")  # 组件不关心主题
```

- **抽象层**：`ttk.Button`、`ttk.Label` 等组件
- **实现层**：主题引擎（`clam`、`vista`、`alt` 等）
- 切换主题无需修改任何组件代码

### 2. SQLAlchemy 方言系统

SQLAlchemy 使用桥接模式分离 ORM 核心与数据库方言：

```python
from sqlalchemy import create_engine

# 同一套 ORM 代码，底层可连接不同数据库
engine = create_engine("sqlite:///data.db")     # SQLite
# engine = create_engine("postgresql://...")    # PostgreSQL
# engine = create_engine("mysql://...")         # MySQL
```

- **抽象层**：ORM（`Session`、`Query`、`Table` 等）
- **实现层**：方言（`sqlite`、`postgresql`、`mysql`、`oracle` 等）
- 代码层面完全一致，只改连接字符串即可切换数据库

### 3. Pillow 图像格式处理

`Pillow`（PIL）库通过桥接模式将图像操作与具体格式解码分离：

```python
from PIL import Image

# 打开和保存不同格式的图片，使用完全相同的 API
img = Image.open("photo.png")   # PNG 解码器
img = Image.open("photo.jpg")   # JPEG 解码器
img.save("output.webp")         # WebP 编码器
```

- **抽象层**：`Image.open()`、`Image.save()` 等操作
- **实现层**：各格式的编解码器（PNG、JPEG、GIF、WebP 等）
- 新增格式只需注册新的编解码插件，不影响已有代码

### 4. logging 模块的 Handler 体系

Python 标准库 `logging` 模块也运用了类似思想：

```python
import logging

logger = logging.getLogger("app")
# Handler 与 Logger 分离，可自由组合
logger.addHandler(logging.StreamHandler())       # 输出到控制台
logger.addHandler(logging.FileHandler("app.log"))  # 输出到文件
```

- **抽象层**：`Logger`
- **实现层**：`StreamHandler`、`FileHandler`、`SMTPHandler`、`HTTPHandler` 等
- Logger 不关心输出目标，Handler 不关心日志来源
