"""
解释器模式 (Interpreter Pattern) 实现

为语言定义文法表示，并提供一个解释器来处理该文法中的句子。
本实现演示：
  - 抽象语法树 (AST) 的手工构建
  - 递归求值
  - 递归下降解析器

模块组件：
  Context      —— 变量字典，存储变量名 → 值映射
  Expression   —— 抽象表达式（接口）
  Number       —— 终结符表达式：字面量数字
  Variable     —— 终结符表达式：变量名
  Add/Sub/Mul/Div —— 非终结符表达式：二元运算
  Parser       —— 递归下降解析器，将字符串转为 AST
"""

from __future__ import annotations
from typing import Dict


# ── 上下文 ──────────────────────────────────────────────
class Context:
    """上下文：存储变量名与其对应值的映射。

    解释器在执行求值时，会从 Context 中读取变量的实际值。
    如果变量未定义，则抛出 KeyError。

    >>> ctx = Context()
    >>> ctx.set("x", 3)
    >>> ctx.get("x")
    3
    """

    def __init__(self) -> None:
        self._variables: Dict[str, float] = {}

    def set(self, name: str, value: float) -> None:
        """设置变量"""
        self._variables[name] = value

    def get(self, name: str) -> float:
        """获取变量值，若未定义则抛异常"""
        if name not in self._variables:
            raise KeyError(f"变量 '{name}' 未定义")
        return self._variables[name]


# ── 抽象表达式 ──────────────────────────────────────────
class Expression:
    """抽象表达式：定义 interpret(context) 接口。

    所有表达式节点（终结符与非终结符）均需实现此方法。
    求值过程自顶向下递归：每个节点调用 interpret，叶节点返回具体值，
    内部节点则递归求值左右子树后做运算。
    """

    def interpret(self, context: Context) -> float:
        """在给定上下文中求值表达式，返回浮点数"""
        raise NotImplementedError("子类必须实现 interpret 方法")


# ── 终结符表达式 ────────────────────────────────────────
class Number(Expression):
    """数字表达式：直接返回存储的数值。

    终结符，没有子节点。

    >>> Number(42).interpret(Context())
    42.0
    """

    def __init__(self, value: float) -> None:
        self.value = value

    def interpret(self, context: Context) -> float:
        return float(self.value)

    def __repr__(self) -> str:
        return str(self.value)


class Variable(Expression):
    """变量表达式：从上下文中获取变量对应的值。

    终结符，没有子节点。

    >>> ctx = Context()
    >>> ctx.set("x", 10)
    >>> Variable("x").interpret(ctx)
    10.0
    """

    def __init__(self, name: str) -> None:
        self.name = name

    def interpret(self, context: Context) -> float:
        return context.get(self.name)

    def __repr__(self) -> str:
        return self.name


# ── 非终结符表达式（二元运算）───────────────────────────
class Add(Expression):
    """加法表达式：左子树 + 右子树。

    >>> Add(Number(1), Number(2)).interpret(Context())
    3.0
    """

    def __init__(self, left: Expression, right: Expression) -> None:
        self.left = left
        self.right = right

    def interpret(self, context: Context) -> float:
        return self.left.interpret(context) + self.right.interpret(context)

    def __repr__(self) -> str:
        return f"({self.left} + {self.right})"


class Subtract(Expression):
    """减法表达式：左子树 - 右子树。

    >>> Subtract(Number(5), Number(3)).interpret(Context())
    2.0
    """

    def __init__(self, left: Expression, right: Expression) -> None:
        self.left = left
        self.right = right

    def interpret(self, context: Context) -> float:
        return self.left.interpret(context) - self.right.interpret(context)

    def __repr__(self) -> str:
        return f"({self.left} - {self.right})"


class Multiply(Expression):
    """乘法表达式：左子树 * 右子树。

    >>> Multiply(Number(3), Number(4)).interpret(Context())
    12.0
    """

    def __init__(self, left: Expression, right: Expression) -> None:
        self.left = left
        self.right = right

    def interpret(self, context: Context) -> float:
        return self.left.interpret(context) * self.right.interpret(context)

    def __repr__(self) -> str:
        return f"({self.left} * {self.right})"


class Divide(Expression):
    """除法表达式：左子树 / 右子树。

    >>> Divide(Number(10), Number(2)).interpret(Context())
    5.0
    """

    def __init__(self, left: Expression, right: Expression) -> None:
        self.left = left
        self.right = right

    def interpret(self, context: Context) -> float:
        divisor = self.right.interpret(context)
        if divisor == 0:
            raise ZeroDivisionError("除数不能为零")
        return self.left.interpret(context) / divisor

    def __repr__(self) -> str:
        return f"({self.left} / {self.right})"


# ── 递归下降解析器 ──────────────────────────────────────
class Parser:
    """递归下降解析器：将中缀数学表达式字符串解析为 AST。

    支持：整数/浮点数、变量名、+ - * / 运算、括号
    运算符优先级（由低到高）：
      + -   (左结合)
      * /   (左结合)

    用法:
        >>> parser = Parser()
        >>> ast = parser.parse("3 + 4 * 2")
        >>> ast
        (3 + (4 * 2))
        >>> ast.interpret(Context())
        11.0

    文法（EBNF 表示）:
        expr   → term   ( ('+' | '-') term   )*
        term   → factor ( ('*' | '/') factor )*
        factor → NUMBER | VARIABLE | '(' expr ')'
    """

    def __init__(self) -> None:
        self._tokens: list[str] = []
        self._pos: int = 0

    # ── 词法分析 ──
    @staticmethod
    def _tokenize(source: str) -> list[str]:
        """将输入字符串拆分为 token 列表。

        规则：跳过空白字符，将数字、变量名、运算符、括号各作为一个 token。
        """
        tokens: list[str] = []
        i = 0
        n = len(source)
        while i < n:
            ch = source[i]
            if ch.isspace():
                i += 1
                continue
            if ch.isdigit() or ch == ".":
                # 数字：支持整数和小数
                start = i
                while i < n and (source[i].isdigit() or source[i] == "."):
                    i += 1
                tokens.append(source[start:i])
                continue
            if ch.isalpha() or ch == "_":
                # 变量名：字母或下划线开头，后续可为字母/数字/下划线
                start = i
                while i < n and (source[i].isalnum() or source[i] == "_"):
                    i += 1
                tokens.append(source[start:i])
                continue
            # 单字符运算符或括号
            tokens.append(ch)
            i += 1
        return tokens

    # ── 工具方法 ──
    def _peek(self) -> str | None:
        """查看当前 token，不消耗"""
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return None

    def _advance(self) -> str:
        """消耗当前 token 并返回"""
        token = self._tokens[self._pos]
        self._pos += 1
        return token

    def _expect(self, expected: str) -> str:
        """期望当前 token 为 expected，否则报错"""
        token = self._peek()
        if token != expected:
            raise SyntaxError(
                f"期望 '{expected}'，得到 '{token}' (位置 {self._pos})"
            )
        return self._advance()

    # ── 语法分析（递归下降） ──
    def parse(self, source: str) -> Expression:
        """解析表达式字符串，返回 AST 根节点"""
        self._tokens = self._tokenize(source)
        self._pos = 0
        ast = self._expr()
        if self._peek() is not None:
            raise SyntaxError(
                f"意外的 token: '{self._peek()}' (位置 {self._pos})"
            )
        return ast

    def _expr(self) -> Expression:
        """expr → term ( ('+' | '-') term )*"""
        node = self._term()
        while self._peek() in ("+", "-"):
            op = self._advance()
            right = self._term()
            if op == "+":
                node = Add(node, right)
            else:
                node = Subtract(node, right)
        return node

    def _term(self) -> Expression:
        """term → factor ( ('*' | '/') factor )*"""
        node = self._factor()
        while self._peek() in ("*", "/"):
            op = self._advance()
            right = self._factor()
            if op == "*":
                node = Multiply(node, right)
            else:
                node = Divide(node, right)
        return node

    def _factor(self) -> Expression:
        """factor → NUMBER | VARIABLE | '(' expr ')'"""
        token = self._peek()
        if token is None:
            raise SyntaxError("表达式不完整")
        # 括号子表达式
        if token == "(":
            self._advance()
            node = self._expr()
            self._expect(")")
            return node
        # 数字
        if token[0].isdigit():
            self._advance()
            value = float(token) if "." in token else int(token)
            return Number(value)
        # 变量
        if token[0].isalpha() or token[0] == "_":
            self._advance()
            return Variable(token)
        raise SyntaxError(f"无法识别的 token: '{token}' (位置 {self._pos})")


# ── AST 可视化工具 ──
def print_ast(node: Expression, indent: int = 0) -> None:
    """递归打印 AST 结构（树状缩进）"""
    prefix = "  " * indent
    if isinstance(node, Number):
        print(f"{prefix}Number({node.value})")
    elif isinstance(node, Variable):
        print(f"{prefix}Variable({node.name})")
    elif isinstance(node, Add):
        print(f"{prefix}Add")
        print_ast(node.left, indent + 1)
        print_ast(node.right, indent + 1)
    elif isinstance(node, Subtract):
        print(f"{prefix}Subtract")
        print_ast(node.left, indent + 1)
        print_ast(node.right, indent + 1)
    elif isinstance(node, Multiply):
        print(f"{prefix}Multiply")
        print_ast(node.left, indent + 1)
        print_ast(node.right, indent + 1)
    elif isinstance(node, Divide):
        print(f"{prefix}Divide")
        print_ast(node.left, indent + 1)
        print_ast(node.right, indent + 1)
    else:
        print(f"{prefix}{type(node).__name__}")


# ── 演示入口 ──
if __name__ == "__main__":
    print("=" * 60)
    print("解释器模式演示 — 数学表达式求值")
    print("=" * 60)

    # 1. 手工构建 AST 并求值
    print("\n[1] 手工构建 AST：3 + 5 * 2")
    # 构建: 3 + (5 * 2)
    ast_manual = Add(
        Number(3),
        Multiply(Number(5), Number(2)),
    )
    context = Context()
    print(f"    AST 结构: {ast_manual}")
    print(f"    求值结果: {ast_manual.interpret(context)}")

    # 2. 使用变量
    print("\n[2] 变量求值：x * (y + 10)  where x=3, y=2")
    context.set("x", 3)
    context.set("y", 2)
    ast_var = Multiply(
        Variable("x"),
        Add(Variable("y"), Number(10)),
    )
    print(f"    AST 结构: {ast_var}")
    print(f"    求值结果: {ast_var.interpret(context)}")

    # 3. 解析器使用
    print("\n[3] 解析器：从字符串生成 AST 并求值")
    parser = Parser()
    source = "3 + 4 * (2 - 1)"
    ast_parsed = parser.parse(source)
    print(f"    输入:  {source}")
    print(f"    AST:   {ast_parsed}")
    print(f"    结果:  {ast_parsed.interpret(Context())}")

    # 4. 打印 AST 树结构
    print("\n[4] AST 树结构：")
    source2 = "x + 2 * y"
    ast2 = parser.parse(source2)
    print(f"    输入: {source2}")
    print(f"    S-表达式: {ast2}")
    print("    树状结构:")
    print_ast(ast2)

    # 5. 复杂表达式
    print("\n[5] 复杂表达式：")
    source3 = "(a + b) * (c - d) / 2"
    ast3 = parser.parse(source3)
    ctx3 = Context()
    for var, val in (("a", 10), ("b", 6), ("c", 8), ("d", 4)):
        ctx3.set(var, val)
    print(f"    输入:  {source3}")
    print(f"    AST:   {ast3}")
    print(f"    变量:  a=10, b=6, c=8, d=4")
    print(f"    结果:  {ast3.interpret(ctx3)}")
    print("\n    AST 树状结构:")
    print_ast(ast3)

    print("\n" + "=" * 60)
    print("演示结束")
    print("=" * 60)
