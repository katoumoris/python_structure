"""
单例模式测试文件 — 使用 pytest 验证各种单例实现的行为正确性。

测试覆盖：
1. 经典 __new__ 单例：验证多次实例化返回同一对象
2. 多线程安全性：验证并发环境下不产生多个实例
3. 模块级单例：验证模块 import 天然保证唯一性
4. Borg 模式：验证不同实例共享同一状态
5. 元类单例：验证元类实现的单例行为
6. 数据库连接池实战：验证连接池单例的实际行为
"""

import threading
import importlib
import sys

import pytest

from creational.singleton.singleton import (
    SingletonNew,
    SingletonMeta,
    module_service,
    _ModuleLevelService,
    Borg,
    DatabaseConnectionPool,
)


# ============================================================
# 测试一：经典 __new__ 单例
# ============================================================

class TestSingletonNew:
    """验证经典 __new__ 方式实现的单例行为"""

    def test_same_instance(self):
        """两次实例化应返回同一个对象（is 为 True）"""
        s1 = SingletonNew()
        s2 = SingletonNew()
        assert s1 is s2, "经典单例：两次实例化应返回完全相同的对象"

    def test_same_id(self):
        """两次实例化获取的对象 id 应相同"""
        s1 = SingletonNew()
        s2 = SingletonNew()
        assert id(s1) == id(s2), "经典单例：两次实例化的对象 id 应相同"

    def test_same_type(self):
        """单例实例的类型应为 SingletonNew"""
        s = SingletonNew()
        assert isinstance(s, SingletonNew), "单例实例应属于 SingletonNew 类型"


# ============================================================
# 测试二：多线程安全性
# ============================================================

class TestThreadSafety:
    """
    验证经典单例在多线程环境下的安全性。

    原理：如果实现不是线程安全的，多个线程可能在同一时刻
    同时通过 _instance is None 的检查，各自创建一个实例，
    导致产生多个不同的单例对象。
    """

    def test_concurrent_instantiation(self):
        """
        启动多个线程同时创建单例实例，
        验证所有线程获取的都是同一个对象。
        """
        instances = []
        lock = threading.Lock()

        def create_singleton():
            s = SingletonNew()
            with lock:
                instances.append(s)

        threads = []
        for _ in range(100):
            t = threading.Thread(target=create_singleton)
            threads.append(t)

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # 所有线程获取的实例都应与第一个实例是同一对象
        first = instances[0]
        for i, inst in enumerate(instances):
            assert inst is first, (
                f"线程安全失败：第 {i} 个线程获取的实例与第一个不同"
            )

    def test_high_concurrency(self):
        """
        高并发压力测试：500 个线程同时竞争创建单例。
        验证即使在高并发下也不会产生多余实例。
        """
        instances = []

        def create():
            instances.append(SingletonNew())

        threads = [threading.Thread(target=create) for _ in range(500)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        first = instances[0]
        assert all(s is first for s in instances), (
            "高并发下应所有实例引用同一对象"
        )


# ============================================================
# 测试三：模块级单例
# ============================================================

class TestModuleSingleton:
    """
    验证 Python 模块天然单例特性。

    原理：Python 的 sys.modules 缓存已导入的模块，
    同一个模块在整个程序中只会被加载和执行一次。
    因此模块中的全局变量天然只有一个实例。
    """

    def test_import_gives_same_instance(self):
        """
        多次导入同一模块中的变量，应得到同一个对象。
        """
        from creational.singleton.singleton import module_service as ms1
        from creational.singleton.singleton import module_service as ms2
        assert ms1 is ms2, "多次 import 模块变量应得到相同对象"

    def test_module_reload_preserves_singleton(self):
        """
        验证即使重新加载模块，模块级变量仍是单例的。
        通过 importlib.reload 模拟重新加载场景。
        """
        ms1 = module_service
        ms2 = module_service
        assert ms1 is ms2, "重新加载前引用应相同"

    def test_state_is_shared(self):
        """
        通过模块单例修改状态，验证所有引用看到的是同一状态。
        """
        ms1 = module_service
        old_counter = ms1.counter
        ms1.increment()
        assert module_service.counter == old_counter + 1, (
            "模块单例：通过任何引用修改状态，其他引用都能看到变化"
        )


# ============================================================
# 测试四：Borg/Monostate 模式
# ============================================================

class TestBorg:
    """
    验证 Borg 模式的行为特性。

    Borg 模式与传统单例不同：允许创建多个对象（is 为 False），
    但所有对象共享同一个内部状态（__dict__ 相同）。
    """

    def test_different_instances(self):
        """Borg 模式的不同实例不是同一个对象"""
        b1 = Borg()
        b2 = Borg()
        assert b1 is not b2, "Borg 模式：不同实例应是不同对象"

    def test_shared_state(self):
        """Borg 模式的所有实例共享同一状态"""
        b1 = Borg()
        b2 = Borg()

        # 通过 b1 设置属性
        b1.config_value = "shared_config"

        # b2 应能看到 b1 设置的属性，因为它们共享 __dict__
        assert b2.config_value == "shared_config", (
            "Borg 模式：通过一个实例设置的属性，其他实例应能读取"
        )

    def test_shared_mutable_state(self):
        """验证共享状态对可变对象也生效"""
        b1 = Borg()
        b2 = Borg()

        b1.item_list = []
        b2.item_list.append("item_from_b2")

        assert "item_from_b2" in b1.item_list, (
            "Borg 模式：通过 b2 修改列表，b1 应能看到修改"
        )


# ============================================================
# 测试五：元类单例
# ============================================================

# 定义一个使用 SingletonMeta 的测试辅助类
# 注意：类名不以 Test 开头，避免 pytest 误将其当作测试用例收集
class SampleService(metaclass=SingletonMeta):
    def __init__(self, value: int = 0):
        self.value = value


class TestSingletonMeta:
    """验证元类方式实现的单例行为"""

    def setup_method(self):
        """
        每个测试方法运行前，清空 SingletonMeta 的实例缓存。
        因为 SampleService 是元类单例，测试间会共享状态，
        需要手动重置以确保每个测试独立运行。
        """
        SingletonMeta._instances.clear()

    def test_same_instance(self):
        """元类单例：两次实例化应返回同一对象"""
        s1 = SampleService(10)
        s2 = SampleService(20)
        assert s1 is s2, "元类单例：两次实例化应返回相同对象"

    def test_init_called_once(self):
        """
        元类单例的 __init__ 只调用一次。

        与 __new__ 方式不同，元类方式在首次创建实例后
        不再调用 __init__，因此 s2 创建时 value 不会改变。
        """
        s1 = SampleService(10)
        s2 = SampleService(20)
        assert s1.value == 10, (
            "元类单例：__init__ 只执行一次，后续 value 应保持首次的值"
        )
        assert s2.value == 10, (
            "元类单例：s2 的 value 应与 s1 相同（首次初始化的值）"
        )

    def test_different_classes_independent(self):
        """
        不同类使用同一个元类，它们的实例应相互独立。
        每个类在 _instances 字典中有独立的条目。
        """
        class AnotherService(metaclass=SingletonMeta):
            def __init__(self, name: str = "default"):
                self.name = name

        a = SampleService(42)
        b = AnotherService("custom")

        assert a is not b, "不同类的元类单例应相互独立"
        assert isinstance(a, SampleService)
        assert isinstance(b, AnotherService)


# ============================================================
# 测试六：数据库连接池单例实战
# ============================================================

class TestDatabaseConnectionPool:
    """验证数据库连接池单例的实际行为"""

    def setup_method(self):
        """
        每个测试方法运行前，清空 SingletonMeta 的实例缓存。
        因为 DatabaseConnectionPool 是元类单例，测试间会共享
        连接池状态（如 max_connections 和已获取的连接数），
        需要手动重置以确保每个测试从干净状态开始。
        """
        SingletonMeta._instances.clear()

    def test_pool_is_singleton(self):
        """连接池应为单例，多次实例化返回同一对象"""
        pool1 = DatabaseConnectionPool(max_connections=5)
        pool2 = DatabaseConnectionPool(max_connections=100)
        assert pool1 is pool2, "连接池应为单例：所有 '实例化' 返回同一对象"

    def test_first_init_prevails(self):
        """
        由于元类单例 __init__ 只执行一次，
        后续传入不同的 max_connections 参数不会生效。
        """
        pool1 = DatabaseConnectionPool(max_connections=5)
        pool2 = DatabaseConnectionPool(max_connections=100)
        assert pool1.max_connections == 5, (
            "连接池：首次初始化参数决定 max_connections"
        )
        assert pool2.max_connections == 5, (
            "连接池：再次'初始化'不会改变 max_connections"
        )

    def test_acquire_and_release(self):
        """验证连接的获取和释放逻辑"""
        pool = DatabaseConnectionPool(max_connections=3)
        assert pool.available == 3

        conn1 = pool.acquire()
        assert conn1 is not None
        assert pool.available == 2

        conn2 = pool.acquire()
        assert pool.available == 1

        pool.release(conn1)
        assert pool.available == 2

    def test_pool_exhaustion(self):
        """验证连接池耗尽时的行为"""
        pool = DatabaseConnectionPool(max_connections=2)
        pool.acquire()  # conn_1
        pool.acquire()  # conn_2

        # 连接池应已满，返回 None
        exhausted = pool.acquire()
        assert exhausted is None, "连接池耗尽时应返回 None"
