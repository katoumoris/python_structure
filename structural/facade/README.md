# 外观模式（Facade Pattern）

## 一、问题背景

在实际开发中，我们经常会遇到这样的场景：一个功能需要协调多个子系统才能完成。例如：

- **计算机启动**：需要依次操作 CPU（冻结 → 执行）、内存（加载数据）、硬盘（读取扇区），共 7 个步骤
- **视频格式转换**：涉及编解码器选择、码率读取、码率转换、编码、音频修复等多个子系统
- **数据库操作**：需要管理连接、事务、查询、结果集等多个对象

如果让客户端直接操作这些子系统，会带来以下问题：

```
客户端代码                                 子系统
════════════════════════════════════════    ═══════════
cpu = CPU()                                ┌─────┐
cpu.freeze()             ────────────────▶  │ CPU │
                                          └─────┘
memory = Memory()
memory.load("0x0000")    ────────────────▶  ┌────────┐
                                           │ Memory │
hd = HardDrive()                           └────────┘
hd.read("boot")          ────────────────▶  ┌───────────┐
                                           │ HardDrive │
...（还要继续 4 步）                           └───────────┘
```

**客户端需要**：
- 了解所有子系统的存在和接口
- 掌握正确的调用顺序（先冻结 CPU，后加载内存，最后执行）
- 知道底层细节（如 boot 扇区名、内存地址 `0x0000`）

外观模式的解决方案：**提供一个统一的高层接口，封装复杂子系统的交互**。

```
客户端代码                                    外观                    子系统
═══════════════════════════════════════    ════════════          ═══════════
computer = ComputerFacade()               ┌──────────────┐
computer.start()  ──────────────────────▶  │ComputerFacade│      ┌─────┐
                                           │   start()    │─────▶│ CPU │
只需要关心"启动"这一个概念                   │              │      └─────┘
无需了解 CPU/Memory/HardDrive              │   编排子系统  │      ┌────────┐
                                           │   调用顺序    │─────▶│ Memory │
                                           │              │      └────────┘
                                           │              │      ┌───────────┐
                                           │              │─────▶│ HardDrive │
                                           └──────────────┘      └───────────┘
```

---

## 二、类图

### 2.1 ComputerFacade 类图

```mermaid
classDiagram
    class ComputerFacade {
        -_cpu: CPU
        -_memory: Memory
        -_hard_drive: HardDrive
        +start() List~str~
        +shutdown() List~str~
        +cpu: CPU
        +memory: Memory
        +hard_drive: HardDrive
    }

    class CPU {
        +freeze() str
        +execute(instruction) str
        +is_executing() bool
    }

    class Memory {
        +load(address, data) str
        +clear() str
        +data: List~str~
    }

    class HardDrive {
        +read(sector) str
        +write(sector, data) str
    }

    class Client {
        +操作外观()
    }

    Client --> ComputerFacade : 只依赖外观
    ComputerFacade --> CPU : 组合
    ComputerFacade --> Memory : 组合
    ComputerFacade --> HardDrive : 组合

    note for Client "客户端只与外观交互\n无需了解子系统"
    note for ComputerFacade "外观封装了 7 步启动流程\n对外只暴露 start/shutdown"
```

### 2.2 VideoConverterFacade 类图

```mermaid
classDiagram
    class VideoConverterFacade {
        -_mpeg4_codec: MPEG4Codec
        -_ogg_codec: OGGCodec
        -_bitrate_reader: BitrateReader
        -_audio_mixer: AudioMixer
        +convert(filename, target_format) List~str~
    }

    class Codec {
        +decode(filename, fmt) str
        +encode(data, fmt) str
    }

    class MPEG4Codec {
    }

    class OGGCodec {
    }

    class BitrateReader {
        +read(filename, codec) str$
        +convert(buffer, codec) str$
    }

    class AudioMixer {
        +fix(filename) str$
    }

    Codec <|-- MPEG4Codec
    Codec <|-- OGGCodec
    VideoConverterFacade --> MPEG4Codec : 使用
    VideoConverterFacade --> OGGCodec : 使用
    VideoConverterFacade --> BitrateReader : 使用
    VideoConverterFacade --> AudioMixer : 使用
```

### 2.3 启动流程时序图

```mermaid
sequenceDiagram
    participant C as 客户端
    participant F as ComputerFacade
    participant CPU as CPU
    participant M as Memory
    participant HD as HardDrive

    C->>F: start()

    Note over F: 编排 7 步启动流程

    F->>CPU: 1. freeze()
    CPU-->>F: "CPU: 冻结当前状态"

    F->>HD: 2. read("boot")
    HD-->>F: "硬盘: 从 boot 读取引导程序"

    F->>M: 3. load("0x0000", "引导程序")
    M-->>F: "内存: 引导程序加载到 0x0000"

    F->>HD: 4. read("kernel")
    HD-->>F: "硬盘: 从 kernel 读取内核"

    F->>M: 5. load("0x1000", "操作系统内核")
    M-->>F: "内存: 内核加载到 0x1000"

    F->>CPU: 6. execute("引导程序")
    CPU-->>F: "CPU: 执行引导程序"

    F->>CPU: 7. execute("操作系统内核")
    CPU-->>F: "CPU: 执行操作系统内核"

    F-->>C: 返回 7 条启动日志
```

---

## 三、适用场景

| 场景 | 子系统 | 外观接口 | 说明 |
|------|--------|---------|------|
| **框架入口** | 数十个库类 | 统一的 `Application.run()` | Spring Boot、Django 的 `manage.py runserver` |
| **视频/音频处理** | Codec、BitrateReader、AudioMixer | `converter.convert(file, fmt)` | FFmpeg 的命令行封装 |
| **计算机启动** | CPU、Memory、HardDrive 等 | `computer.start()` | 操作系统 bootloader |
| **第三方 API 集成** | HTTP 客户端、认证、重试逻辑 | `api.send_message(text)` | Slack SDK、微信 SDK |
| **数据库操作** | Connection、Transaction、Cursor | ORM 的 `model.save()` | SQLAlchemy Session |
| **文件压缩** | 压缩算法选择、归档、分卷 | `archive.compress(files)` | Python `zipfile` 模块 |
| **报表生成** | 数据查询、图表渲染、PDF 输出 | `report.generate(params)` | 企业级报表系统 |

---

## 四、实现细节

### 4.1 外观不封装子系统（关键设计决策）

外观模式与适配器模式、代理模式等最核心的区别在于：**外观不阻止客户端直接访问子系统**。

```python
computer = ComputerFacade()

# ✅ 通过外观使用：简单场景的推荐方式
computer.start()

# ✅ 绕过外观直接使用子系统：高级场景也可以
computer.hard_drive.write("custom_sector", "特殊数据")
computer.cpu.execute("自定义指令")
```

本实现中，`ComputerFacade` 通过 `@property` 暴露了 `cpu`、`memory`、`hard_drive` 三个子系统引用，明确传达了"外观不封装"的设计意图。

### 4.2 外观持有子系统引用（组合关系）

外观类在构造时创建子系统实例，以组合的方式持有它们：

```python
class ComputerFacade:
    def __init__(self):
        self._cpu = CPU()           # 组合：拥有子系统实例
        self._memory = Memory()
        self._hard_drive = HardDrive()
```

这是最灵活的方式：外观可以在不同方法中复用这些实例（如 `start()` 和 `shutdown()` 都使用同一个 `_cpu`）。

### 4.3 外观也可以接受外部注入的子系统

如果需要更灵活的子系���替换，可以改为依赖注入：

```python
class ComputerFacade:
    def __init__(self, cpu=None, memory=None, hard_drive=None):
        self._cpu = cpu or CPU()
        self._memory = memory or Memory()
        self._hard_drive = hard_drive or HardDrive()
```

这允许在测试中注入 Mock 对象，或在不同配置下使用不同的子系统实现。

### 4.4 外观通常不创建新的功能

外观的核心职责是**编排和简化**，而不是创造新功能。所有的实际工作由子系统类完成，外观只负责：
1. 确定调用顺序（编排）
2. 提供更友好的接口（简化）
3. 处理子系统之间的数据传递（协调）

### 4.5 一个子系统可以有多个外观

对于同一个复杂的框架，可以为不同使用场景提供不同的外观：

```python
# 面向日常用户：最简单的接口
class SimpleMediaFacade:
    def play(self, file): ...

# 面向高级用户：更多控制选项
class AdvancedMediaFacade:
    def play(self, file, codec, bitrate, subtitle): ...

# 面向后台批处理：批量操作接口
class BatchMediaFacade:
    def convert_all(self, files, target_format): ...
```

---

## 五、优点与缺点

### 优点

| 优点 | 说明 |
|------|------|
| **降低耦合** | 客户端与子系统解耦，子系统的变更不影响使用外观的客户端 |
| **简化使用** | 将多个接口调用合并为一个方法，降低使用门槛 |
| **分层清晰** | 在系统分层架构中，外观常作为层的入口点，减少层间依赖 |
| **编译期隔离** | （语言相关）在编译型语言中，外观减少客户端需编译的子系统头文件 |
| **提高可读性** | `computer.start()` 比 7 行子系统操作代码更有表达力 |

### 缺点

| 缺点 | 说明 |
|------|------|
| **外观可能成为上帝对象** | 如果不加控制，外观类可能不断膨胀，承担过多职责 |
| **灵活性降低** | 外观的简化接口可能无法覆盖子系统的全部能力 |
| **增加间接层** | 对于简单场景，外观是多余的抽象层 |
| **子系统变更可能需要更新外观** | 如果子系统接口发生变化，外观类也需要同步修改 |

---

## 六、与其他设计模式的关系

| 模式 | 与外观模式的关系 |
|------|-----------------|
| **适配器模式** | 适配器改变接口以适配不同的使用方；外观提供简化接口。适配器通常处理单个对象，外观处理整个子系统 |
| **抽象工厂模式** | 可与外观配合使用：外观使用抽象工厂来创建子系统的各个组件 |
| **中介者模式** | 中介者管理同事对象之间的通信；外观是子系统的一个单向入口，同事之间仍可直接通信 |
| **单例模式** | 外观类常常实现为单例（因为通常只需要一个入口），但不是必须的 |
| **代理模式** | 代理代表另一个对象，接口相同；外观提供的是一个全新的简化接口 |

---

## 七、Python 生态中的外观模式

### 7.1 `requests` 库 —— HTTP 的终极外观

`requests` 是最经典的外观模式应用，它将 Python 标准库 `urllib`、`http.client` 等复杂的 HTTP 操作封装为一个极其简洁的接口：

```python
# 没有 requests（直接使用标准库）—— 约 15 行代码
import http.client
import urllib.parse

params = urllib.parse.urlencode({"q": "python", "page": 1})
conn = http.client.HTTPSConnection("api.example.com")
headers = {"User-Agent": "my-app/1.0"}
conn.request("GET", f"/search?{params}", headers=headers)
response = conn.getresponse()
body = response.read().decode()
conn.close()

# 使用 requests（外观模式）—— 1 行代码
import requests
response = requests.get("https://api.example.com/search", params={"q": "python", "page": 1})
```

`requests.get()` 内部自动处理了连接管理、Header 设置、参数编码、SSL 验证、重定向、Cookie 等数十个细节。

### 7.2 `os.path` / `pathlib` —— 路径操作的外观

文件路径操作涉及字符串拼接、分隔符处理、路径规范化等细节：

```python
# 没有 pathlib
import os
base = os.path.abspath("/home/user")
full = os.path.join(base, "projects", "python", "app.py")
dirname = os.path.dirname(full)
basename = os.path.basename(full)

# pathlib 对外提供了统一的外观
from pathlib import Path
p = Path("/home/user/projects/python/app.py")
dirname = p.parent      # 外观：语义化的属性
basename = p.name       # 外观：语义化的属性
```

### 7.3 Django ORM 的 QuerySet API

Django ORM 的 `QuerySet` 是对底层 SQL 查询、连接、过滤、排序等复杂操作的外观：

```python
# Django ORM 外观
User.objects.filter(age__gte=18).exclude(banned=True).order_by("-created_at")[:10]

# 如果没有 Django ORM，需要手写：
# cursor.execute("""
#     SELECT * FROM auth_user
#     WHERE age >= %s AND banned = %s
#     ORDER BY created_at DESC
#     LIMIT %s
# """, [18, False, 10])
```

### 7.4 `subprocess.run()` —— 进程管理的外观

Python 3.5+ 的 `subprocess.run()` 将 `Popen`、管道管理、超时控制、返回码检查等封装为统一入口：

```python
# 旧的 Popen 方式（复杂）
import subprocess
p = subprocess.Popen(["ls", "-la"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
stdout, stderr = p.communicate()
if p.returncode != 0:
    raise RuntimeError(stderr.decode())

# subprocess.run() 外观
result = subprocess.run(["ls", "-la"], capture_output=True, check=True)
```

### 7.5 其他典型实例

| 库/框架 | 外观模式应用 |
|---------|-------------|
| **`logging`** | `logging.info()` 封装了 Logger、Handler、Formatter 的复杂组合 |
| **`json.dumps()`** | 封装了 JSONEncoder、缩进控制、编码处理等 |
| **`argparse`** | 封装了参数解析、校验、帮助信息生成等 |
| **`click`** | 在 `argparse` 之上提供更友好的命令行参数外观 |
| **`SQLAlchemy Session`** | `session.add()` / `session.commit()` 封装了连接池、事务、缓存同步 |
| **`celery`** | `@app.task` 装饰器封装了消息队列、序列化、路由的复杂性 |
| **`scikit-learn Pipeline`** | `pipeline.fit()` 封装了数据预处理 + 模型训练的完整流程 |
| **`httpx`** | 同时封装了同步和异步 HTTP 客户端 |
| **`Pillow Image.open()`** | 封装了不同图片格式的解码器选择 |

---

## 八、运行测试

```bash
cd /Users/katoumori/code/Learn_py/python_structure/structural/facade
pytest test_facade.py -v
```

预期输出：

```
test_facade.py::TestCPU::test_freeze PASSED
test_facade.py::TestCPU::test_execute PASSED
test_facade.py::TestMemory::test_load PASSED
test_facade.py::TestMemory::test_clear PASSED
test_facade.py::TestHardDrive::test_read_existing_sector PASSED
test_facade.py::TestHardDrive::test_write PASSED
test_facade.py::TestComputerFacade::test_start_returns_correct_log_count PASSED
test_facade.py::TestComputerFacade::test_start_first_step_is_cpu_freeze PASSED
test_facade.py::TestComputerFacade::test_start_includes_memory_load PASSED
test_facade.py::TestComputerFacade::test_start_includes_hard_drive_read PASSED
test_facade.py::TestComputerFacade::test_start_includes_cpu_execution PASSED
test_facade.py::TestComputerFacade::test_start_call_order_is_correct PASSED
test_facade.py::TestComputerFacade::test_shutdown_cleans_up PASSED
test_facade.py::TestComputerFacade::test_facade_exposes_subsystems PASSED
test_facade.py::TestComputerFacade::test_state_is_reset_between_starts PASSED
test_facade.py::TestComputerFacade::test_start_after_shutdown_works PASSED
test_facade.py::TestFacadeSimplification::test_without_facade_requires_manual_coordination PASSED
test_facade.py::TestFacadeSimplification::test_with_facade_is_one_method_call PASSED
test_facade.py::TestFacadeSimplification::test_facade_vs_no_facade_results_are_equivalent PASSED
test_facade.py::TestVideoConverterFacade::test_convert_ogg_to_mp4 PASSED
test_facade.py::TestVideoConverterFacade::test_convert_mp4_to_ogg PASSED
test_facade.py::TestVideoConverterFacade::test_convert_includes_all_required_steps PASSED
test_facade.py::TestVideoConverterFacade::test_converter_state_is_independent PASSED
test_facade.py::TestVideoConverterFacade::test_convert_without_extension PASSED
test_facade.py::TestSubsystemIndependence::test_can_use_cpu_directly PASSED
test_facade.py::TestSubsystemIndependence::test_can_use_memory_directly PASSED
test_facade.py::TestSubsystemIndependence::test_can_use_hard_drive_directly PASSED
test_facade.py::TestSubsystemIndependence::test_subsystem_instances_accessible_through_facade PASSED
test_facade.py::TestCrossModuleInteractions::test_full_lifecycle PASSED
test_facade.py::TestCrossModuleInteractions::test_subclass_codec PASSED
test_facade.py::TestCrossModuleInteractions::test_bitrate_reader_with_different_codecs PASSED
```

---

## 九、相关设计模式

| 模式 | 关系 |
|------|------|
| **适配器模式** | 适配器改变接口使其符合客户端期望；外观提供简化的新接口。两者可以配合使用 |
| **抽象工厂模式** | 外观内部常用工厂模式创建子系统对象，实现子系统的可替换性 |
| **单例模式** | 外观类通常只需要一个实例，常与单例配合 |
| **中介者模式** | 中介者是双向的（A ↔ 中介 ↔ B）；外观是单向的（A → 外观 → B,C,D） |
| **代理模式** | 代理与被代理对象接口相同；外观提供完全不同的简化接口 |
