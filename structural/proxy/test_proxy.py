"""
代理模式（Proxy Pattern）单元测试

测试覆盖：
  1. 虚拟代理：图片未加载/延迟加载/不重复加载
  2. 保护代理：正确密码允许访问 / 错误密码拒绝访问
  3. 日志代理：所有方法调用均被记录
  4. 通用代理：__getattr__ 动态代理任意对象
"""

import pytest
from structural.proxy.proxy import (
    Image,
    RealImage,
    ImageProxy,
    Door,
    RealDoor,
    ProtectedDoor,
    Service,
    RealService,
    LoggedService,
    GenericLoggingProxy,
)


# ═══════════════════════════════════════════════════════════════════════
# 一、虚拟代理（Virtual Proxy）测试
# ═══════════════════════════════════════════════════════════════════════


class TestVirtualProxy:
    """测试虚拟代理 —— ImageProxy 的懒加载行为"""

    def test_image_not_loaded_on_creation(self):
        """
        测试：创建 ImageProxy 时，RealImage 尚未被加载

        这是虚拟代理的核心行为 —— 代理对象创建开销极小，
        真实对象的构造被推迟到真正使用时。
        """
        print("\n--- 虚拟代理测试：创建代理时不加载图片 ---")
        proxy = ImageProxy("photo.jpg")
        print(f"  创建代理: ImageProxy('photo.jpg')")
        print(f"  is_loaded() = {proxy.is_loaded()}")
        print(f"  load_count  = {proxy.load_count}")

        assert proxy.is_loaded() is False
        assert proxy.load_count == 0

    def test_image_loaded_on_first_display(self):
        """
        测试：首次调用 display() 时才加载图片

        只有在真正需要显示图片时才触发加载，
        如果用户从未调用 display()，图片永远不会被加载。
        """
        print("\n--- 虚拟代理测试：首次显示才加载 ---")
        proxy = ImageProxy("photo.jpg")
        assert proxy.is_loaded() is False

        result = proxy.display()
        print(f"  首次调用 display(): {result}")
        print(f"  is_loaded() = {proxy.is_loaded()}")
        print(f"  load_count  = {proxy.load_count}")

        assert proxy.is_loaded() is True
        assert proxy.load_count == 1
        assert "显示图片: photo.jpg" in result

    def test_second_display_does_not_reload(self):
        """
        测试：第二次调用 display() 不会重新加载图片

        代理会缓存已创建的 RealImage 实例，
        后续调用直接复用，避免重复的磁盘 I/O 开销。
        """
        print("\n--- 虚拟代理测试：重复显示不重新加载 ---")
        proxy = ImageProxy("photo.jpg")

        proxy.display()
        print(f"  第 1 次 display() 后 load_count = {proxy.load_count}")

        proxy.display()
        print(f"  第 2 次 display() 后 load_count = {proxy.load_count}")

        proxy.display()
        print(f"  第 3 次 display() 后 load_count = {proxy.load_count}")

        # 多次调用只应加载一次
        assert proxy.load_count == 1

    def test_proxy_isinstance_of_image_interface(self):
        """
        测试：ImageProxy 是 Image 接口的实例

        客户端可以通过统一接口操作代理和真实对象，
        无需知道使用的是代理还是真实对象。
        """
        print("\n--- 虚拟代理测试：接口一致性 ---")
        proxy = ImageProxy("photo.jpg")
        real = RealImage("photo.jpg")

        assert isinstance(proxy, Image)
        assert isinstance(real, Image)

        # 两者都接受 display() 调用
        assert "显示图片" in proxy.display()
        assert "显示图片" in real.display()
        print(f"  代理 display(): {proxy.display()}")
        print(f"  真实 display(): {real.display()}")


# ═══════════════════════════════════════════════════════════════════════
# 二、保护代理（Protection Proxy）测试
# ═══════════════════════════════════════════════════════════════════════


class TestProtectionProxy:
    """测试保护代理 —— ProtectedDoor 的权限校验行为"""

    CORRECT_PASSWORD = "open_sesame"
    WRONG_PASSWORD = "wrong_password"

    @pytest.fixture
    def protected_door(self):
        """创建受密码保护的门"""
        real_door = RealDoor("前门")
        return ProtectedDoor(real_door, self.CORRECT_PASSWORD)

    def test_correct_password_allows_open(self, protected_door):
        """
        测试：提供正确密码时允许开门

        保护代理验证密码后，将请求转发给真实对象。
        """
        print("\n--- 保护代理测试：正确密码允许访问 ---")
        result = protected_door.open(self.CORRECT_PASSWORD)
        print(f"  操作结果: {result}")
        print(f"  尝试次数: {protected_door.access_attempts}")

        assert "门已打开" in result
        assert protected_door.access_attempts == 1

    def test_wrong_password_denies_open(self, protected_door):
        """
        测试：提供错误密码时拒绝开门

        代理拦截请求，不转发给真实对象，门保持关闭状态。
        """
        print("\n--- 保护代理测试：错误密码拒绝访问 ---")
        result = protected_door.open(self.WRONG_PASSWORD)
        print(f"  操作结果: {result}")
        print(f"  尝试次数: {protected_door.access_attempts}")

        assert "权限不足" in result
        assert "密码错误" in result
        assert protected_door.access_attempts == 1

    def test_correct_password_allows_close(self, protected_door):
        """
        测试：提供正确密码时允许关门
        """
        print("\n--- 保护代理测试：正确密码允许关门 ---")

        protected_door.open(self.CORRECT_PASSWORD)
        result = protected_door.close(self.CORRECT_PASSWORD)
        print(f"  操作结果: {result}")

        assert "门已关闭" in result

    def test_wrong_password_denies_close(self, protected_door):
        """
        测试：错误密码拒绝关门
        """
        print("\n--- 保护代理测试：错误密码拒绝关门 ---")
        result = protected_door.close(self.WRONG_PASSWORD)
        print(f"  操作结果: {result}")

        assert "权限不足" in result

    def test_access_attempts_tracks_both_success_and_failure(self, protected_door):
        """
        测试：access_attempts 统计成功和失败的尝试
        """
        print("\n--- 保护代理测试：访问次数统计 ---")

        protected_door.open(self.WRONG_PASSWORD)
        print(f"  第 1 次尝试（错误密码）: attempts = {protected_door.access_attempts}")

        protected_door.open(self.WRONG_PASSWORD)
        print(f"  第 2 次尝试（错误密码）: attempts = {protected_door.access_attempts}")

        protected_door.open(self.CORRECT_PASSWORD)
        print(f"  第 3 次尝试（正确密码）: attempts = {protected_door.access_attempts}")

        assert protected_door.access_attempts == 3

    def test_real_door_has_no_protection(self):
        """
        测试：RealDoor 无保护 —— 对比说明保护代理的价值

        没有保护代理时，任何人都可以直接操作门。
        加了保护代理后，操作被拦截并校验。
        """
        print("\n--- 保护代理测试：RealDoor vs ProtectedDoor 对比 ---")

        # 无需密码即可操作真实门
        real = RealDoor("后门")
        result = real.open()
        print(f"  RealDoor.open()   : {result}")
        assert "门已打开" in result

        # 受保护的门需要密码
        protected = ProtectedDoor(RealDoor("后门"), "secret")
        denied = protected.open("wrong")
        print(f"  ProtectedDoor.open('wrong')  : {denied}")
        assert "权限不足" in denied

        allowed = protected.open("secret")
        print(f"  ProtectedDoor.open('secret') : {allowed}")
        assert "门已打开" in allowed

    def test_interface_consistency(self):
        """
        测试：RealDoor 和 ProtectedDoor 的接口签名一致性

        注意：ProtectedDoor 的 open/close 方法多了密码参数，
        这不是严格的"透明代理"，而是以安全为代价的折中。
        在 Python 中，可以通过 kwargs 或上下文管理器来保持签名一致。
        """
        print("\n--- 保护代理测试：接口签名说明 ---")

        real = RealDoor("测试门")
        protected = ProtectedDoor(real, "pwd")

        print(f"  RealDoor.open() 无需参数")
        print(f"  ProtectedDoor.open(password) 需要密码参数")
        print(f"  这是保护代理的合理折中 —— 安全性优先于透明性")


# ═══════════════════════════════════════════════════════════════════════
# 三、日志代理（Logging Proxy）测试
# ═══════════════════════════════════════════════════════════════════════


class TestLoggingProxy:
    """测试日志代理 —— LoggedService 的调用记录行为"""

    @pytest.fixture
    def logged_service(self):
        """创建带日志记录的服务"""
        real = RealService("订单服务")
        return LoggedService(real)

    def test_execute_is_logged(self, logged_service):
        """
        测试：execute() 调用被记录在日志中
        """
        print("\n--- 日志代理测试：execute() 调用记录 ---")
        result = logged_service.execute("处理订单 #1001")
        print(f"  执行结果: {result}")

        logs = logged_service.logs
        print(f"  日志条目数: {len(logs)}")

        assert len(logs) == 1
        assert logs[0]["method"] == "execute"
        assert logs[0]["args"] == ("处理订单 #1001",)
        assert "timestamp" in logs[0]
        assert "执行完毕" in logs[0]["result"]

    def test_get_status_is_logged(self, logged_service):
        """
        测试：get_status() 调用被记录在日志中
        """
        print("\n--- 日志代理测试：get_status() 调用记录 ---")
        result = logged_service.get_status()
        print(f"  状态查询: {result}")

        logs = logged_service.logs
        assert len(logs) == 1
        assert logs[0]["method"] == "get_status"
        assert logs[0]["args"] == ()

    def test_all_calls_are_logged(self, logged_service):
        """
        测试：所有方法调用均被记录，按顺序排列
        """
        print("\n--- 日志代理测试：所有调用均记录 ---")

        logged_service.execute("任务 A")
        logged_service.get_status()
        logged_service.execute("任务 B")
        logged_service.execute("任务 C")

        logs = logged_service.logs
        print(f"  总调用次数: {len(logs)}")

        for i, log in enumerate(logs):
            print(f"  [{i}] {log['method']}({log['args']}) → {log['result']}")

        assert len(logs) == 4
        assert logs[0]["method"] == "execute"
        assert logs[1]["method"] == "get_status"
        assert logs[2]["method"] == "execute"
        assert logs[3]["method"] == "execute"

    def test_logs_are_returned_as_copy(self, logged_service):
        """
        测试：logs 属性返回副本，外部修改不影响内部状态
        """
        print("\n--- 日志代理测试：日志返回副本 ---")
        logged_service.execute("测试任务")

        logs = logged_service.logs
        logs.append({"fake": "data"})

        # 原始日志不应受影响
        assert len(logged_service.logs) == 1
        print(f"  修改副本后，原始日志仍为 {len(logged_service.logs)} 条")

    def test_timestamp_in_log(self, logged_service):
        """
        测试：每条日志包含 ISO 格式时间戳
        """
        print("\n--- 日志代理测试：日志时间戳 ---")
        logged_service.execute("时间戳测试")

        log = logged_service.logs[0]
        assert "timestamp" in log
        # ISO 格式：YYYY-MM-DDTHH:MM:SS
        assert "T" in log["timestamp"]
        print(f"  时间戳: {log['timestamp']}")

    def test_real_service_still_works_independently(self):
        """
        测试：RealService 独立运行时不受代理影响

        真实服务不包含任何日志逻辑，职责单一。
        所有横切关注点（日志）由代理负责。
        """
        print("\n--- 日志代理测试：真实服务独立运行 ---")
        real = RealService("独立服务")

        result = real.execute("独立任务")
        print(f"  真实服务: {result}")

        assert "独立服务" in result
        assert "执行完毕" in result


# ═══════════════════════════════════════════════════════════════════════
# 四、通用代理（Generic Logging Proxy）测试
# ═══════════════════════════════════════════════════════════════════════


class TestGenericLoggingProxy:
    """测试通用日志代理 —— __getattr__ 动态代理"""

    def test_proxy_logs_service_methods(self):
        """
        测试：通用代理可以透明地记录任意对象的方法调用
        """
        print("\n--- 通用代理测试：透明代理任意对象 ---")
        real = RealService("测试服务")
        proxy = GenericLoggingProxy(real)

        result = proxy.execute("通用代理任务")
        print(f"  调用结果: {result}")
        print(f"  日志条目: {len(proxy.logs)}")

        assert len(proxy.logs) == 1
        assert proxy.logs[0]["method"] == "execute"
        assert "通用代理任务" in proxy.logs[0]["args"][0]

    def test_proxy_logs_property_access(self):
        """
        测试：通用代理对非 callable 属性的行为

        非 callable 属性（如 property）直接返回原值，不记录日志。
        这是 __getattr__ 实现的自然行为。
        """
        print("\n--- 通用代理测试：属性访问 ---")
        real = RealService("属性测试")
        proxy = GenericLoggingProxy(real)

        # 属性访问不触发日志
        name = proxy.name
        print(f"  访问 name 属性: {name}")

        assert name == "属性测试"
        # 属性访问不记录日志（只有 callable 才记录）
        # 注意：proxy.name 已通过 __getattr__ 返回，但不会产生日志

    def test_proxy_with_multiple_methods(self):
        """
        测试：通用代理可以记录多个不同方法的调用
        """
        print("\n--- 通用代理测试：多方法记录 ---")

        class Calculator:
            def add(self, a, b):
                return a + b

            def multiply(self, a, b):
                return a * b

            def get_history(self):
                return "无历史"

        calc = Calculator()
        proxy = GenericLoggingProxy(calc, name="CalcProxy")

        r1 = proxy.add(3, 5)
        r2 = proxy.multiply(4, 7)
        r3 = proxy.get_history()

        print(f"  add(3, 5)       = {r1}")
        print(f"  multiply(4, 7)  = {r2}")
        print(f"  get_history()   = {r3}")
        print(f"  日志条目         = {len(proxy.logs)}")

        assert len(proxy.logs) == 3
        assert proxy.logs[0]["method"] == "add"
        assert proxy.logs[0]["result"] == 8
        assert proxy.logs[1]["method"] == "multiply"
        assert proxy.logs[1]["result"] == 28
        assert proxy.logs[2]["method"] == "get_history"
        assert proxy.logs[2]["result"] == "无历史"
