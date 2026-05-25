"""
代理模式（Proxy Pattern）实现

为另一个对象提供一个替身（代理）以控制对这个对象的访问。

代理模式有四种常见变体：
  1. 虚拟代理（Virtual Proxy）  —— 延迟创建开销大的对象，直到真正需要时
  2. 保护代理（Protection Proxy）—— 基于权限控制对真实对象的访问
  3. 日志代理（Logging Proxy）   —— 在访问真实对象时记录日志
  4. 远程代理（Remote Proxy）    —— 代理位于不同地址空间的对象（本实现略）

本示例涵盖三个具体场景：
  - ImageProxy（虚拟代理）：延迟加载大图片，直到 display() 被调用
  - ProtectedDoor（保护代理）：需要密码才能打开门
  - LoggedService（日志代理）：记录所有方法调用的时间和参数
"""

from abc import ABC, abstractmethod
from typing import Any


# ═══════════════════════════════════════════════════════════════════════
# 一、虚拟代理（Virtual Proxy / Lazy Proxy）
# ═══════════════════════════════════════════════════════════════════════


class Image(ABC):
    """
    主题接口（Subject）

    定义了真实对象和代理对象的公共接口。
    客户端只依赖此接口，不关心实际使用的是真实对象还是代理。
    """

    @abstractmethod
    def display(self) -> str:
        """
        显示图片

        Returns:
            显示操作的结果信息
        """
        pass


class RealImage(Image):
    """
    真实主题（RealSubject）

    真正包含业务逻辑的对象。
    构造时模拟从磁盘加载大图片文件（耗时操作）。
    """

    def __init__(self, filename: str):
        """
        加载图片文件

        模拟从磁盘加载一个大图片文件。
        在实际项目中，这里可能涉及 I/O、网络请求或大量内存分配。

        Args:
            filename: 图片文件路径
        """
        self._filename = filename
        self._load_count = 0
        self._load_from_disk()

    def _load_from_disk(self) -> None:
        """
        模拟从磁盘加载图片（耗时操作）

        每次调用会递增 _load_count，用于测试中验证加载次数。
        """
        self._load_count += 1
        # 实际场景中此处为：读取文件、解码图片、分配像素缓冲区等

    @property
    def filename(self) -> str:
        """返回图片文件名"""
        return self._filename

    @property
    def load_count(self) -> int:
        """返回图片被加载的次数（用于测试验证）"""
        return self._load_count

    def display(self) -> str:
        """
        显示图片

        只有在图片已加载的前提下才能调用。
        """
        return f"显示图片: {self._filename}"


class ImageProxy(Image):
    """
    虚拟代理（Virtual Proxy）

    持有对 RealImage 的引用，但不会在代理创建时立即加载真实图片。
    只有在第一次调用 display() 时才创建 RealImage 并加载图片。

    这是典型的"懒加载"（Lazy Initialization）模式：
      - 对象创建轻量快速
      - 如果从不访问，就永远不会产生真实对象的开销
    """

    def __init__(self, filename: str):
        """
        创建图片代理

        注意：此时 RealImage 尚未创建，仅保存文件名引用。
        内存占用极小（只有字符串）。

        Args:
            filename: 图片文件路径
        """
        self._filename = filename
        self._real_image: RealImage | None = None

    @property
    def filename(self) -> str:
        """返回图片文件名"""
        return self._filename

    @property
    def load_count(self) -> int:
        """
        返回真实图片的加载次数

        如果真实图片尚未创建，返回 0。
        用于测试中验证懒加载行为。
        """
        if self._real_image is None:
            return 0
        return self._real_image.load_count

    def is_loaded(self) -> bool:
        """
        检查真实图片是否已被创建/加载

        Returns:
            True 如果 RealImage 已经创建
        """
        return self._real_image is not None

    def display(self) -> str:
        """
        显示图片（懒加载入口）

        第一次调用时创建 RealImage 并触发磁盘加载。
        后续调用直接复用已缓存的 RealImage，不会重复加载。

        Returns:
            显示操作的结果信息
        """
        if self._real_image is None:
            self._real_image = RealImage(self._filename)
        return self._real_image.display()


# ═══════════════════════════════════════════════════════════════════════
# 二、保护代理（Protection Proxy）
# ═══════════════════════════════════════════════════════════════════════


class Door(ABC):
    """
    主题接口（Subject）—— 门

    定义所有门类型必须实现的操作。
    """

    @abstractmethod
    def open(self) -> str:
        """
        打开门

        Returns:
            操作结果描述
        """
        pass

    @abstractmethod
    def close(self) -> str:
        """
        关闭门

        Returns:
            操作结果描述
        """
        pass


class RealDoor(Door):
    """
    真实主题（RealSubject）—— 真实的门

    实现门的核心业务逻辑：真正执行开/关操作。
    没有权限校验，任何人都可以操作。
    """

    def __init__(self, name: str):
        """
        初始化真实门

        Args:
            name: 门的名称（如"前门"、"后门"）
        """
        self._name = name
        self._is_open = False

    @property
    def name(self) -> str:
        """返回门的名称"""
        return self._name

    @property
    def is_open(self) -> bool:
        """返回门当前是否打开"""
        return self._is_open

    def open(self) -> str:
        """执行开门操作"""
        self._is_open = True
        return f"[{self._name}] 门已打开"

    def close(self) -> str:
        """执行关门操作"""
        self._is_open = False
        return f"[{self._name}] 门已关闭"


class ProtectedDoor(Door):
    """
    保护代理（Protection Proxy）

    在访问真实对象之前进行权限校验。
    只有提供正确的密码才能操作门。

    用途：
      - 访问控制：某些用户没有开门权限
      - 审计追踪：记录谁在何时尝试打开门
      - 限流控制：限制特定时间内的开门次数
    """

    def __init__(self, real_door: RealDoor, password: str):
        """
        创建受保护的门

        Args:
            real_door: 被代理的真实门对象
            password: 开门所需密码
        """
        self._door = real_door
        self._password = password
        self._access_attempts: int = 0

    @property
    def name(self) -> str:
        """返回门的名称"""
        return self._door.name

    @property
    def access_attempts(self) -> int:
        """返回尝试访问的次数（含成功和失败）"""
        return self._access_attempts

    def _check_permission(self, provided_password: str) -> bool:
        """
        验证提供的密码是否正确

        Args:
            provided_password: 调用者提供的密码

        Returns:
            True 如果密码正确，否则 False
        """
        self._access_attempts += 1
        return provided_password == self._password

    def open(self, provided_password: str) -> str:
        """
        尝试打开门（需要正确密码）

        Args:
            provided_password: 调用者提供的密码

        Returns:
            操作结果描述。密码错误时返回拒绝信息。
        """
        if self._check_permission(provided_password):
            return self._door.open()
        return f"[{self._door.name}] 权限不足：密码错误，拒绝开门"

    def close(self, provided_password: str) -> str:
        """
        尝试关闭门（需要正确密码）

        Args:
            provided_password: 调用者提供的密码

        Returns:
            操作结果描述。密码错误时返回拒绝信息。
        """
        if self._check_permission(provided_password):
            return self._door.close()
        return f"[{self._door.name}] 权限不足：密码错误，拒绝关门"


# ═══════════════════════════════════════════════════════════════════════
# 三、日志代理（Logging Proxy）
# ═══════════════════════════════════════════════════════════════════════


class Service(ABC):
    """
    主题接口（Subject）—— 服务

    定义业务服务的通用接口。
    """

    @abstractmethod
    def execute(self, task: str) -> str:
        """
        执行指定任务

        Args:
            task: 任务描述

        Returns:
            任务执行结果
        """
        pass

    @abstractmethod
    def get_status(self) -> str:
        """
        获取服务状态

        Returns:
            当前服务状态信息
        """
        pass


class RealService(Service):
    """
    真实主题（RealSubject）—— 真实服务

    包含核心业务逻辑，没有任何日志或监控代码。
    职责单一，专注于业务处理。
    """

    def __init__(self, name: str):
        """
        初始化真实服务

        Args:
            name: 服务名称
        """
        self._name = name
        self._task_count = 0

    @property
    def name(self) -> str:
        """返回服务名称"""
        return self._name

    def execute(self, task: str) -> str:
        """
        执行业务任务

        Args:
            task: 任务描述

        Returns:
            任务执行结果信息
        """
        self._task_count += 1
        return f"[{self._name}] 任务「{task}」执行完毕 (第 {self._task_count} 个任务)"

    def get_status(self) -> str:
        """
        获取服务当前状态

        Returns:
            状态信息字符串
        """
        return f"[{self._name}] 运行中, 已处理 {self._task_count} 个任务"


class LoggedService(Service):
    """
    日志代理（Logging Proxy）

    在将请求转发给真实服务之前/之后，记录操作日志。
    真实服务无需关心日志逻辑，完全解耦。

    代理负责：
      - 记录每次方法调用的时间戳
      - 记录调用参数和返回值
      - 维护调用日志列表以供审计
    """

    def __init__(self, real_service: RealService):
        """
        创建日志代理

        Args:
            real_service: 被代理的真实服务对象
        """
        self._service = real_service
        self._logs: list[dict[str, Any]] = []

    @property
    def name(self) -> str:
        """返回服务名称"""
        return self._service.name

    @property
    def logs(self) -> list[dict[str, Any]]:
        """
        返回所有调用日志

        Returns:
            日志条目列表，每条包含 method、args、kwargs、result、timestamp
        """
        return list(self._logs)

    def _log_call(self, method: str, args: tuple, kwargs: dict, result: str) -> None:
        """
        内部日志记录方法

        Args:
            method: 被调用的方法名
            args: 位置参数
            kwargs: 关键字参数
            result: 方法返回值
        """
        from datetime import datetime

        self._logs.append({
            "method": method,
            "args": args,
            "kwargs": kwargs,
            "result": result,
            "timestamp": datetime.now().isoformat(),
        })

    def execute(self, task: str) -> str:
        """
        执行任务（带日志记录）

        在调用真实服务前后记录日志。

        Args:
            task: 任务描述

        Returns:
            任务执行结果
        """
        result = self._service.execute(task)
        self._log_call("execute", (task,), {}, result)
        return result

    def get_status(self) -> str:
        """
        获取状态（带日志记录）

        Args:
            无

        Returns:
            服务状态信息
        """
        result = self._service.get_status()
        self._log_call("get_status", (), {}, result)
        return result


# ═══════════════════════════════════════════════════════════════════════
# 四、通用代理（Generic Proxy）—— 基于 __getattr__ 的动态代理
# ═══════════════════════════════════════════════════════════════════════


class GenericLoggingProxy:
    """
    通用日志代理（Generic Logging Proxy）

    利用 Python 的 __getattr__ 魔术方法，实现一个无需预先知道
    目标对象所有方法的通用日志代理。

    工作原理：
      当访问代理对象上不存在的属性时，Python 调用 __getattr__。
      代理捕获属性名，如果对应属性是方法，则返回一个包装函数；
      否则直接转发属性访问。

    优势：
      - 不需要为每个方法手动编写代理代码
      - 可以透明地监控任何对象
      - 与目标对象接口变化无关，自动适配

    注意：
      此实现仅用于演示原理，生产级建议使用标准库或成熟第三方库。
    """

    def __init__(self, target: Any, name: str = ""):
        """
        创建通用日志代理

        Args:
            target: 被代理的目标对象
            name: 代理名称（用于日志标识）
        """
        self._target = target
        self._name = name or target.__class__.__name__
        self._logs: list[dict[str, Any]] = []

    @property
    def logs(self) -> list[dict[str, Any]]:
        """返回所有调用日志"""
        return list(self._logs)

    def __getattr__(self, attr_name: str):
        """
        拦截对目标对象属性的访问

        当访问的属性在代理对象上不存在时，此方法被调用。
        如果属性在目标对象上是一个可调用对象（方法），
        返回一个带日志记录的包装函数；否则直接返回属性值。

        Args:
            attr_name: 访问的属性名

        Returns:
            原始属性值或包装后的方法
        """
        attr = getattr(self._target, attr_name)

        if callable(attr):

            from datetime import datetime

            def wrapper(*args, **kwargs):
                result = attr(*args, **kwargs)
                self._logs.append({
                    "method": attr_name,
                    "args": args,
                    "kwargs": kwargs,
                    "result": result,
                    "timestamp": datetime.now().isoformat(),
                })
                return result

            return wrapper

        return attr
