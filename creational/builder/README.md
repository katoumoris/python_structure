# 建造者模式 (Builder Pattern)

## 1. 问题背景

在软件开发中，我们经常需要创建一些复杂对象——这些对象拥有多个部件，有些是必需的，有些是可选的，有些部件的组合方式还会影响最终的对象行为。

**举例**：一台计算机由 CPU、内存、存储、显卡等部件构成。不同用途的电脑（游戏电脑 vs 办公电脑）对每个部件的要求完全不同。如果用一个巨大的构造函数来处理所有组合：

```python
# ❌ 反模式：参数爆炸、可读性差、易出错
computer = Computer("i9", 32, 2048, "RTX 4090", "Z790", "1000W", ...)
```

这会导致：
- **参数爆炸**：构造函数参数数量和组合数急剧膨胀，调用时难以记住每个参数的位置和含义
- **可读性丧失**：`Computer("i5", 16, 512, None)` 的含义不直观，需要查阅文档才明白每个参数代表什么
- **构建逻辑污染**：如果需要验证部件之间的兼容性（比如这个 CPU 插槽是否匹配这块主板），这些逻辑混在构造函数中会让类变得臃肿
- **难以扩展**：新增一个部件（比如水冷散热）意味着修改构造函数签名，所有调用处都需要更新

**建造者模式的核心思想**：将一个复杂对象的**构建过程**与其**最终表示**分离，使得同样的构建过程可以创建出不同的表示。

## 2. 适用场景

建造者模式适用于以下场景：

| 场景 | 说明 |
|------|------|
| **对象包含多个可选/必需部件** | 如电脑配置、套餐订单、报表生成参数 |
| **构建步骤有固定顺序** | 如必须先选 CPU 再选主板（插槽兼容性约束） |
| **同一套构建流程需产出不同表示** | 如导出 PDF 和 HTML 格式的同一份报告 |
| **需要隐藏复杂对象的内部结构** | 客户端只需知道 Builder 接口，不需要了解 Product 内部细节 |
| **要防止构建出"半成品"对象** | Builder 的 `get_result()` 可以做完整性校验，确保所有必填字段已设置 |
| **希望提供一种流畅、可读的 API** | 流式 Builder 提供接近自然语言的链式调用风格 |

**不适用场景**：
- 对象构造非常简单，只有 2～3 个参数 → 直接用构造函数即可
- 对象的部件之间无组合变化，只有一种配置 → Builder 模式增加无谓的复杂度

## 3. 交互流程 (Mermaid)

```mermaid
sequenceDiagram
    participant Client as 客户端
    participant Director as Director<br/>指挥者
    participant Builder as ConcreteBuilder<br/>具体建造者
    participant Product as Product<br/>产品 (Computer)

    Client->>Director: 构造 Director(builder)
    Client->>Director: construct()

    Director->>Builder: set_cpu()
    Builder-->>Builder: self._computer.cpu = "i9"

    Director->>Builder: set_ram()
    Builder-->>Builder: self._computer.ram = 32

    Director->>Builder: set_storage()
    Builder-->>Builder: self._computer.storage = 2048

    Director->>Builder: set_gpu()
    Builder-->>Builder: self._computer.gpu = "RTX 4090"

    Director->>Builder: get_result()
    Builder-->>Director: Computer 实例
    Builder-->>Builder: reset() 重置构建状态

    Director-->>Client: Computer 实例
    Client->>Client: 使用 Computer 对象
```

## 4. 实现细节

### 4.1 经典 Builder 模式

本实现包含以下角色：

| 角色 | 类名 | 职责 |
|------|------|------|
| **Product** | `Computer` | 最终要构建的复杂对象，使用 dataclass 简化代码 |
| **Builder 接口** | `ComputerBuilder` (ABC) | 声明构建各部分的抽象步骤 |
| **ConcreteBuilder** | `GamingComputerBuilder` | 实现高端游戏配置的构建逻辑 |
| **ConcreteBuilder** | `OfficeComputerBuilder` | 实现性价比办公配置的构建逻辑 |
| **Director** | `ComputerDirector` | 封装构建步骤的顺序（先 CPU → 再 RAM → 再存储 → 最后显卡） |

**设计要点**：
- Builder 维护一个内部 `_computer` 实例，逐步填充属性
- `get_result()` 返回产品后调用 `reset()` 重置，确保 Builder 可复用
- Director 通过 `change_builder()` 支持运行时切换 Builder
- Director 可以提供多种构建"套餐"（如 `construct_minimal()` 只装配 CPU 和 RAM）

### 4.2 流式 Builder (Fluent Builder / Method Chaining)

```python
computer = (
    FluentComputerBuilder()
    .cpu("Intel Core i9-14900K")
    .ram(32)
    .storage(2048)
    .gpu("NVIDIA GeForce RTX 4090")
    .build()
)
```

**特点**：
- 每个 setter 返回 `self`，实现链式调用
- 不需要 Director，客户端自行编排步骤
- `build()` 做完整性校验，缺失必填字段时抛出 `ValueError`
- 适合作为库的公开 API，调用方式自然、可读性极高

### 4.3 两种变体的对比

| 维度 | 经典 Builder + Director | 流式 Builder |
|------|------------------------|-------------|
| **学习成本** | 较高（5 个角色需要理解） | 较低（一个类搞定） |
| **可复用性** | 高（同一流程用于不同 Builder） | 低（流程和配置耦合） |
| **强制约束** | Director 保证步骤顺序 | 依赖客户端自觉 |
| **扩展性** | 新增 Builder 不影响 Director | 新增配置风格需修改调用处 |
| **适用场景** | 多种产品变体、需要标准化流程 | 配置灵活、追求简洁 API |

## 5. 优点 / 缺点

### 优点 ✅

1. **构建与表示分离**：客户端不需要知道 Computer 内部有多少字段，只需要通过 Builder 接口操作
2. **精细化控制**：Director 可以精确控制构建步骤的顺序，甚至可以在步骤间插入校验逻辑
3. **职责单一**：每个 ConcreteBuilder 只负责一种配置风格，符合单一职责原则（SRP）
4. **易于扩展**：新增一种电脑配置（如 `ServerComputerBuilder`）只需新建一个类，无需修改现有代码（符合开闭原则 OCP）
5. **防止半成品**：`build()` 或 `get_result()` 中可以加入完整性校验

### 缺点 ❌

1. **代码量增加**：需要定义 Builder 接口、多个 ConcreteBuilder、Director，对于简单对象来说"杀鸡用牛刀"
2. **类爆炸风险**：如果每种产品变体都需要一个新的 ConcreteBuilder 子类，类的数量会快速增长
3. **Product 与 Builder 的耦合**：Builder 需要了解 Product 的内部结构，Product 的字段变更可能波及所有 Builder
4. **过度设计风险**：如果计算机只有 2～3 个可选部件且变化较少，直接用带默认参数的构造函数或 factory 函数会更简洁

## 6. Python 生态举例

### 6.1 Pandas DataFrame Builder 风格

Pandas 的 `DataFrame` 没有显式使用 Builder 模式，但其构造方式天然支持 Builder 风格——你可以分步骤设置数据、索引、列名，最终得到一个完整的 DataFrame：

```python
import pandas as pd

# 分步构造，类似 Builder 风格
df = (pd.DataFrame()
      .assign(name=["Alice", "Bob"])
      .assign(age=[25, 30])
      .set_index("name"))

# 等价于
df = pd.DataFrame({"age": [25, 30]}, index=["Alice", "Bob"])
df.index.name = "name"
```

`assign()` 和 `set_index()` 返回新的 DataFrame，实现了类似链式调用的效果。

### 6.2 Requests 库的 PreparedRequest

`requests` 库内部使用了一种类 Builder 模式来构造 HTTP 请求。`Request` 对象承载了用户的配置，`PreparedRequest` 则是"构建完成的产物"：

```python
from requests import Request, Session

# Request 类似 Builder，PreparedRequest 类似 Product
req = Request("POST", "https://httpbin.org/post",
              data={"key": "value"},
              headers={"Content-Type": "application/json"})

session = Session()
prepared = session.prepare_request(req)  # 类似 get_result()
response = session.send(prepared)
```

这里 `Request` 收集配置 → `prepare_request()` 组装成可发送的 `PreparedRequest` → 最后由 `Session` 发送。构建过程中的 URL 编码、header 合并、body 序列化等复杂逻辑对用户透明。

### 6.3 Django ORM QuerySet 链式构建

Django ORM 的 `QuerySet` 是流式 Builder 在 Python 中最经典的例子。每一个过滤/排序方法都返回一个新的 `QuerySet`，支持无限链式调用：

```python
from myapp.models import Product

# 每次 .filter()/.exclude()/.order_by() 都返回一个新的 QuerySet
# 相当于 FluentComputerBuilder 的每个 .cpu()/.ram() 方法
# 真正的 SQL 查询在迭代时（或 .first()）才执行，相当于 build()
products = (
    Product.objects
    .filter(category="electronics")
    .exclude(price__lt=100)
    .order_by("-created_at")
    .select_related("manufacturer")
)[:10]
```

QuerySet 的"延迟求值"特性还增加了一层优化：不会在每次链式调用后都立即查询数据库，而是在真正需要数据时才一次性构造 SQL 并执行——这与 Builder 模式的 `get_result()` / `build()` 触发最终产物生成的思路如出一辙。

### 6.4 OpenCV VideoWriter 分布式构造

OpenCV 的 `VideoWriter` 构造过程体现了"先配置、后使用"的思想：

```python
import cv2

# 第一步：构造对象（类似 Builder 的配置阶段）
writer = cv2.VideoWriter(
    "output.mp4",
    cv2.VideoWriter_fourcc(*"mp4v"),
    30.0,
    (1920, 1080),
)

# 第二步：逐步写入帧（类似 Builder 的步骤调用）
for frame in frames:
    writer.write(frame)

# 第三步：释放资源（类似 build() / get_result() 完成构建）
writer.release()
```

虽然不是严格的 Builder 模式，但"分布配置 → 分布执行 → 最终产出"的流程体现了相同的设计哲学。
