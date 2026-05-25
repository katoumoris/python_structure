# 适配器模式 (Adapter Pattern)

## 📖 问题背景：不兼容接口之间的协作

在软件开发中，我们经常需要让两个已有接口协同工作，但它们的接口定义不兼容。就像出国旅行时，你的中国电器（扁脚插头）无法直接插入欧洲的圆形插座——**接口不匹配**。

问题的根源在于：
- **遗留系统**：旧的代码接口无法修改（可能依赖方太多，或是第三方库）
- **新架构**：需要统一的接口标准
- **第三方库**：我们无法修改外部库的接口定义

适配器模式正是为了解决这类"接口不兼容"问题而诞生的：在两种不兼容的接口之间插入一个**适配层**，将有差异的部分翻译/转换。

> **真实比喻**：美标插头（110V，扁平插脚）→ 电源适配器 → 欧标插座（220V，圆形插脚）

---

## 🎯 适用场景

| 场景 | 说明 |
|------|------|
| **整合遗留系统** | 旧系统接口与新系统不兼容，但不能修改旧代码 |
| **第三方库适配** | 将第三方库的接口包装为项目内部统一接口 |
| **多数据源统一** | 将 CSV、XML、数据库等多种数据源适配为统一读取接口 |
| **API 版本迁移** | 新版 API 接口变化，用适配器兼容旧版调用方 |
| **测试替身** | 将被测对象的外部依赖适配为 Mock 接口 |
| **跨平台差异** | 同一功能在不同平台接口不同（如文件路径、网络请求） |

### ⚠️ 识别"过度使用"

当你面对的是**尚未编写**的类时，不要用适配器模式——直接设计类让它符合所需接口即可。适配器是用来**弥合已有代码间隙**的，不是用来制造不必要抽象的。

---

## 🏗️ 架构图

### 对象适配器（推荐）

```mermaid
classDiagram
    direction LR

    class EUSocketInterface {
        <<interface>>
        +supply_220v() str
    }

    class EUSocket {
        +supply_220v() str
    }

    class USPlugToEUSocketAdapter {
        -_us_plug: USPlug
        +__init__(us_plug)
        +supply_220v() str
    }

    class USPlug {
        <<Adaptee>>
        +provide_power() str
    }

    class USDevice {
        <<Client>>
        +power_on(power_supply) str
    }

    EUSocketInterface <|.. EUSocket : 实现
    EUSocketInterface <|.. USPlugToEUSocketAdapter : 实现
    USPlugToEUSocketAdapter o--> USPlug : 组合 (持有)
    USDevice ..> EUSocketInterface : 依赖
```

### 类适配器（多继承）

```mermaid
classDiagram
    direction LR

    class EUSocketInterface {
        <<interface>>
        +supply_220v() str
    }

    class USPlug {
        <<Adaptee>>
        +provide_power() str
    }

    class USPlugToEUSocketClassAdapter {
        +supply_220v() str
    }

    class USDevice {
        <<Client>>
        +power_on(power_supply) str
    }

    EUSocketInterface <|.. USPlugToEUSocketClassAdapter
    USPlug <|-- USPlugToEUSocketClassAdapter : 多继承
    USDevice ..> EUSocketInterface : 依赖
```

### CSV → ReportReader 适配器（实际案例）

```mermaid
classDiagram
    direction TB

    class ReportReader {
        <<interface>>
        +read() Dict
        +get_headers() List~str~
        +get_row_count() int
    }

    class JSONReportReader {
        +read() Dict
        +get_headers() List~str~
        +get_row_count() int
    }

    class LegacyCSVReader {
        <<Adaptee / 不可修改>>
        +parse() List
        +get_column_names() List~str~
        +count_records() int
    }

    class CSVToReportReaderAdapter {
        -_legacy: LegacyCSVReader
        +read() Dict
        +get_headers() List~str~
        +get_row_count() int
    }

    ReportReader <|.. JSONReportReader : 原生实现
    ReportReader <|.. CSVToReportReaderAdapter : 适配实现
    CSVToReportReaderAdapter o--> LegacyCSVReader : 组合
```

---

## 🔧 实现细节

### 1. 对象适配器 (Object Adapter) — 组合

```python
class USPlugToEUSocketAdapter(EUSocketInterface):
    def __init__(self, us_plug: USPlug):
        self._us_plug = us_plug           # 持有 Adaptee 实例

    def supply_220v(self) -> str:
        us_power = self._us_plug.provide_power()  # 委托调用
        return 转换逻辑(us_power)                    # 接口翻译
```

**核心机制**：适配器**组合**（持有）一个 `Adaptee` 实例，对外暴露 `Target` 接口。每个 `Target` 方法内部通过**委托**调用 `Adaptee` 的方法并做必要的转换。

**优势**：
- 可以适配 `Adaptee` 及其所有子类（多态性）
- 不暴露 `Adaptee` 的内部细节
- 遵循"组合优于继承"原则

### 2. 类适配器 (Class Adapter) — 多继承

```python
class USPlugToEUSocketClassAdapter(EUSocketInterface, USPlug):
    def supply_220v(self) -> str:
        us_power = self.provide_power()  # 直接继承自 USPlug
        return 转换逻辑(us_power)
```

**核心机制**：通过 Python 的**多继承**同时继承 `Target` 接口和 `Adaptee` 实现。适配器**本身就是** `Adaptee` 的一种。

**限制**：
- 与具体 `Adaptee` 类强耦合，无法适配子类
- 暴露了 `Adaptee` 的全部公共接口
- 在单继承语言（Java、C#）中不可行

### 3. Python 鸭子类型简化适配器

Python 的鸭子类型（Duck Typing）可以大幅简化适配器的实现——如果不需要多态替换，甚至不需要显式继承 `Target` 接口：

```python
# 不必继承 ReportReader，只要实现相同方法即可
class SimpleCSVAdapter:
    def __init__(self, legacy):
        self._legacy = legacy

    def get_headers(self):       # 只要方法签名匹配
        return self._legacy.get_column_names()

    def get_row_count(self):     # 只要方法签名匹配
        return self._legacy.count_records()
```

> **经验法则**：在 Python 中，通常不需要为了适配器而显式定义抽象接口——只需要确保适配后的对象能响应相同的**方法名**和**参数约定**即可。但在大型项目中，显式接口能提供更好的类型提示和文档价值。

### 4. 组合 vs 继承：决策指南

| 维度 | 对象适配器（组合） | 类适配器（多继承） |
|------|-------------------|-------------------|
| **灵活性** | ✅ 可适配 Adaptee 及所有子类 | ❌ 绑定到具体 Adaptee 类 |
| **封装性** | ✅ 不暴露 Adaptee 细节 | ❌ 暴露 Adaptee 全部接口 |
| **耦合度** | ✅ 低耦合 | ❌ 高耦合 |
| **复杂度** | 需要委托代码 | 代码量更少 |
| **Python 推荐** | ✅ **首选方案** | ⚠️ 特定场景可用 |

---

## ✅ 优点

1. **单一职责原则**：接口转换逻辑集中在适配器中，不与业务代码混杂
2. **开闭原则**：无需修改现有类，新增适配器即可让不兼容的接口协同工作
3. **透明性**：客户端代码通过统一接口工作，不感知底层差异
4. **隔离变化**：当 `Adaptee` 接口变更时，只需修改适配器

## ⚠️ 缺点

1. **增加复杂度**：引入额外类，系统整体复杂度上升
2. **性能开销**：多了一层委托调用（通常可忽略不计）
3. **过度设计风险**：如果接口相似度很高，适配器可能显得多余；在可以修改源码的情况下直接重构更好

---

## 🐍 Python 生态举例

| 库/框架 | 适配器模式体现 |
|---------|--------------|
| **SQLAlchemy** | 通过方言（Dialect）层适配不同数据库（MySQL、PostgreSQL、SQLite 等），上层代码使用统一的 ORM API，底层自动翻译为各数据库的原生 SQL |
| **requests** | `HTTPAdapter` 类允许挂载不同的传输适配器（HTTP、HTTPS、Mock），统一的 `Session` 接口背后适配了不同的传输协议 |
| **openpyxl / pandas** | pandas 的 `read_excel()` 内部适配了 openpyxl / xlrd / xlsxwriter 的差异，用户只调用一个统一接口 |
| **logging** | Python 标准库 `logging` 的 `Handler` 体系，`StreamHandler`、`FileHandler`、`HTTPHandler` 各自适配不同的输出目标 |
| **pathlib** | `PurePosixPath` 和 `PureWindowsPath` 适配不同操作系统的路径分隔符，提供统一的路径操作 API |
| **io.StringIO / io.BytesIO** | 将字符串/字节适配为类文件对象接口，使得以文件为参数的方法能接受内存中的数据 |
| **Django 数据库后端** | 通过 `DATABASES['ENGINE']` 配置适配不同数据库后端，开发者编写的 ORM 查询与具体数据库解耦 |

---

## 🚀 运行

```bash
# 直接运行演示
python structural/adapter/adapter.py

# 运行测试
pytest structural/adapter/test_adapter.py -v -s

# 运行指定测试类
pytest structural/adapter/test_adapter.py::TestPowerObjectAdapter -v -s
pytest structural/adapter/test_adapter.py::TestCSVAdapter -v -s
```

---

## 📚 相关模式

| 模式 | 关系 |
|------|------|
| **Bridge（桥接）** | 适配器是在事后让不兼容接口协作，桥接是事先设计让抽象和实现分离 |
| **Decorator（装饰器）** | 适配器改变接口，装饰器增强接口而不改变接口 |
| **Facade（外观）** | 适配器包装单个对象，外观包装一组对象（子系统） |
| **Proxy（代理）** | 代理与适配器结构类似但意图不同：代理控制访问，适配器转换接口 |
