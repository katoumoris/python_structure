# 装饰器模式 (Decorator Pattern)

## 一、意图

**动态地给对象添加额外的职责。** 装饰器模式提供了一种比继承更灵活的方式来扩展对象的功能。

## 二、问题背景

### 继承的困境：子类爆炸

假设咖啡店需要计算各种饮料 + 调料的组合价格。如果用**继承**来建模，可能会产生：

```
Beverage
  ├── Espresso
  ├── HouseBlend
  ├── EspressoWithMilk
  ├── EspressoWithMocha
  ├── EspressoWithMilkAndMocha
  ├── EspressoWithMilkMochaAndWhip
  ├── HouseBlendWithMilk
  ├── HouseBlendWithSoy
  ├── ...
```

当有 N 种饮料和 M 种调料时，理论上需要 N × 2^M 个子类才能覆盖所有组合。**子类爆炸 (Class Explosion)** 使得代码不可维护。

### 装饰器模式的解决思路

装饰器模式通过**组合 + 递归包装**代替静态继承：

```
Whip(Mocha(Milk(Espresso())))
```

6 个类（1 个抽象 + 2 个具体组件 + 4 个具体装饰器）就能覆盖所有 N × 2^M 种组合，且支持运行时动态组合。

## 三、适用场景

| 场景 | 举例 |
|------|------|
| 功能组合 | 咖啡 + 多种调料、Pizza + 多种配料 |
| 中间件/拦截器 | Web 框架的请求处理管道 |
| I/O 包装 | 为流添加缓冲、压缩、加密 |
| UI 组件 | 为窗口添加滚动条、边框、阴影 |
| 权限控制 | 逐层叠加认证、授权、日志检查 |

## 四、类图

```mermaid
classDiagram
    class Beverage {
        <<interface>>
        +cost() float
        +description() str
    }

    class Espresso {
        +cost() float
        +description() str
    }

    class HouseBlend {
        +cost() float
        +description() str
    }

    class CondimentDecorator {
        <<abstract>>
        -_beverage: Beverage
        +cost() float
        +description() str
    }

    class Milk {
        +cost() float
        +description() str
    }

    class Mocha {
        +cost() float
        +description() str
    }

    class Soy {
        +cost() float
        +description() str
    }

    class Whip {
        +cost() float
        +description() str
    }

    Beverage <|-- Espresso
    Beverage <|-- HouseBlend
    Beverage <|-- CondimentDecorator
    CondimentDecorator <|-- Milk
    CondimentDecorator <|-- Mocha
    CondimentDecorator <|-- Soy
    CondimentDecorator <|-- Whip
    CondimentDecorator o-- Beverage : wraps
```

## 五、实现细节

### 5.1 双重关系：「继承 + 组合」

`CondimentDecorator` 同时做了两件事：

1. **继承 `Beverage`** —— 保证装饰器自身也是 `Beverage`，可以被客户代码无差别使用
2. **组合 `Beverage`**（`self._beverage`）—— 持有被包装对象的引用，实现委托

### 5.2 递归包装机制

```
Whip(Mocha(Milk(Espresso())))  ← 从构造看：最内层先构造，最外层最后包装
```

运行时调用链（以 `cost()` 为例）：

```
whip.cost()
  → whip._beverage 是 Mocha 对象
  → mocha.cost()
    → mocha._beverage 是 Milk 对象
    → milk.cost()
      → milk._beverage 是 Espresso 对象
      → espresso.cost() = 1.99
      → +0.20 = 2.19
    → +0.20 = 2.39
  → +0.10 = 2.49
```

每一层只关心自己的附加值 `+ N`，然后委托给内层获取累积值，形成**递归累加**。

### 5.3 Python `@` 语法 vs 装饰器设计模式

这是最容易混淆的概念，但它们解决的是不同层次的问题：

| 维度 | Python `@` 语法（函数装饰器） | GOF 装饰器模式 |
|------|---------------------------|---------------|
| **作用目标** | 函数、方法、类（编译/定义时） | 对象实例（运行时） |
| **时机** | 定义时静态包裹 | 运行时动态组合 |
| **本质** | 高阶函数语法糖 | 面向对象组合结构 |
| **灵活性** | 定义后不可拆分 | 可任意加减、重排包装层 |
| **典型示例** | `@staticmethod`、`@property` | `io.BufferedReader`、Flask 中间件 |

**记忆口诀：**
- `@语法`：给**函数**穿衣服（定义时就穿好了，脱不掉）
- 装饰器模式：给**对象**穿衣服（随时穿、随时脱、穿几件都行）

## 六、优点与缺点

### 优点

- **避免子类爆炸** —— 用组合代替继承，M 种装饰器覆盖所有组合
- **运行时灵活性** —— 可以在运行时动态增减职责，这是继承做不到的
- **单一职责原则** —— 每个装饰器只关心一种附加行为
- **开闭原则** —— 新增装饰器无需修改现有代码
- **可叠加** —— 同一装饰器可多次使用（双倍摩卡！）

### 缺点

- **大量小类** —— 每种装饰器都需要一个独立类
- **构造复杂** —— 多层嵌套的构造代码可读性差
- **顺序敏感** —— 装饰器顺序可能影响最终行为（尤其是涉及状态时）
- **调试困难** —— 多层委托的调用栈难以追踪
- **类型标识** —— 被多层包装后，原始对象的类型被「遮蔽」

## 七、Python 生态中的实际举例

### 7.1 `io` 模块 —— 流装饰器

Python 标准库 `io` 模块是装饰器模式的经典应用：

```python
import io

# 最内层：原始字节流
raw = io.FileIO("data.bin", "r")

# 第1层包装：添加缓冲
buffered = io.BufferedReader(raw)

# 第2层包装：字节 → 文本解码
text = io.TextIOWrapper(buffered, encoding="utf-8")

# 第3层包装：添加行缓冲（可选）
line_buf = io.TextIOWrapper(
    io.BufferedReader(io.FileIO("data.bin", "r")),
    encoding="utf-8"
)

# 每一层都保持相同的 read/write 接口
print(text.read())
```

这正是装饰器模式的精髓：**每一层添加新的职责，同时保持相同的接口。**

### 7.2 `functools.wraps` —— Python 函数装饰器约定

```python
from functools import wraps

def log_call(func):
    @wraps(func)  # 保留被包装函数的元信息（__name__, __doc__ 等）
    def wrapper(*args, **kwargs):
        print(f"调用 {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

@log_call
def greet(name):
    """向某人问好"""
    return f"你好, {name}!"

# wraps 确保 greet.__name__ 仍然是 "greet" 而非 "wrapper"
print(greet.__name__)  # "greet"
print(greet.__doc__)   # "向某人问好"
```

`@wraps` 是 Python 函数装饰器中的约定，用于确保被装饰函数的**元数据不被丢失**，类似 GOF 装饰器模式中「保持相同接口」的设计原则。

### 7.3 Flask / Django 中间件

Web 框架的中间件是装饰器模式思想的最佳实践：

```python
# Flask 示例
@app.route("/api/data")
@login_required      # 第1层：认证
@rate_limit("10/m")  # 第2层：限流
@cache_for(60)       # 第3层：缓存
def get_data():
    return {"data": [...]}
```

每个装饰器添加一层横切关注点（认证 → 限流 → 缓存），层层包裹核心的业务逻辑，这正是装饰器模式的核心思想。

## 八、相关模式

| 模式 | 关系 |
|------|------|
| **适配器模式** | 适配器改变接口，装饰器保持接口；两者都使用组合 |
| **组合模式** | 装饰器是「退化」的组合，只有一条递归链而非树 |
| **策略模式** | 策略改变「内核」行为，装饰器添加「外壳」行为 |
| **代理模式** | 代理控制访问，装饰器添加功能；结构相似但意图不同 |
| **责任链模式** | 都使用链式调用，但链中各节点可以终止传递（装饰器不行） |

## 九、运行测试

```bash
cd /Users/katoumori/code/Learn_py/python_structure/structural/decorator
python -m pytest test_decorator.py -v
```

## 十、参考

- Gamma, E. et al. *Design Patterns: Elements of Reusable Object-Oriented Software*
- Python `io` 模块文档: [https://docs.python.org/3/library/io.html](https://docs.python.org/3/library/io.html)
- `functools.wraps` 文档: [https://docs.python.org/3/library/functools.html](https://docs.python.org/3/library/functools.html)
