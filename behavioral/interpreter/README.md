# 解释器模式 (Interpreter Pattern)

## 问题背景

在软件开发中，经常需要解析和执行**特定领域语言 (Domain-Specific Language, DSL)** —— 比如数学表达式、正则表达式、SQL 查询语句、配置文件规则等。这些语言虽然不如通用编程语言复杂，但仍需要：
- **词法分析**：将字符串拆分为 token（标记）
- **语法分析**：按文法规则构建抽象语法树 (AST)
- **求值/执行**：遍历 AST 并执行语义动作

**解释器模式**提供了一种优雅的方式：为每种文法规则定义一个表达式类，通过组合这些类构建 AST，再递归解释执行。

```
输入字符串 ──► 词法分析 (Tokenize) ──► 语法分析 (Parse) ──► AST ──► 递归求值 (Interpret)
```

## 适用场景

| 场景 | 说明 |
|------|------|
| **数学表达式引擎** | 动态解析并计算用户输入的表达式，如计算器、公式引擎 |
| **正则表达式引擎** | 将正则模式编译为状态机/表达式树，对字符串执行匹配 |
| **SQL 解析器** | 解析 SQL 语句为 AST，用于查询优化、ORM 转换等 |
| **规则引擎** | 业务规则的条件表达式（如 `age > 18 AND status == "active"`) |
| **模板表达式** | 模板引擎中的表达式求值，如 `{{ user.name \| uppercase }}` |
| **配置文件 DSL** | 自定义配置语言的解析与校验 |

## AST 结构示意

以下为本实现中表达式 `(a + b) * (c - d) / 2` 的 AST 结构：

```mermaid
graph TD
    A["Divide ( / )"] --> B["Multiply ( * )"]
    A --> C["Number(2)"]

    B --> D["Add ( + )"]
    B --> E["Subtract ( - )"]

    D --> F["Variable(a)"]
    D --> G["Variable(b)"]

    E --> H["Variable(c)"]
    E --> I["Variable(d)"]
```

**树结构说明**：

- **叶节点（终结符）**：`Number`（数字）、`Variable`（变量）—— 对应文法的最基本单元
- **内部节点（非终结符）**：`Add`、`Subtract`、`Multiply`、`Divide` —— 每个节点有左右两个子节点
- **求值过程**：从根节点开始，递归向下求值，最终在根节点返回计算结果

## 实现细节

### 类层次结构

```
Expression (抽象基类)
├── Number          —— 终结符：字面量数字
├── Variable        —— 终结符：变量引用
├── Add             —— 非终结符：加法
├── Subtract        —— 非终结符：减法
├── Multiply        —— 非终结符：乘法
└── Divide          —— 非终结符：除法
```

### 核心组件详解

#### 1. Context（上下文）

```python
class Context:
    """存储变量的值，作为求值时的环境"""
    _variables: Dict[str, float]
```

- 变量名 → 浮点数的简单映射
- `interpret()` 方法接收 `context` 参数，从中读取变量值

#### 2. Expression（抽象表达式）

```python
class Expression:
    def interpret(self, context: Context) -> float:
        raise NotImplementedError
```

- 所有节点的公共接口
- 每种表达式只需实现 `interpret` 方法

#### 3. 终结符表达式

- **Number**：直接返回存储的数值，不依赖 context
- **Variable**：从 context 中按名称查找值

#### 4. 非终结符表达式

- 每个二元运算符节点持有 `left` 和 `right` 两个子表达式
- `interpret()` 实现：先递归求值左右子树，再执行运算

#### 5. 递归下降解析器 (Parser)

解析器的文法（EBNF 表示）：

```
expr   → term   ( ('+' | '-') term   )*
term   → factor ( ('*' | '/') factor )*
factor → NUMBER | VARIABLE | '(' expr ')'
```

**设计要点**：

- **运算符优先级**：`expr` 处理 `+`/`-`，`term` 处理 `*`/`/`。`expr` 先调用 `term`，因此 `*`/`/` 在 AST 中更深，优先级更高
- **左结合性**：`while` 循环在同层级不断构建左结合的节点，确保 `1 - 2 - 3` 求值为 `(1 - 2) - 3 = -4`
- **括号处理**：在 `factor()` 中检测 `(`，递归调用 `expr()` 后消费 `)`，自然支持嵌套

**求值复杂度**：时间复杂度 O(n)，n 为 AST 节点数量；空间复杂度 O(h)，h 为树的深度（递归栈深度）。

## 优点

| 优点 | 说明 |
|------|------|
| **易于扩展** | 新增运算符只需添加新的 Expression 子类，不改动现有代码（开闭原则） |
| **文法即代码** | 每个文法规则对应一个类，结构清晰，与 BNF 文法一一对应 |
| **AST 可复用** | 构建好的 AST 可多次求值（只需更换 Context 中的变量值） |
| **可组合性强** | 表达式对象可以任意嵌套组合，表达任意复杂度的语句 |
| **调试友好** | AST 可以被打印、遍历、可视化，方便理解和调试 |

## 缺点

| 缺点 | 说明 |
|------|------|
| **类爆炸** | 复杂文法会产生大量类。一条 SQL 的文法规则可能有上百种，导致类数量膨胀 |
| **性能开销** | 递归求值和大量对象创建会带来性能开销，高频场景需考虑缓存或 JIT 编译 |
| **不适合复杂文法** | ⚠️ **关键警告**：当文法规则超过约 20 条或包含复杂语义时，解释器模式会迅速变得难以维护。此时应使用专业的解析器生成器 |
| **解析器实现复杂** | 手写递归下降解析器对复杂语言容易出错（左递归、回溯等），不如使用生成器可靠 |
| **缺乏优化机会** | 解释型执行没有编译器优化（常量折叠、死代码消除等），性能低于编译执行 |

### 何时不应使用解释器模式

- 语言文法超过 ~20 条规则
- 需要高性能（考虑编译为字节码或机器码）
- 已有成熟的解析器生成器或库可用
- 语言规则频繁变动（每次增加规则都要新增类）

## Python 生态中的相关实践

| 工具/库 | 类型 | 说明 |
|---------|------|------|
| **[`ast`](https://docs.python.org/3/library/ast.html)** | 标准库 | Python 内置的 AST 模块，可将 Python 源码解析为 AST，也可动态构建和编译 AST 节点。本质上是解释器模式在语言级别的大规模应用 |
| **[`re`](https://docs.python.org/3/library/re.html)** | 标准库 | 正则表达式引擎，内部将正则模式编译为模式对象（类似解释器模式中的表达式树），对字符串执行匹配 |
| **[`dateutil.parser`](https://dateutil.readthedocs.io/)** | 第三方 | 日期解析器，能够解析几乎所有常见日期格式的字符串。内部使用了解释器模式的变体 |
| **[PLY](https://github.com/dabeaz/ply)** | 第三方 | Python Lex-Yacc，经典的 LALR(1) 解析器生成器。输入文法规则，自动生成词法分析器和语法分析器，远比手写解释器模式更适合复杂语言 |
| **[Lark](https://github.com/lark-parser/lark)** | 第三方 | 现代化的 Earley/LALR(1) 解析器库，支持自动 AST 构建和语法树转换。语法简洁，性能优秀，适合中大型 DSL 项目 |
| **[pyparsing](https://github.com/pyparsing/pyparsing)** | 第三方 | 纯 Python 的解析组合子库，无需单独的语法文件，直接在 Python 代码中定义文法。适合中小规模解析任务 |

## 目录结构

```
interpreter/
├── __init__.py
├── interpreter.py        # 核心实现
├── test_interpreter.py   # 测试套件
└── README.md             # 本文档
```

## 运行方式

```bash
# 直接运行演示
python interpreter.py

# 运行测试
pytest test_interpreter.py -v

# 运行 doctest
python -m doctest interpreter.py -v
```
