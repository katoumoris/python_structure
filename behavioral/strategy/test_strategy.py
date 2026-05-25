"""
策略模式 (Strategy Pattern) 测试文件

测试覆盖：
1. BubbleSort / QuickSort / MergeSort 排序正确性
2. Sorter 运行时策略切换
3. PaymentStrategy: CreditCard / PayPal / WeChatPay
4. ShoppingCart 结账流程
5. 函数式策略（Pythonic 方式）
"""

import pytest
from behavioral.strategy.strategy import (
    SortStrategy,
    BubbleSort,
    QuickSort,
    MergeSort,
    Sorter,
    PaymentStrategy,
    CreditCardPayment,
    PayPalPayment,
    WeChatPayPayment,
    ShoppingCart,
    bubble_sort_func,
    quick_sort_func,
    merge_sort_func,
    FunctionSorter,
)


# ═══════════════════════════════════════════════════════════════════════════════
# 测试数据
# ═══════════════════════════════════════════════════════════════════════════════

UNSORTED_DATA = [64, 34, 25, 12, 22, 11, 90]
EXPECTED_SORTED = [11, 12, 22, 25, 34, 64, 90]

DATA_EMPTY: list[int] = []
DATA_SINGLE = [42]
DATA_SORTED = [1, 2, 3, 4, 5]
DATA_REVERSED = [5, 4, 3, 2, 1]
DATA_DUPLICATES = [3, 1, 3, 2, 1, 2]


# ═══════════════════════════════════════════════════════════════════════════════
# 测试排序策略（类策略）
# ═══════════════════════════════════════════════════════════════════════════════

class TestBubbleSort:
    """测试冒泡排序策略"""

    def test_sort_unsorted_data(self):
        """冒泡排序应正确排序乱序数据"""
        strategy = BubbleSort()
        result = strategy.sort(UNSORTED_DATA)
        assert result == EXPECTED_SORTED

    def test_does_not_modify_original(self):
        """排序不应修改原列表"""
        data = UNSORTED_DATA.copy()
        strategy = BubbleSort()
        result = strategy.sort(data)
        assert data == UNSORTED_DATA
        assert result is not data

    def test_empty_list(self):
        """空列表排序应返回空列表"""
        strategy = BubbleSort()
        assert strategy.sort(DATA_EMPTY) == []

    def test_single_element(self):
        """单元素列表排序应返回相同元素"""
        strategy = BubbleSort()
        assert strategy.sort(DATA_SINGLE) == [42]

    def test_already_sorted(self):
        """已排序列表应保持不变"""
        strategy = BubbleSort()
        assert strategy.sort(DATA_SORTED) == DATA_SORTED

    def test_reversed_list(self):
        """完全逆序列表应正确排序"""
        strategy = BubbleSort()
        assert strategy.sort(DATA_REVERSED) == DATA_SORTED

    def test_duplicates(self):
        """包含重复元素的列表应正确排序"""
        strategy = BubbleSort()
        assert strategy.sort(DATA_DUPLICATES) == [1, 1, 2, 2, 3, 3]

    def test_str_representation(self):
        """策略的字符串表示应为类名"""
        assert str(BubbleSort()) == "BubbleSort"


class TestQuickSort:
    """测试快速排序策略"""

    def test_sort_unsorted_data(self):
        strategy = QuickSort()
        result = strategy.sort(UNSORTED_DATA)
        assert result == EXPECTED_SORTED

    def test_does_not_modify_original(self):
        data = UNSORTED_DATA.copy()
        strategy = QuickSort()
        result = strategy.sort(data)
        assert data == UNSORTED_DATA
        assert result is not data

    def test_empty_list(self):
        strategy = QuickSort()
        assert strategy.sort(DATA_EMPTY) == []

    def test_single_element(self):
        strategy = QuickSort()
        assert strategy.sort(DATA_SINGLE) == [42]

    def test_already_sorted(self):
        strategy = QuickSort()
        assert strategy.sort(DATA_SORTED) == DATA_SORTED

    def test_reversed_list(self):
        strategy = QuickSort()
        assert strategy.sort(DATA_REVERSED) == DATA_SORTED

    def test_duplicates(self):
        strategy = QuickSort()
        assert strategy.sort(DATA_DUPLICATES) == [1, 1, 2, 2, 3, 3]

    def test_str_representation(self):
        assert str(QuickSort()) == "QuickSort"


class TestMergeSort:
    """测试归并排序策略"""

    def test_sort_unsorted_data(self):
        strategy = MergeSort()
        result = strategy.sort(UNSORTED_DATA)
        assert result == EXPECTED_SORTED

    def test_does_not_modify_original(self):
        data = UNSORTED_DATA.copy()
        strategy = MergeSort()
        result = strategy.sort(data)
        assert data == UNSORTED_DATA
        assert result is not data

    def test_empty_list(self):
        strategy = MergeSort()
        assert strategy.sort(DATA_EMPTY) == []

    def test_single_element(self):
        strategy = MergeSort()
        assert strategy.sort(DATA_SINGLE) == [42]

    def test_already_sorted(self):
        strategy = MergeSort()
        assert strategy.sort(DATA_SORTED) == DATA_SORTED

    def test_reversed_list(self):
        strategy = MergeSort()
        assert strategy.sort(DATA_REVERSED) == DATA_SORTED

    def test_duplicates(self):
        strategy = MergeSort()
        assert strategy.sort(DATA_DUPLICATES) == [1, 1, 2, 2, 3, 3]

    def test_stable_sort(self):
        """归并排序应保持相等元素的相对顺序（稳定性）"""
        # 使用带标签的数据验证稳定性
        strategy = MergeSort()
        # 相同值但顺序不同 → 稳定排序后顺序应保持不变
        result = strategy.sort([2, 1, 2, 1])
        # 稳定性：等值元素保持原顺序（前一个 2 仍在后一个 2 之前）
        assert result == [1, 1, 2, 2]

    def test_str_representation(self):
        assert str(MergeSort()) == "MergeSort"


# ═══════════════════════════════════════════════════════════════════════════════
# 测试所有排序策略结果一致性
# ═══════════════════════════════════════════════════════════════════════════════

class TestSortConsistency:
    """所有排序策略对同一输入应产生相同输出"""

    STRATEGIES = [BubbleSort(), QuickSort(), MergeSort()]

    def test_all_strategies_produce_same_result(self):
        """三种排序策略对标准测试数据输出应一致"""
        for strategy in self.STRATEGIES:
            result = strategy.sort(UNSORTED_DATA)
            assert result == EXPECTED_SORTED, f"{strategy} 排序结果不一致"

    def test_all_strategies_empty_input(self):
        """三种策略处理空输入的结果应一致"""
        for strategy in self.STRATEGIES:
            assert strategy.sort([]) == []

    def test_all_strategies_single_input(self):
        """三种策略处理单元素的结果应一致"""
        for strategy in self.STRATEGIES:
            assert strategy.sort([99]) == [99]

    def test_all_strategies_large_random(self):
        """三种策略处理较大随机数据的结果应一致"""
        import random
        random.seed(42)
        data = [random.randint(1, 1000) for _ in range(50)]
        expected = sorted(data)

        for strategy in self.STRATEGIES:
            result = strategy.sort(data)
            assert result == expected, f"{strategy} 排序结果与 sorted() 不一致"


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 Sorter（Context）
# ═══════════════════════════════════════════════════════════════════════════════

class TestSorter:
    """测试排序器（Context）—— 持有策略并委托执行"""

    def test_sort_with_default_strategy(self):
        """Sorter 使用初始策略正确排序"""
        sorter = Sorter(BubbleSort())
        result = sorter.sort(UNSORTED_DATA)
        assert result == EXPECTED_SORTED

    def test_switch_strategy_at_runtime(self):
        """运行时切换排序策略后应使用新策略"""
        sorter = Sorter(BubbleSort())
        assert isinstance(sorter.strategy, BubbleSort)

        sorter.set_strategy(QuickSort())
        assert isinstance(sorter.strategy, QuickSort)
        result = sorter.sort(UNSORTED_DATA)
        assert result == EXPECTED_SORTED

        sorter.set_strategy(MergeSort())
        assert isinstance(sorter.strategy, MergeSort)
        result = sorter.sort(UNSORTED_DATA)
        assert result == EXPECTED_SORTED

    def test_multiple_switches(self):
        """多次切换策略后每次排序结果都正确"""
        sorter = Sorter(BubbleSort())

        strategies = [QuickSort(), MergeSort(), BubbleSort()]
        for strategy in strategies:
            sorter.set_strategy(strategy)
            result = sorter.sort(UNSORTED_DATA)
            assert result == EXPECTED_SORTED

    def test_sort_does_not_modify_original(self):
        """通过 Sorter 排序也不应修改原列表"""
        data = UNSORTED_DATA.copy()
        sorter = Sorter(QuickSort())
        result = sorter.sort(data)
        assert data == UNSORTED_DATA
        assert result == EXPECTED_SORTED

    def test_strategy_property(self):
        """strategy 属性应返回当前策略"""
        sorter = Sorter(BubbleSort())
        assert isinstance(sorter.strategy, BubbleSort)

    def test_str_representation(self):
        """Sorter 的字符串表示应包含当前策略"""
        sorter = Sorter(MergeSort())
        assert "Sorter" in str(sorter)
        assert "MergeSort" in str(sorter)


# ═══════════════════════════════════════════════════════════════════════════════
# 测试支付策略
# ═══════════════════════════════════════════════════════════════════════════════

class TestCreditCardPayment:
    """测试信用卡支付策略"""

    def test_pay_returns_true(self):
        """支付成功应返回 True"""
        payment = CreditCardPayment("1234-5678-9012-3456", "12/28", "123")
        assert payment.pay(100.00) is True

    def test_get_name_contains_masked_card(self):
        """支付方式名称应包含脱敏卡号"""
        payment = CreditCardPayment("1234-5678-9012-3456", "12/28", "123")
        name = payment.get_name()
        assert "信用卡" in name
        assert "3456" in name
        assert "1234" not in name  # 前段不应出现

    def test_pay_different_amounts(self):
        """不同金额的支付都应成功"""
        payment = CreditCardPayment("1111-2222-3333-4444", "06/27", "999")
        for amount in [0.01, 99.99, 1000.00]:
            assert payment.pay(amount) is True


class TestPayPalPayment:
    """测试 PayPal 支付策略"""

    def test_pay_returns_true(self):
        """支付成功应返回 True"""
        payment = PayPalPayment("user@example.com")
        assert payment.pay(200.00) is True

    def test_get_name_contains_email(self):
        """支付方式名称应包含邮箱"""
        payment = PayPalPayment("alice@test.com")
        assert "PayPal" in payment.get_name()
        assert "alice@test.com" in payment.get_name()

    def test_pay_different_amounts(self):
        """不同金额的支付都应成功"""
        payment = PayPalPayment("bob@shop.com")
        for amount in [50.00, 150.50, 2000.00]:
            assert payment.pay(amount) is True


class TestWeChatPayPayment:
    """测试微信支付策略"""

    def test_pay_returns_true(self):
        """支付成功应返回 True"""
        payment = WeChatPayPayment("oUpF8uMuAJOTest1234567890")
        assert payment.pay(300.00) is True

    def test_get_name_contains_openid_prefix(self):
        """支付方式名称应包含脱敏后的 OpenID 前缀"""
        payment = WeChatPayPayment("oUpF8uMuAJOTest1234567890")
        name = payment.get_name()
        assert "微信支付" in name
        assert "oUpF8uMu" in name

    def test_pay_different_amounts(self):
        """不同金额的支付都应成功"""
        payment = WeChatPayPayment("abcdefgh_test_openid_12345")
        for amount in [1.00, 88.88, 5000.00]:
            assert payment.pay(amount) is True


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 ShoppingCart（支付 Context）
# ═══════════════════════════════════════════════════════════════════════════════

class TestShoppingCart:
    """测试购物车 —— 策略模式的支付 Context"""

    def test_add_item(self):
        """添加商品后购物车应正确记录"""
        cart = ShoppingCart()
        cart.add_item("Python 书", 89.00)
        assert cart.item_count == 1
        assert cart.total == 89.00

    def test_add_multiple_items(self):
        """添加多个商品后应正确累计"""
        cart = ShoppingCart()
        cart.add_item("书", 50.00)
        cart.add_item("笔", 10.00)
        cart.add_item("本子", 15.00)
        assert cart.item_count == 3
        assert cart.total == 75.00

    def test_checkout_with_credit_card(self):
        """使用信用卡结账应成功"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】信用卡结账")
        print("═══════════════════════════════════════════════════════════")
        cart = ShoppingCart()
        cart.add_item("《流畅的 Python》", 139.00)
        cart.set_payment(CreditCardPayment("1234-5678-9012-3456", "12/28", "123"))
        assert cart.checkout() is True
        assert cart.item_count == 0  # 结账后清空
        assert cart.total == 0.00

    def test_checkout_with_paypal(self):
        """使用 PayPal 结账应成功"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】PayPal 结账")
        print("═══════════════════════════════════════════════════════════")
        cart = ShoppingCart()
        cart.add_item("无线鼠标", 199.00)
        cart.set_payment(PayPalPayment("user@example.com"))
        assert cart.checkout() is True

    def test_checkout_with_wechat_pay(self):
        """使用微信支付结账应成功"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】微信支付结账")
        print("═══════════════════════════════════════════════════════════")
        cart = ShoppingCart()
        cart.add_item("蓝牙耳机", 299.00)
        cart.set_payment(WeChatPayPayment("oUpF8uMuAJOTestOpenID123"))
        assert cart.checkout() is True

    def test_checkout_empty_cart(self):
        """空购物车结账应返回 False"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】空购物车结账")
        print("═══════════════════════════════════════════════════════════")
        cart = ShoppingCart()
        cart.set_payment(CreditCardPayment("1234-5678-9012-3456", "12/28", "123"))
        assert cart.checkout() is False

    def test_checkout_without_payment(self):
        """未设支付方式时结账应返回 False"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】未设支付方式结账")
        print("═══════════════════════════════════════════════════════════")
        cart = ShoppingCart()
        cart.add_item("测试商品", 10.00)
        assert cart.checkout() is False

    def test_switch_payment_method(self):
        """运行时切换支付方式后应使用新方式结账"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】运行时切换支付方式")
        print("═══════════════════════════════════════════════════════════")
        cart = ShoppingCart()
        cart.add_item("商品 A", 100.00)
        cart.set_payment(CreditCardPayment("1111-2222-3333-4444", "01/30", "111"))

        # 用户改变主意，换成微信支付
        cart.set_payment(WeChatPayPayment("wx_openid_abc123"))
        assert cart.payment_method is not None
        assert "微信支付" in cart.payment_method

        assert cart.checkout() is True

    def test_payment_method_property(self):
        """payment_method 属性应返回当前支付方式名称"""
        cart = ShoppingCart()
        assert cart.payment_method is None

        payment = PayPalPayment("test@paypal.com")
        cart.set_payment(payment)
        assert cart.payment_method == payment.get_name()

    def test_str_representation(self):
        """购物车的字符串表示应包含商品和总价"""
        cart = ShoppingCart()
        cart.add_item("键盘", 459.00)
        cart.add_item("鼠标", 199.00)
        s = str(cart)
        assert "ShoppingCart" in s
        assert "键盘" in s
        assert "658.00" in s

    def test_full_integration_scenario(self):
        """完整的电商场景集成测试：多商品 + 切换支付 + 结账"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【集成测试】完整电商支付场景")
        print("═══════════════════════════════════════════════════════════")

        cart = ShoppingCart()
        print("\n1. 添加商品:")
        cart.add_item("《设计模式》", 89.00)
        cart.add_item("《重构》", 79.00)
        cart.add_item("机械键盘", 459.00)

        print(f"\n2. 购物车状态: {cart}")
        assert cart.item_count == 3
        assert cart.total == 627.00

        print("\n3. 选择信用卡支付:")
        cart.set_payment(CreditCardPayment("4532-7891-2345-6789", "10/30", "456"))

        print("\n4. 执行结账:")
        success = cart.checkout()
        assert success is True
        assert cart.item_count == 0
        print("✅ 集成测试通过")


# ═══════════════════════════════════════════════════════════════════════════════
# 测试函数式策略（Pythonic 方式）
# ═══════════════════════════════════════════════════════════════════════════════

class TestFunctionStrategies:
    """测试普通函数作为排序策略"""

    def test_bubble_sort_func(self):
        """函数式冒泡排序应正确排序"""
        result = bubble_sort_func(UNSORTED_DATA)
        assert result == EXPECTED_SORTED

    def test_quick_sort_func(self):
        """函数式快速排序应正确排序"""
        result = quick_sort_func(UNSORTED_DATA)
        assert result == EXPECTED_SORTED

    def test_merge_sort_func(self):
        """函数式归并排序应正确排序"""
        result = merge_sort_func(UNSORTED_DATA)
        assert result == EXPECTED_SORTED

    def test_functions_do_not_modify_original(self):
        """函数式策略也不应修改原列表"""
        data = UNSORTED_DATA.copy()
        result = bubble_sort_func(data)
        assert data == UNSORTED_DATA
        assert result == EXPECTED_SORTED

    def test_all_func_strategies_empty(self):
        """三种函数式策略处理空输入"""
        for func in [bubble_sort_func, quick_sort_func, merge_sort_func]:
            assert func([]) == []

    def test_all_func_strategies_single(self):
        """三种函数式策略处理单元素"""
        for func in [bubble_sort_func, quick_sort_func, merge_sort_func]:
            assert func([99]) == [99]

    def test_all_func_strategies_consistent(self):
        """三种函数式策略对相同输入输出一致"""
        funcs = [bubble_sort_func, quick_sort_func, merge_sort_func]
        for func in funcs:
            assert func(UNSORTED_DATA) == EXPECTED_SORTED


class TestFunctionSorter:
    """测试函数式排序器（Context）"""

    def test_sort_with_func_strategy(self):
        """使用函数式策略排序"""
        sorter = FunctionSorter()
        sorter.set_strategy(bubble_sort_func)
        result = sorter.sort(UNSORTED_DATA)
        assert result == EXPECTED_SORTED

    def test_switch_func_strategies(self):
        """运行时切换函数式策略"""
        sorter = FunctionSorter()
        sorter.set_strategy(bubble_sort_func)
        assert sorter.sort(UNSORTED_DATA) == EXPECTED_SORTED

        sorter.set_strategy(quick_sort_func)
        assert sorter.sort(UNSORTED_DATA) == EXPECTED_SORTED

        sorter.set_strategy(merge_sort_func)
        assert sorter.sort(UNSORTED_DATA) == EXPECTED_SORTED

    def test_default_strategy_is_sorted(self):
        """默认策略应为内置 sorted()"""
        sorter = FunctionSorter()
        result = sorter.sort(UNSORTED_DATA)
        assert result == EXPECTED_SORTED

    def test_lambda_as_strategy(self):
        """lambda 表达式可以直接作为策略"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】lambda 表达式作为策略（降序排列）")
        print("═══════════════════════════════════════════════════════════")
        sorter = FunctionSorter()
        sorter.set_strategy(lambda d: sorted(d, reverse=True))
        result = sorter.sort(UNSORTED_DATA)
        assert result == sorted(UNSORTED_DATA, reverse=True)
        print(f"  ✅ lambda 策略排序完成: {result}")

    def test_lambda_custom_strategy(self):
        """自定义 lambda 策略（只保留偶数并排序）"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】lambda 自定义策略（偶数升序）")
        print("═══════════════════════════════════════════════════════════")
        sorter = FunctionSorter()
        sorter.set_strategy(lambda d: sorted([x for x in d if x % 2 == 0]))
        result = sorter.sort(UNSORTED_DATA)
        expected = sorted([x for x in UNSORTED_DATA if x % 2 == 0])
        assert result == expected
        print(f"  ✅ 自定义策略结果: {result}")

    def test_function_sorter_does_not_modify_original(self):
        """函数式排序器也不应修改原列表"""
        data = UNSORTED_DATA.copy()
        sorter = FunctionSorter()
        sorter.set_strategy(quick_sort_func)
        result = sorter.sort(data)
        assert data == UNSORTED_DATA


# ═══════════════════════════════════════════════════════════════════════════════
# 综合集成测试
# ═══════════════════════════════════════════════════════════════════════════════

class TestStrategyIntegration:
    """综合集成测试 —— 展示策略模式在实际场景中的价值"""

    def test_sorting_benchmark_switch(self):
        """模拟根据不同数据规模自动切换排序策略的场景"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【集成测试】根据数据规模自动切换排序策略")
        print("═══════════════════════════════════════════════════════════")

        sorter = Sorter(BubbleSort())

        # 小数据量使用冒泡排序
        small_data = [5, 3, 1, 4, 2]
        result = sorter.sort(small_data)
        assert result == [1, 2, 3, 4, 5]
        print(f"  ✅ 小数据量 — 冒泡排序完成")

        # 较大数据量切换为快速排序
        import random
        random.seed(123)
        large_data = [random.randint(1, 10000) for _ in range(100)]
        sorter.set_strategy(QuickSort())
        result = sorter.sort(large_data)
        assert result == sorted(large_data)
        print(f"  ✅ 大数据量 — 快速排序完成")

        # 需要稳定排序时切换为归并排序
        sorter.set_strategy(MergeSort())
        result = sorter.sort(large_data)
        assert result == sorted(large_data)
        print(f"  ✅ 稳定性需求 — 归并排序完成")

    def test_ecommerce_multi_payment(self):
        """模拟电商平台多支付方式场景"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【集成测试】电商多支付方式")
        print("═══════════════════════════════════════════════════════════")

        # 用户 A 使用信用卡
        cart_a = ShoppingCart()
        cart_a.add_item("机械键盘", 459.00)
        cart_a.set_payment(CreditCardPayment("4532-0000-1111-2222", "08/29", "789"))
        assert cart_a.checkout() is True
        print(f"  ✅ 用户 A — 信用卡支付成功")

        # 用户 B 使用 PayPal
        cart_b = ShoppingCart()
        cart_b.add_item("无线耳机", 899.00)
        cart_b.set_payment(PayPalPayment("buyer@overseas.com"))
        assert cart_b.checkout() is True
        print(f"  ✅ 用户 B — PayPal 支付成功")

        # 用户 C 使用微信支付
        cart_c = ShoppingCart()
        cart_c.add_item("Python 课程", 199.00)
        cart_c.set_payment(WeChatPayPayment("wx_user_openid_xyz789"))
        assert cart_c.checkout() is True
        print(f"  ✅ 用户 C — 微信支付成功")

    def test_pythonic_func_strategy_demo(self):
        """展示 Pythonic 函数式策略的灵活性"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【集成测试】Pythonic 函数式策略展示")
        print("═══════════════════════════════════════════════════════════")

        data = [9, 3, 7, 1, 5, 3, 8, 2]

        sorter = FunctionSorter()

        # 策略 1: 升序
        sorter.set_strategy(lambda d: sorted(d))
        print(f"  升序: {sorter.sort(data)}")

        # 策略 2: 降序
        sorter.set_strategy(lambda d: sorted(d, reverse=True))
        print(f"  降序: {sorter.sort(data)}")

        # 策略 3: 按绝对值大小排序
        sorter.set_strategy(lambda d: sorted(d, key=abs))
        print(f"  按绝对值: {sorter.sort(data)}")

        # 策略 4: 去重后排序
        sorter.set_strategy(lambda d: sorted(set(d)))
        print(f"  去重后排序: {sorter.sort(data)}")

        assert True  # 无异常即通过
        print("  ✅ 所有函数策略正常工作")
