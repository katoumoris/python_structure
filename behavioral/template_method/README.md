# 模板方法模式（Template Method Pattern）

## 一、问题背景

在实际开发中，我们经常遇到这样的场景：**多个业务处理流程共享相同的基本步骤，但每个步骤的具体实现却因场景而异**。

以数据挖掘为例：

- 无论挖掘 PDF、CSV 还是 JSON 文件，基本流程都是：**打开文件 → 提取数据 → 解析数据 → 分析数据 → 发送报告 → 关闭文件**
- 但每个步骤的具体做法完全不同：
  - PDF 需要 OCR 引擎提取文本，用正则解析
  - CSV 需要处理编码，用 csv 模块解析
  - JSON 只需 json.loads() 直接解析
- 如果每个文件类型都单独写一套完整流程，**重复代码会爆炸式增长**

模板方法模式解决的核心问题：

> **在一个方法中定义算法的骨架，将某些步骤延迟到子类中实现。模板方法使得子类可以在不改变算法结构的前提下，重新定义算法中的某些步骤。**

```
传统做法（每个类型独立实现完整流程）：
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│ PDFMiner     │   │ CSVMiner     │   │ JSONMiner    │
│ open+extract │   │ open+extract │   │ open+extract │
│ +parse       │   │ +parse       │   │ +parse       │
│ +analyze     │   │ +analyze     │   │ +analyze     │
│ +send+close  │   │ +send+close  │   │ +send+close  │
│ (全部自己写)  │   │ (全部自己写)  │   │ (全部自己写)  │
└──────────────┘   └──────────────┘   └──────────────┘
        ↑ 重复骨架 ×3


模板方法模式（父类定义骨架，子类只填充细节）：
┌──────────────────────────────────┐
│          DataMiner（抽象）        │
│  mine() ← 模板方法（final）      │
│    1. open_file()      (具体)    │
│    2. extract_data()   (抽象)    │
│    3. parse_data()     (抽象)    │
│    4. analyze_data()   (抽象)    │
│    5. send_report()    (具体)    │
│    6. close_file()     (具体)    │
│    ◆ should_send_report() 钩子   │
└──────┬───────────┬───────────┬───┘
       │           │           │
       ▼           ▼           ▼
  ┌─────────┐ ┌─────────┐ ┌─────────┐
  │PDFMiner │ │CSVMiner │ │JSONMiner│
  │(只实现  │ │(只实现  │ │(只实现  │
  │ 3个抽象 │ │ 3个抽象 │ │ 3个抽象 │
  │ 方法)   │ │ 方法)   │ │ 方法)   │
  └─────────┘ └─────────┘ └─────────┘
     ↑ 骨架复用，细节各不同
```

### 核心设计原则

模板方法模式体现了两个重要的设计原则：

1. **好莱坞原则（Hollywood Principle）**：*"Don't call us, we'll call you."*

```
┌────────────────────────────────────────────────┐
│                  DataMiner                      │
│                                                 │
│   mine(path):          ← 父类掌控流程           │
│     open_file(path)    ──→ 调用子类的实现       │
│     extract_data()     ──→ 调用子类的实现       │
│     parse_data()       ──→ 调用子类的实现       │
│     analyze_data()     ──→ 调用子类的实现       │
│     if should_send():                           │
│       send_report()                              │
│     close_file()                                 │
│                                                 │
│   子类从不主动调用父类                            │
│   父类在需要时回调子类                            │
└────────────────────────────────────────────────┘
```

2. **开闭原则**：算法骨架对修改**封闭**（fix），具体步骤对扩展**开放**（extend）。新增一种文件格式只需要新建一个子类，完全不用修改 `mine()` 方法。

---

## 二、类图与时序图

### 2.1 类图

```mermaid
classDiagram
    class DataMiner {
        <<abstract>>
        -_file_handle : Any
        -_raw_data : Any
        -_parsed_data : Any
        -_analysis_result : Any
        +mine(path) Dict ★模板方法
        +open_file(path) None 具体方法
        +close_file() None 具体方法
        +send_report() None 具体方法
        +should_send_report() bool 钩子方法
        +extract_data() Any* 抽象方法
        +parse_data() Any* 抽象方法
        +analyze_data() Any* 抽象方法
    }

    class PDFDataMiner {
        -_pdf_engine : str
        +open_file(path) None 覆盖
        +close_file() None 覆盖
        +extract_data() str 实现
        +parse_data() Dict 实现
        +analyze_data() Dict 实现
    }

    class CSVDataMiner {
        -_encoding : str
        +open_file(path) None 覆盖
        +close_file() None 覆盖
        +should_send_report() bool 覆盖钩子→False
        +extract_data() str 实现
        +parse_data() List 实现
        +analyze_data() Dict 实现
    }

    class JSONDataMiner {
        -_file_size : int
        +open_file(path) None 覆盖
        +close_file() None 覆盖
        +send_report() None 覆盖→REST API
        +extract_data() str 实现
        +parse_data() Dict 实现
        +analyze_data() Dict 实现
    }

    DataMiner <|-- PDFDataMiner : 继承
    DataMiner <|-- CSVDataMiner : 继承
    DataMiner <|-- JSONDataMiner : 继承
```

### 2.2 时序图

下图展示了模板方法 `mine()` 与子类实现之间的调用时序：

```mermaid
sequenceDiagram
    actor Client
    participant Miner as CSVDataMiner
    participant Parent as DataMiner（父类）

    Client->>Miner: mine("员工数据.csv")
    Note over Miner: 控制权交给父类模板方法

    Miner->>Parent: mine() 模板方法开始执行

    Parent->>Miner: open_file(path)  [CSV覆盖]
    Note right of Miner: 检测编码 + 打开CSV
    Miner-->>Parent: ✓

    Parent->>Miner: extract_data()  [CSV实现]
    Note right of Miner: 读取CSV文本内容
    Miner-->>Parent: 返回员工数据文本

    Parent->>Miner: parse_data()  [CSV实现]
    Note right of Miner: csv.DictReader解析
    Miner-->>Parent: 返回字典列表

    Parent->>Miner: analyze_data()  [CSV实现]
    Note right of Miner: 按部门统计工资
    Miner-->>Parent: 返回分析结果

    Parent->>Miner: should_send_report()  [CSV钩子]
    Note right of Miner: 返回 False → 跳过

    Parent->>Miner: close_file()  [CSV覆盖]
    Note right of Miner: 关闭CSV文件
    Miner-->>Parent: ✓

    Parent-->>Client: 返回完整结果 Dict

    Note over Parent,Client: 整个流程由父类控制，子类只负责"填空"
```

---

## 三、适用场景

| 场景 | 说明 | 示例 |
|------|------|------|
| **框架设计** | 框架定义流程骨架，用户通过继承扩展行为 | Django CBV、Spring Framework |
| **数据处理管道** | 数据流的 ETL（提取-转换-加载）框架 | 本示例的 DataMiner：open → extract → parse → analyze |
| **构建系统** | 编译、测试、打包、部署的标准流程 | make、Maven 生命周期 |
| **生命周期管理** | 组件初始化、运行、销毁的标准流程 | Android Activity、iOS ViewController |
| **表单/验证流程** | 输入 → 校验 → 转换 → 存储 → 响应 | Web 框架的表单处理 |
| **交易处理** | 验证 → 扣款 → 记录 → 通知 | 支付网关 |
| **测试框架** | setUp → test_xxx → tearDown | unittest.TestCase |
| **游戏循环** | 输入处理 → 更新状态 → 渲染 | 游戏引擎的主循环 |

---

## 四、实现细节

### 4.1 Python `abc` 模块与 `@abstractmethod`

在 Python 中实现模板方法模式，核心工具是标准库的 `abc` 模块：

```python
from abc import ABC, abstractmethod

class DataMiner(ABC):                     # ← ABC 作为基类
    def mine(self, path):
        """模板方法：定义算法骨架（子类不应覆盖）"""
        self.open_file(path)
        self._raw_data = self.extract_data()
        self._parsed_data = self.parse_data()
        self._analysis_result = self.analyze_data()
        if self.should_send_report():
            self.send_report()
        self.close_file()

    @abstractmethod                        # ← 强制子类实现
    def extract_data(self):
        pass
```

**关键机制**：

- 继承 `ABC` 的类成为抽象基类，不能直接实例化
- 任何包含 `@abstractmethod` 方法的类自动成为抽象类
- 如果子类未实现所有抽象方法，实例化时会抛出 `TypeError`
- 这种 **编译期（实例化时）的强制检查** 确保了模板方法的安全性

### 4.2 三类方法的设计

模板方法模式中的方法分为三类，各有不同的设计意图：

| 方法类型 | Python 实现 | 子类行为 | 示例 |
|---------|-----------|---------|------|
| **模板方法** | 普通方法，注释标明"final" | 不应覆盖 | `mine()` |
| **抽象方法** | `@abstractmethod` | 必须实现 | `extract_data()`、`parse_data()`、`analyze_data()` |
| **具体方法** | 普通方法 | 可选覆盖 | `open_file()`、`close_file()`、`send_report()` |
| **钩子方法** | 普通方法（返回 bool） | 可选覆盖 | `should_send_report()` |

**注意**：Python 中没有 `final` 关键字。模板方法通过**约定和文档**来防止子类覆盖，而非语法层面的强制约束。在 Java/C++ 中可以使用 `final` 关键字实现真正的禁止覆盖。

### 4.3 钩子方法（Hook Method）

钩子方法是模板方法模式中最巧妙的机制：

```python
class DataMiner(ABC):
    def should_send_report(self) -> bool:
        """钩子方法：默认发送报告"""
        return True

    def mine(self, path):
        ...
        # 通过钩子控制可选步骤
        if self.should_send_report():
            self.send_report()
        ...

class CSVDataMiner(DataMiner):
    def should_send_report(self) -> bool:
        """CSV挖掘常用于内部ETL，不需要发送报告"""
        return False
```

钩子方法的设计哲学：

- **提供默认行为**，但不强制 —— 子类可以「什么都不做」就获得合理默认值
- **控制流程分支**，而非替换步骤 —— 不同于抽象方法（替换整个步骤），钩子只影响「是否执行」
- **最小化子类负担** —— 子类只需要覆盖那些需要定制化的钩子

### 4.4 好莱坞原则（Hollywood Principle）

```
"Don't call us, we'll call you."
（不要给我们打电话，我们会打给你。）
```

这是模板方法模式的灵魂：

| 对比维度 | 好莱坞原则（模板方法） | 传统继承 |
|---------|---------------------|---------|
| **控制权** | 父类掌握，子类被动响应 | 子类主动调用父类方法 |
| **流程定义** | 父类的模板方法中 | 可能分散在各个子类中 |
| **调用方向** | 父类 → 子类（向下调用） | 子类 → 父类（向上调用 super()） |
| **耦合方式** | 低耦合（子类只实现接口） | 中耦合（子类需要知道何时调用 super()） |

### 4.5 Python 对模板方法的特殊考量

Python 与 Java/C++ 在模板方法实现上有几点关键差异：

| 差异点 | Java/C++ | Python |
|-------|---------|--------|
| **final 方法** | `final` 关键字保证子类无法覆盖模板方法 | 无 `final` 关键字，靠约定和文档 |
| **抽象类实例化阻止** | 编译期报错 | 实例化时 `TypeError`（运行时） |
| **访问控制** | `private`/`protected` 限制子类访问 | 靠 `_` 前缀约定（PEP 8） |
| **多继承** | 不支持（Java） | 支持，但应谨慎使用 |
| **动态性** | 静态类型，编译期检查 | 鸭子类型，运行期解析 |

**最佳实践**：在 Python 中使用模板方法模式时，模板方法名应具有描述性（如 `mine`、`process`、`execute`），并在文档字符串中明确标注「子类不应覆盖此方法」。

---

## 五、优点与缺点

### 优点

| 优点 | 说明 |
|------|------|
| **消除重复代码** | 算法骨架只写一次，所有子类共享。本例中 `mine()` 的 6 步骤流程只定义了一次 |
| **算法结构稳定** | 修改算法的步骤顺序只需修改父类一处，所有子类自动生效 |
| **易于扩展** | 新增文件格式只需新建子类实现 3 个抽象方法，完全不用触碰现有代码（开闭原则） |
| **控制反转（IoC）** | 父类控制流程，子类只需填空。"Don't call us, we'll call you" |
| **强制约定** | `@abstractmethod` 保证子类必须实现关键步骤，避免遗漏导致的运行时错误 |
| **钩子方法提供灵活性** | 通过钩子方法可以细粒度控制流程，而不需要覆盖整个模板方法 |

### 缺点

| 缺点 | 说明 |
|------|------|
| **继承的脆弱性** | 父类模板方法的修改可能影响所有子类（脆弱的基类问题） |
| **子类数量膨胀** | 每种变体都需要一个子类，当变体组合多时可能导致类爆炸 |
| **不可更改骨架** | 子类无法改变模板方法的步骤顺序，不适用于需要动态调整流程的场景（此时应考虑策略模式） |
| **Python 无 final** | 无法从语法层面禁止子类覆盖模板方法，依赖开发者的纪律和代码审查 |
| **测试复杂度** | 抽象类本身无法实例化直接测试，需要为每个子类编写测试 |
| **不灵活的组合** | 如果需要在运行时动态组合步骤，模板方法不如策略模式或管道模式灵活 |

### 与策略模式的对比

| 维度 | 模板方法模式 | 策略模式 |
|------|-----------|---------|
| **复用方式** | 继承（类级别） | 组合（对象级别） |
| **控制方式** | 父类控制流程 | 客户端/上下文控制流程 |
| **扩展粒度** | 替换算法中的**某些步骤** | 替换**整个算法** |
| **关系** | 父类-子类（is-a） | 上下文-策略（has-a） |
| **运行时切换** | 不支持（编译/构造时确定） | 支持（可随时更换策略对象） |
| **适用场景** | 流程固定、步骤可变 | 流程可变、需要动态替换 |

---

## 六、Python 生态中的模板方法模式

### 6.1 `unittest.TestCase` —— 最经典的模板方法

Python 标准库 `unittest` 是模板方法模式的典范：

```python
from unittest import TestCase

class MyTest(TestCase):
    # 子类覆盖 setUp/tearDown + 编写 test_xxx 方法
    def setUp(self):
        self.data = [1, 2, 3]

    def test_length(self):
        assert len(self.data) == 3

    def tearDown(self):
        self.data = []

# 框架的模板方法（简化版）：
# def run(self, result):
#     self.setUp()
#     try:
#         test_method = getattr(self, self._testMethodName)
#         test_method()
#     finally:
#         self.tearDown()
```

模板方法 `run()` 定义了固定的测试生命周期：`setUp → test_xxx → tearDown`。子类只需「填空」——编写测试方法和可选的 setUp/tearDown。

### 6.2 `socketserver.BaseServer` —— 网络服务框架

```python
from socketserver import TCPServer, BaseRequestHandler

class MyHandler(BaseRequestHandler):
    # 子类只需实现 handle() 方法
    def handle(self):
        data = self.request.recv(1024)
        self.request.sendall(data.upper())

# BaseServer 的模板方法 serve_forever()：
#   1. server_bind()      ← 可覆盖
#   2. server_activate()  ← 可覆盖
#   3. 循环:
#        get_request()    ← 可覆盖
#        handle_request() → 调用 handler.handle()
#   4. server_close()     ← 可覆盖
```

模板方法 `serve_forever()` 封装了服务器生命周期，子类通过覆盖钩子方法微调行为。

### 6.3 `cmd.Cmd` —— 命令行解释器框架

```python
from cmd import Cmd

class MyShell(Cmd):
    prompt = ">>> "

    def do_hello(self, arg):
        """打招呼命令"""
        print(f"Hello, {arg}!")

    def do_quit(self, arg):
        """退出"""
        return True

# Cmd 的模板方法 cmdloop():
#   while True:
#       preloop()           ← 钩子
#       line = read_input()
#       precmd(line)        ← 钩子
#       onecmd(line)         → 调用 do_xxx() 方法
#       postcmd(stop, line) ← 钩子
#       if stop: break
#       postloop()          ← 钩子
```

`cmdloop()` 定义了 REPL 的标准流程，子类只需实现 `do_xxx()` 命令方法。

### 6.4 `contextlib.ContextDecorator` —— 上下文管理 + 模板方法

```python
from contextlib import ContextDecorator

class Timer(ContextDecorator):
    def __enter__(self):
        self.start = time.time()
        return self

    def __exit__(self, *exc):
        self.end = time.time()
        print(f"耗时: {self.end - self.start:.2f}s")

# ContextDecorator.__call__() 的模板方法：
#   with self:            ← 调用 __enter__
#       func(*args, **kwargs)
```

将 `__enter__`/`__exit__` 视为抽象步骤，`__call__` 视为模板方法，组合了装饰器模式和模板方法模式。

### 6.5 更多应用示例

| 框架/模块 | 模板方法 | 子类实现 |
|----------|---------|---------|
| **`http.server.BaseHTTPRequestHandler`** | `handle_one_request()` | `do_GET()`、`do_POST()` |
| **`asyncio.Protocol`** | 事件循环驱动 | `connection_made()`、`data_received()` |
| **`argparse.Action`** | `__call__(parser, namespace, values)` | 自定义 Action 类 |
| **`logging.Handler`** | `handle(record)` | `emit(record)` |
| **`email.message.Message`** | `as_string()` | `__str__()` |
| **`collections.abc.MutableMapping`** | `__delitem__`、`__setitem__` 等 | 只需实现 5 个抽象方法 |
| **Django CBV (Class-Based Views)** | `dispatch()` → `get()`/`post()` | HTTP method 对应的处理方法 |
| **Django REST Framework** | `GenericAPIView.get_queryset()` | 覆盖 `queryset` 属性或 `get_queryset()` |
| **Scrapy Spider** | `start_requests()` → `parse()` | `parse()` 方法 |
| **SQLAlchemy Session** | `before_flush`、`after_flush` 等事件钩子 | 事件监听器 |

---

## 七、运行测试

```bash
cd /Users/katoumori/code/Learn_py/python_structure/behavioral/template_method
pytest test_template_method.py -v -s
```

预期输出：

```
test_template_method.py::TestCSVMinerStepOrder::test_mine_executes_steps_in_correct_order PASSED
test_template_method.py::TestCSVMinerStepOrder::test_mine_returns_structured_result PASSED
test_template_method.py::TestPDFMinerDifferentBehavior::test_pdf_miner_has_same_steps_skeleton PASSED
test_template_method.py::TestPDFMinerDifferentBehavior::test_pdf_extract_returns_different_data PASSED
test_template_method.py::TestPDFMinerDifferentBehavior::test_pdf_parse_uses_regex_not_csv_reader PASSED
test_template_method.py::TestPDFMinerDifferentBehavior::test_pdf_analyze_calculates_quarterly_ratios PASSED
test_template_method.py::TestPDFMinerDifferentBehavior::test_pdf_overrides_open_and_close PASSED
test_template_method.py::TestPDFMinerDifferentBehavior::test_pdf_sends_report_by_default PASSED
test_template_method.py::TestJSONMinerDifferentBehavior::test_json_miner_has_same_skeleton PASSED
test_template_method.py::TestJSONMinerDifferentBehavior::test_json_extract_returns_json_string PASSED
test_template_method.py::TestJSONMinerDifferentBehavior::test_json_parse_uses_json_loads PASSED
test_template_method.py::TestJSONMinerDifferentBehavior::test_json_analyze_produces_health_check PASSED
test_template_method.py::TestJSONMinerDifferentBehavior::test_json_overrides_send_report_as_rest_api PASSED
test_template_method.py::TestHookMethod::test_csv_miner_skips_report_via_hook PASSED
test_template_method.py::TestHookMethod::test_pdf_miner_sends_report_via_default_hook PASSED
test_template_method.py::TestHookMethod::test_json_miner_sends_report_via_default_hook PASSED
test_template_method.py::TestTemplateMethodFixesAlgorithmStructure::test_all_miners_have_identical_step_structure PASSED
test_template_method.py::TestTemplateMethodFixesAlgorithmStructure::test_subclasses_cannot_change_step_order PASSED
test_template_method.py::TestTemplateMethodFixesAlgorithmStructure::test_cannot_instantiate_abstract_class PASSED
test_template_method.py::TestTemplateMethodFixesAlgorithmStructure::test_all_three_miners_produce_different_analysis_results PASSED
```

---

## 八、相关设计模式

| 模式 | 关系 |
|------|------|
| **策略模式** | 模板方法用继承改变部分步骤，策略用组合替换整个算法。当算法骨架固定时用模板方法，需要动态切换时用策略 |
| **工厂方法模式** | 工厂方法常作为模板方法中的一步出现（如 `create_iterator()`），是模板方法的特化 |
| **建造者模式** | 建造者也定义了构建步骤的顺序，但建造者的关注点是「一步步构建复杂对象」，且允许不同的表示 |
| **适配器模式** | 可以为模板方法模式的子类创建适配器，使其兼容不同接口 |
| **状态模式** | 状态模式中状态转换可以视为模板方法，每个状态有不同的实现 |
| **观察者模式** | 模板方法经常在固定位置触发通知，结合观察者模式实现事件机制 |
