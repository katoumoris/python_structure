"""
策略模式 (Strategy Pattern) 实现

定义一系列算法，把它们一个个封装起来，并使它们可以相互替换。
策略模式让算法的变化独立于使用算法的客户端。

核心结构: Context → Strategy（接口） ← ConcreteStrategyA / ConcreteStrategyB / ...

本模块包含两个维度的示例：
1. 排序策略 —— 经典 OOP 方式（类 + 接口）
2. 支付策略 —— 实战场景（信用卡 / PayPal / 微信支付）
3. Pythonic 方式 —— 用普通函数作为策略（Python 函数是一等公民）
"""

from abc import ABC, abstractmethod
from typing import Callable
import copy


# ═══════════════════════════════════════════════════════════════════════════════
# 第一部分：排序策略（经典 OOP 实现）
# ═══════════════════════════════════════════════════════════════════════════════

class SortStrategy(ABC):
    """排序策略抽象接口 —— 所有具体排序算法必须实现此接口

    定义了一个算法族的统一入口：sort(data)。
    任何实现此接口的类都可以作为排序算法被 Sorter 使用。
    """

    @abstractmethod
    def sort(self, data: list[int]) -> list[int]:
        """对整数列表进行排序，返回排序后的新列表（不修改原列表）"""
        pass


class BubbleSort(SortStrategy):
    """冒泡排序 —— O(n²) 时间复杂度的简单排序算法

    每一轮遍历将当前未排序区间中最大的元素"冒泡"到末尾。
    适合教学和小规模数据，生产环境中极少使用。
    """

    def sort(self, data: list[int]) -> list[int]:
        """冒泡排序实现"""
        result = list(data)  # 不修改原列表，返回新列表
        n = len(result)
        for i in range(n):
            swapped = False  # 提前退出优化：如果一轮无交换，说明已有序
            for j in range(0, n - i - 1):
                if result[j] > result[j + 1]:
                    result[j], result[j + 1] = result[j + 1], result[j]
                    swapped = True
            if not swapped:
                break
        return result

    def __str__(self):
        return "BubbleSort"


class QuickSort(SortStrategy):
    """快速排序 —— 平均 O(n log n)、最坏 O(n²) 的分治排序算法

    选取基准元素（pivot），将数组分成左右两部分，
    左边所有元素 <= pivot，右边所有元素 >= pivot，然后递归排序。
    Python 内置的 Timsort 是实际生产环境的首选，快速排序在此仅作教学演示。
    """

    def sort(self, data: list[int]) -> list[int]:
        """快速排序实现 —— 卢穆托分区方案 (Lomuto partition scheme)"""
        result = list(data)

        def _partition(arr: list[int], low: int, high: int) -> int:
            """分区函数：选定最右侧元素为 pivot，将小于 pivot 的元素移到左侧"""
            pivot = arr[high]
            i = low - 1
            for j in range(low, high):
                if arr[j] <= pivot:
                    i += 1
                    arr[i], arr[j] = arr[j], arr[i]
            arr[i + 1], arr[high] = arr[high], arr[i + 1]
            return i + 1

        def _quick_sort(arr: list[int], low: int, high: int):
            """递归快速排序"""
            if low < high:
                pi = _partition(arr, low, high)
                _quick_sort(arr, low, pi - 1)
                _quick_sort(arr, pi + 1, high)

        _quick_sort(result, 0, len(result) - 1)
        return result

    def __str__(self):
        return "QuickSort"


class MergeSort(SortStrategy):
    """归并排序 —— 稳定 O(n log n) 的分治排序算法

    将数组递归分成两半，分别排序后再合并（merge）。
    稳定排序意味着相等元素的相对顺序保持不变，这对某些场景至关重要。
    缺点是需要 O(n) 的额外空间。
    """

    def sort(self, data: list[int]) -> list[int]:
        """归并排序实现 —— 自顶向下的递归方式"""
        result = list(data)

        def _merge(arr: list[int], left: int, mid: int, right: int):
            """合并两个已排序的子数组 [left..mid] 和 [mid+1..right]"""
            left_part = arr[left:mid + 1]
            right_part = arr[mid + 1:right + 1]

            i = j = 0
            k = left

            while i < len(left_part) and j < len(right_part):
                if left_part[i] <= right_part[j]:
                    arr[k] = left_part[i]
                    i += 1
                else:
                    arr[k] = right_part[j]
                    j += 1
                k += 1

            while i < len(left_part):
                arr[k] = left_part[i]
                i += 1
                k += 1

            while j < len(right_part):
                arr[k] = right_part[j]
                j += 1
                k += 1

        def _merge_sort(arr: list[int], left: int, right: int):
            """递归归并排序"""
            if left < right:
                mid = (left + right) // 2
                _merge_sort(arr, left, mid)
                _merge_sort(arr, mid + 1, right)
                _merge(arr, left, mid, right)

        _merge_sort(result, 0, len(result) - 1)
        return result

    def __str__(self):
        return "MergeSort"


# ═══════════════════════════════════════════════════════════════════════════════
# Context（上下文）—— 持有策略对象的容器，对外暴露统一接口
# ═══════════════════════════════════════════════════════════════════════════════

class Sorter:
    """排序器 —— 策略模式的 Context（上下文）

    职责：
    1. 持有一个 SortStrategy 实例
    2. 对外提供 sort() 方法，委托给策略对象执行
    3. 支持运行时动态切换排序算法

    使用示例：
        sorter = Sorter(QuickSort())
        result = sorter.sort([3, 1, 2])  # → [1, 2, 3]
        sorter.set_strategy(MergeSort())  # 运行时切换
    """

    def __init__(self, strategy: SortStrategy):
        """初始化排序器，绑定一个初始排序策略"""
        self._strategy = strategy

    def set_strategy(self, strategy: SortStrategy):
        """运行时更换排序策略 —— 策略模式的核心：算法可互换"""
        print(f"  🔄 切换排序策略: {self._strategy} → {strategy}")
        self._strategy = strategy

    def sort(self, data: list[int]) -> list[int]:
        """对数据进行排序，委托给当前策略执行"""
        print(f"  ▶ 使用 {self._strategy} 排序: {data}")
        result = self._strategy.sort(data)
        print(f"  ✓ 排序完成: {result}")
        return result

    @property
    def strategy(self) -> SortStrategy:
        """获取当前使用的排序策略"""
        return self._strategy

    def __str__(self):
        return f"Sorter(strategy={self._strategy})"


# ═══════════════════════════════════════════════════════════════════════════════
# 第二部分：支付策略（实战场景）
# ═══════════════════════════════════════════════════════════════════════════════

class PaymentStrategy(ABC):
    """支付策略抽象接口 —— 所有支付方式必须实现此接口

    场景：电商网站需要支持多种支付方式（信用卡、PayPal、微信支付等），
    不同支付方式的后端处理逻辑完全不同，但对外呈现统一的 pay() 接口。
    """

    @abstractmethod
    def pay(self, amount: float) -> bool:
        """执行支付，返回是否支付成功"""
        pass

    @abstractmethod
    def get_name(self) -> str:
        """返回支付方式名称"""
        pass


class CreditCardPayment(PaymentStrategy):
    """信用卡支付策略 —— 模拟信用卡支付流程"""

    def __init__(self, card_number: str, expiry: str, cvv: str):
        self._card_number = card_number
        self._expiry = expiry
        self._cvv = cvv

    def pay(self, amount: float) -> bool:
        """模拟信用卡支付扣款流程"""
        masked = f"****-****-****-{self._card_number[-4:]}"
        print(f"  💳 信用卡支付 ¥{amount:.2f} (卡号: {masked})")
        print(f"  💳 有效期: {self._expiry}, CVV: ***")
        print(f"  ✅ 信用卡支付成功")
        return True

    def get_name(self) -> str:
        masked = f"****-****-****-{self._card_number[-4:]}"
        return f"信用卡({masked})"


class PayPalPayment(PaymentStrategy):
    """PayPal 支付策略 —— 模拟 PayPal 支付流程"""

    def __init__(self, email: str):
        self._email = email

    def pay(self, amount: float) -> bool:
        """模拟 PayPal 支付流程"""
        print(f"  🅿️  PayPal 支付 ¥{amount:.2f} (账户: {self._email})")
        print(f"  🔐 跳转 PayPal 授权页面...")
        print(f"  ✅ PayPal 支付成功")
        return True

    def get_name(self) -> str:
        return f"PayPal({self._email})"


class WeChatPayPayment(PaymentStrategy):
    """微信支付策略 —— 模拟微信支付流程"""

    def __init__(self, open_id: str):
        self._open_id = open_id

    def pay(self, amount: float) -> bool:
        """模拟微信支付流程"""
        print(f"  🟢 微信支付 ¥{amount:.2f} (OpenID: {self._open_id[:8]}...)")
        print(f"  📱 生成支付二维码...")
        print(f"  📱 等待用户扫码确认...")
        print(f"  ✅ 微信支付成功")
        return True

    def get_name(self) -> str:
        return f"微信支付({self._open_id[:8]}...)"


class ShoppingCart:
    """购物车 —— 策略模式的 Context（上下文），持有支付策略

    职责：
    1. 管理购物车中的商品
    2. 持有支付策略，支持运行时切换支付方式
    3. 结账时将支付委托给当前策略

    使用示例：
        cart = ShoppingCart()
        cart.add_item("Python 编程书", 89.00)
        cart.set_payment(CreditCardPayment("1234-5678-9012-3456", "12/28", "123"))
        cart.checkout()
    """

    def __init__(self):
        self._items: dict[str, float] = {}  # 商品名 → 单价
        self._payment_strategy: PaymentStrategy | None = None

    def add_item(self, name: str, price: float):
        """添加商品到购物车"""
        self._items[name] = self._items.get(name, 0) + price
        print(f"  🛒 已添加: {name} (¥{price:.2f})")

    def set_payment(self, strategy: PaymentStrategy):
        """设置支付策略 —— 支持运行时切换支付方式"""
        old = self._payment_strategy.get_name() if self._payment_strategy else "无"
        print(f"  🔄 切换支付方式: {old} → {strategy.get_name()}")
        self._payment_strategy = strategy

    def checkout(self) -> bool:
        """结账 —— 委托给当前支付策略执行付款"""
        if not self._items:
            print("  ⚠️ 购物车为空，无法结账")
            return False

        if self._payment_strategy is None:
            print("  ⚠️ 未设置支付方式，请先选择支付方式")
            return False

        total = sum(self._items.values())
        print(f"\n  🧾 结算清单:")
        for name, price in self._items.items():
            print(f"    - {name}: ¥{price:.2f}")
        print(f"  💰 总计: ¥{total:.2f}")
        print(f"  💳 支付方式: {self._payment_strategy.get_name()}")

        success = self._payment_strategy.pay(total)
        if success:
            self._items.clear()
        return success

    @property
    def total(self) -> float:
        """获取购物车总金额"""
        return sum(self._items.values())

    @property
    def item_count(self) -> int:
        """获取购物车商品种类数"""
        return len(self._items)

    @property
    def payment_method(self) -> str | None:
        """获取当前支付方式名称"""
        if self._payment_strategy is None:
            return None
        return self._payment_strategy.get_name()

    def __str__(self):
        items_str = ", ".join(f"{n}(¥{p:.2f})" for n, p in self._items.items())
        return f"ShoppingCart(items=[{items_str}], total=¥{self.total:.2f})"


# ═══════════════════════════════════════════════════════════════════════════════
# 第三部分：Pythonic 函数策略（推荐方式）
# ═══════════════════════════════════════════════════════════════════════════════

"""
Python 中函数是一等公民（first-class citizen），因此完全可以跳过接口和类，
直接用普通函数作为策略。这种方式更简洁、更 Pythonic，是大多数场景下的首选。

以下演示函数式策略的两种用法：
1. 直接传递函数引用
2. 结合 functools.partial 预绑定参数
"""


def bubble_sort_func(data: list[int]) -> list[int]:
    """函数式冒泡排序 —— 不依赖类，直接作为可调用对象传递"""
    result = list(data)
    n = len(result)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if result[j] > result[j + 1]:
                result[j], result[j + 1] = result[j + 1], result[j]
                swapped = True
        if not swapped:
            break
    return result


def quick_sort_func(data: list[int]) -> list[int]:
    """函数式快速排序 —— 简洁的递归实现"""
    if len(data) <= 1:
        return list(data)
    pivot = data[len(data) // 2]
    left = [x for x in data if x < pivot]
    middle = [x for x in data if x == pivot]
    right = [x for x in data if x > pivot]
    return quick_sort_func(left) + middle + quick_sort_func(right)


def merge_sort_func(data: list[int]) -> list[int]:
    """函数式归并排序 —— 自顶向下递归"""
    if len(data) <= 1:
        return list(data)

    mid = len(data) // 2
    left = merge_sort_func(data[:mid])
    right = merge_sort_func(data[mid:])

    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


class FunctionSorter:
    """函数式排序器 —— 接受任意 Callable[[list[int]], list[int]] 作为策略

    相比类策略的优势：
    1. 无需定义 Strategy 接口和子类
    2. 可以直接传入 lambda、functools.partial 等任意可调用对象
    3. 代码量更少，符合 Python 简洁哲学

    这是策略模式在 Python 中最自然的表达方式。
    """

    def __init__(self, strategy: Callable[[list[int]], list[int]] | None = None):
        self._strategy = strategy or (lambda d: sorted(d))

    def set_strategy(self, strategy: Callable[[list[int]], list[int]]):
        """运行时切换排序策略 —— 传入任意可调用对象即可"""
        print(f"  🔄 切换函数策略")
        self._strategy = strategy

    def sort(self, data: list[int]) -> list[int]:
        """委托给当前策略函数执行排序"""
        print(f"  ▶ 使用函数策略排序: {data}")
        result = self._strategy(data)
        print(f"  ✓ 排序完成: {result}")
        return result


# ═══════════════════════════════════════════════════════════════════════════════
# 演示入口
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    test_data = [64, 34, 25, 12, 22, 11, 90]

    # ---- 1. 排序策略演示 ----
    print("=" * 60)
    print("1. 排序策略演示（类策略）")
    print("=" * 60)

    sorter = Sorter(BubbleSort())
    sorter.sort(test_data)

    sorter.set_strategy(QuickSort())
    sorter.sort(test_data)

    sorter.set_strategy(MergeSort())
    sorter.sort(test_data)

    print(f"\n  当前策略: {sorter.strategy}")

    # ---- 2. 支付策略演示 ----
    print("\n" + "=" * 60)
    print("2. 支付策略演示（电商场景）")
    print("=" * 60)

    cart = ShoppingCart()
    cart.add_item("《流畅的 Python》", 139.00)
    cart.add_item("《设计模式》", 89.00)
    cart.add_item("机械键盘", 459.00)

    cart.set_payment(CreditCardPayment("1234-5678-9012-3456", "12/28", "123"))
    cart.checkout()

    # 新建购物车，切换支付方式
    cart2 = ShoppingCart()
    cart2.add_item("无线鼠标", 199.00)
    cart2.set_payment(PayPalPayment("user@example.com"))
    cart2.checkout()

    cart3 = ShoppingCart()
    cart3.add_item("蓝牙耳机", 299.00)
    cart3.set_payment(WeChatPayPayment("oUpF8uMuAJO_M2pxb1Q9zNjWeS6o"))
    cart3.checkout()

    # ---- 3. 函数式策略演示 ----
    print("\n" + "=" * 60)
    print("3. 函数式策略演示（Pythonic 方式）")
    print("=" * 60)

    func_sorter = FunctionSorter()
    func_sorter.set_strategy(bubble_sort_func)
    func_sorter.sort(test_data)

    func_sorter.set_strategy(quick_sort_func)
    func_sorter.sort(test_data)

    func_sorter.set_strategy(merge_sort_func)
    func_sorter.sort(test_data)

    # 直接使用 lambda 作为策略 — 这是类策略无法做到的简洁
    print("\n  使用 lambda 策略（降序排列）:")
    func_sorter.set_strategy(lambda d: sorted(d, reverse=True))
    func_sorter.sort(test_data)
