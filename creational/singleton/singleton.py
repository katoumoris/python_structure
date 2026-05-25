"""
单例模式 (Singleton Pattern) — Python 多种实现方式

单例模式确保一个类只有一个实例，并提供全局访问点。
Python 中实现单例有多种方式，本文件展示了四种主流方法，
以及一个实际的数据库连接池单例示例。
"""

import threading
from typing import Any, Dict, Optional


# ============================================================
# 方式一：基于 __new__ 的经典单例（线程安全）
# ============================================================

class SingletonNew:
    """
    经典单例实现：重写 __new__ 方法控制实例创建。

    原理：
    - __new__ 是 Python 中真正创建对象实例的方法（在 __init__ 之前调用）
    - 通过类变量 _instance 存储唯一实例
    - 第一次调用时创建实例，后续调用直接返回已缓存的实例
    - 使用 threading.Lock 确保多线程环境下的线程安全

    注意：
    - __init__ 在每次 SingletonNew() 调用时仍会被执行，
      因为 Python 的 __init__ 在 __new__ 返回实例后总是被调用。
      如果需要在 __init__ 中做初始化且只执行一次，需要额外处理。
    """

    _instance: Optional["SingletonNew"] = None
    _lock: threading.Lock = threading.Lock()

    def __new__(cls) -> "SingletonNew":
        # 双重检查锁定（Double-Checked Locking）的简化版：
        # 先用无锁方式快速检查，避免每次调用都获取锁的性能开销
        if cls._instance is None:
            # 获取锁，确保同一时刻只有一个线程能进入临界区
            with cls._lock:
                # 再次检查，因为可能有线程在获取锁之前
                # 另一个线程已经完成了实例创建
                if cls._instance is None:
                    # 调用 object.__new__ 创建真正的实例
                    cls._instance = super().__new__(cls)
        return cls._instance


# ============================================================
# 方式二：使用元类（Metaclass）实现单例
# ============================================================

class SingletonMeta(type):
    """
    单例元类：将单例逻辑提升到元类层面。

    原理：
    - 元类控制类的创建和类的实例化行为
    - 当定义了 metaclass=SingletonMeta 的类被实例化时，
      Python 会调用 metaclass 的 __call__ 方法
    - 在 __call__ 中控制实例的创建和缓存

    优点：
    - 将单例逻辑与业务逻辑分离，遵循单一职责原则
    - 只需要在类定义中声明 metaclass，无需修改类本身
    - __init__ 只会被调用一次，因为只有新实例创建时才会触发
    """

    _instances: Dict[type, Any] = {}

    def __call__(cls, *args: Any, **kwargs: Any) -> Any:
        # __call__ 在每次尝试实例化类时被调用
        # 例如 SingletonClass() 实际调用的是 metaclass.__call__(SingletonClass)
        if cls not in cls._instances:
            # 调用 type.__call__ 创建实例（会依次调用 __new__ 和 __init__）
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]


# ============================================================
# 方式三：模块级单例（Python 天然单例）
# ============================================================

"""
Python 模块天然是单例的！

原理：
- Python 的 import 机制保证了模块代码只执行一次（首次 import 时）
- sys.modules 缓存了所有已导入的模块，后续 import 直接返回缓存
- 因此模块级变量在程序中天然只有一个实例

这是 Python 中最简单、最 Pythonic 的单例实现方式。
"""


class _ModuleLevelService:
    """
    模块内部类，不对外暴露，只能通过模块级变量访问。
    下划线前缀表示这是一个内部实现细节。
    """

    def __init__(self) -> None:
        self._counter = 0

    def increment(self) -> int:
        self._counter += 1
        return self._counter

    @property
    def counter(self) -> int:
        return self._counter


# 模块级变量：整个程序运行期间只有一个实例
# 无论从何处 import，拿到的都是同一个 module_service 对象
module_service = _ModuleLevelService()


# ============================================================
# 方式四：Borg/Monostate 模式（共享状态，不同实例）
# ============================================================

class Borg:
    """
    Borg（博格）模式，又称 Monostate（单态）模式。

    原理：
    - 不同于经典单例（同一个对象），Borg 允许多个实例
    - 但所有实例共享同一个 __dict__ 属性字典
    - 这意味着设置 b1.attr = 1 后，b2.attr 也会是 1

    优点：
    - 对使用者来说，与普通类行为一致，不需要特殊处理
    - 继承子类也能自然共享状态（通过 __shared_state 类变量）
    - 可测试性更好：可以创建新的 Borg 子类用于测试

    缺点：
    - 本质上是不同的对象（is 判断为 False），可能让人困惑
    """

    _shared_state: Dict[str, Any] = {}

    def __init__(self) -> None:
        # 将当前实例的 __dict__ 替换为共享字典
        # 后续所有对实例属性的读写都操作的是同一个字典
        self.__dict__ = self._shared_state


# ============================================================
# 实战示例：数据库连接池单例
# ============================================================

class DatabaseConnectionPool(metaclass=SingletonMeta):
    """
    数据库连接池单例 — 使用元类方式实现。

    为什么数据库连接池需要是单例的：
    1. 连接池管理有限数量的数据库连接，全局共享
    2. 如果创建多个连接池，每个池独立管理自己的连接，
       可能导致连接数超过数据库服务器的限制
    3. 单例确保所有请求复用同一个连接池，资源利用率最高
    """

    def __init__(self, max_connections: int = 10) -> None:
        self.max_connections = max_connections
        self._active_connections = 0
        self._connection_pool: list = []

    def acquire(self) -> Optional[str]:
        """获取一个连接（简化演示，实际应返回真连接对象）"""
        if self._active_connections < self.max_connections:
            self._active_connections += 1
            conn_id = f"conn_{self._active_connections}"
            self._connection_pool.append(conn_id)
            return conn_id
        return None

    def release(self, conn_id: str) -> None:
        """释放连接回连接池"""
        if conn_id in self._connection_pool:
            self._connection_pool.remove(conn_id)
            self._active_connections -= 1

    @property
    def available(self) -> int:
        return self.max_connections - self._active_connections


# ============================================================
# 使用示例
# ============================================================

if __name__ == "__main__":
    # 测试经典 __new__ 单例
    s1 = SingletonNew()
    s2 = SingletonNew()
    print(f"经典单例: s1 is s2 = {s1 is s2}")  # True

    # 测试模块级单例
    print(f"模块单例 counter: {module_service.increment()}")  # 1
    print(f"模块单例 counter: {module_service.increment()}")  # 2

    # 测试 Borg 模式
    b1 = Borg()
    b2 = Borg()
    b1.shared_data = "共享数据"
    print(f"Borg: b2.shared_data = {b2.shared_data}")  # 共享数据
    print(f"Borg: b1 is b2 = {b1 is b2}")  # False（不同对象，共享状态）

    # 测试数据库连接池元类单例
    pool1 = DatabaseConnectionPool(max_connections=5)
    pool2 = DatabaseConnectionPool(max_connections=100)
    print(f"连接池: pool1 is pool2 = {pool1 is pool2}")  # True
    # 注意：pool2 不会重新初始化，max_connections 仍是第一次的值
    print(f"连接池 max_connections: {pool1.max_connections}")  # 5
