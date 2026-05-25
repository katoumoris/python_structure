"""
解释器模式 测试套件

测试覆盖：
  - NumberExpression 求值
  - Add / Subtract / Multiply / Divide 表达式
  - 复杂嵌套表达式 (运算符优先级)
  - 变量求值及 Context
  - 解析器：字符串 → AST → 求值全链路
  - 零除错误
  - 括号表达式
"""

import pytest
from behavioral.interpreter.interpreter import (
    Context,
    Expression,
    Number,
    Variable,
    Add,
    Subtract,
    Multiply,
    Divide,
    Parser,
    print_ast,
)


class TestNumberExpression:
    """测试数字表达式（终结符）"""
    def test_number_evaluates_to_its_value(self):
        """NumberExpression 应返回自身的数值"""
        ctx = Context()
        assert Number(42).interpret(ctx) == 42.0
        assert Number(0).interpret(ctx) == 0.0
        assert Number(-7).interpret(ctx) == -7.0
        assert Number(3.14).interpret(ctx) == pytest.approx(3.14)

    def test_number_repr(self):
        """数字表达式的字符串表示"""
        assert repr(Number(42)) == "42"
        assert repr(Number(3.14)) == "3.14"


class TestBinaryExpressions:
    """测试二元运算表达式（非终结符）"""

    @pytest.fixture
    def ctx(self):
        return Context()

    def test_add(self, ctx):
        """加法表达式"""
        expr = Add(Number(3), Number(4))
        assert expr.interpret(ctx) == 7.0

    def test_subtract(self, ctx):
        """减法表达式"""
        expr = Subtract(Number(10), Number(3))
        assert expr.interpret(ctx) == 7.0

    def test_multiply(self, ctx):
        """乘法表达式"""
        expr = Multiply(Number(6), Number(7))
        assert expr.interpret(ctx) == 42.0

    def test_divide(self, ctx):
        """除法表达式"""
        expr = Divide(Number(10), Number(2))
        assert expr.interpret(ctx) == 5.0

    def test_divide_by_zero(self, ctx):
        """除零应抛出 ZeroDivisionError"""
        expr = Divide(Number(10), Number(0))
        with pytest.raises(ZeroDivisionError, match="除数不能为零"):
            expr.interpret(ctx)

    def test_nested_expression(self, ctx):
        """测试复杂嵌套表达式：3 + 5 * 2 = 13"""
        # AST: (3 + (5 * 2))
        expr = Add(
            Number(3),
            Multiply(Number(5), Number(2)),
        )
        assert expr.interpret(ctx) == 13.0

    def test_nested_with_subtract_and_divide(self, ctx):
        """测试混合运算：(10 - 2) / 4 = 2"""
        expr = Divide(
            Subtract(Number(10), Number(2)),
            Number(4),
        )
        assert expr.interpret(ctx) == 2.0

    def test_representation(self, ctx):
        """测试 S-表达式形式的字符串表示"""
        expr = Add(Number(1), Multiply(Number(2), Number(3)))
        assert repr(expr) == "(1 + (2 * 3))"

        expr2 = Divide(Subtract(Number(10), Number(2)), Number(4))
        assert repr(expr2) == "((10 - 2) / 4)"


class TestVariableExpression:
    """测试变量表达式"""

    def test_variable_evaluation(self):
        """变量应从 Context 中获取值"""
        ctx = Context()
        ctx.set("x", 10)
        ctx.set("y", 20)
        assert Variable("x").interpret(ctx) == 10.0
        assert Variable("y").interpret(ctx) == 20.0

    def test_variable_not_defined(self):
        """未定义变量应抛出 KeyError"""
        ctx = Context()
        with pytest.raises(KeyError, match="变量 'unknown' 未定义"):
            Variable("unknown").interpret(ctx)

    def test_expression_with_variables(self):
        """含变量的表达式求值"""
        ctx = Context()
        ctx.set("a", 2)
        ctx.set("b", 3)
        ctx.set("c", 4)
        # a * b + c = 2 * 3 + 4 = 10
        expr = Add(
            Multiply(Variable("a"), Variable("b")),
            Variable("c"),
        )
        assert expr.interpret(ctx) == 10.0

    def test_variable_repr(self):
        """变量表达式的字符串表示"""
        assert repr(Variable("foo")) == "foo"
        assert repr(Variable("_bar")) == "_bar"


class TestParser:
    """测试递归下降解析器"""

    @pytest.fixture
    def parser(self):
        return Parser()

    def test_simple_number(self, parser):
        """解析单个数字"""
        ast = parser.parse("42")
        assert isinstance(ast, Number)
        assert ast.interpret(Context()) == 42.0

    def test_simple_addition(self, parser):
        """解析简单加法"""
        ast = parser.parse("1 + 2")
        assert ast.interpret(Context()) == 3.0
        assert repr(ast) == "(1 + 2)"

    def test_operator_precedence(self, parser):
        """乘法优先级高于加法"""
        ast = parser.parse("3 + 4 * 2")
        # 应为 3 + (4 * 2) = 11，而非 (3 + 4) * 2 = 14
        assert ast.interpret(Context()) == 11.0
        assert repr(ast) == "(3 + (4 * 2))"

    def test_left_associativity(self, parser):
        """运算符为左结合"""
        ast = parser.parse("10 - 3 - 2")
        # 应为 (10 - 3) - 2 = 5，而非 10 - (3 - 2) = 9
        assert ast.interpret(Context()) == 5.0
        assert repr(ast) == "((10 - 3) - 2)"

    def test_parentheses(self, parser):
        """括号可以改变运算顺序"""
        ast = parser.parse("(3 + 4) * 2")
        assert ast.interpret(Context()) == 14.0
        assert repr(ast) == "((3 + 4) * 2)"

    def test_nested_parentheses(self, parser):
        """多层嵌套括号"""
        ast = parser.parse("((1 + 2) * (3 + 4)) / 7")
        assert ast.interpret(Context()) == 3.0  # (3 * 7) / 7

    def test_variable_in_expression(self, parser):
        """解析含变量的表达式"""
        ast = parser.parse("x + 3 * y")
        ctx = Context()
        ctx.set("x", 2)
        ctx.set("y", 4)
        # 2 + 3 * 4 = 14
        assert ast.interpret(ctx) == 14.0
        # 验证 AST 结构
        assert repr(ast) == "(x + (3 * y))"

    def test_trailing_junk(self, parser):
        """输入末尾有未预期的 token 应报错"""
        with pytest.raises(SyntaxError, match="意外的 token"):
            parser.parse("1 + 2 3")

    def test_incomplete_expression(self, parser):
        """不完整的表达式应报错"""
        with pytest.raises(SyntaxError, match="表达式不完整"):
            parser.parse("1 +")

    def test_unmatched_paren(self, parser):
        """括号不匹配应报错"""
        with pytest.raises(SyntaxError, match="期望 '\\)'"):
            parser.parse("(1 + 2")


class TestPrintAST:
    """测试 print_ast 输出（不验证输出内容，仅确保不抛异常）"""

    def test_print_ast_no_error(self, capsys):
        """print_ast 对各类节点不应抛异常"""
        ast = Add(
            Number(1),
            Multiply(Variable("x"), Number(2)),
        )
        print_ast(ast)
        captured = capsys.readouterr()
        assert "Add" in captured.out
        assert "Number(1)" in captured.out
        assert "Multiply" in captured.out
        assert "Variable(x)" in captured.out
        assert "Number(2)" in captured.out


class TestFullPipeline:
    """端到端测试：字符串 → 解析 → AST 打印 → 求值"""

    def test_full_pipeline(self, capsys):
        """完整流程测试"""
        parser = Parser()
        source = "(a + b) * (c - d) / e"
        ast = parser.parse(source)

        # 打印 AST 结构
        print(f"输入表达式: {source}")
        print(f"S-表达式: {ast}")
        print("AST 树结构:")
        print_ast(ast)

        # 设置变量并求值
        ctx = Context()
        ctx.set("a", 10)
        ctx.set("b", 6)
        ctx.set("c", 8)
        ctx.set("d", 4)
        ctx.set("e", 2)

        result = ast.interpret(ctx)
        # (10 + 6) * (8 - 4) / 2 = 16 * 4 / 2 = 32
        assert result == 32.0

        print(f"求值结果: {result}")

        # 验证输出包含关键信息
        captured = capsys.readouterr()
        assert "输入表达式" in captured.out
        assert "S-表达式" in captured.out
        assert "AST 树结构" in captured.out
        assert "求值结果" in captured.out
        assert "32.0" in captured.out
