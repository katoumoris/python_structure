"""
观察者模式 (Observer Pattern) 实现

定义对象间一对多的依赖关系，当一个对象状态发生改变时，
所有依赖它的对象都得到通知并自动更新。

核心角色：
  - Subject（主题/被观察者）：维护观察者列表，状态改变时通知所有观察者
  - Observer（观察者）：定义更新接口，收到通知后做出响应

本实现展示多种变体：
  1. 经典推模型（Push）：Subject 将数据推送给 Observer
  2. 拉模型（Pull）：Observer 主动从 Subject 拉取数据
  3. Pythonic 回调函数风格：弱化接口，直接用函数注册
  4. 简单事件系统：基于字典的事件注册/触发
"""

from abc import ABC, abstractmethod
from typing import Callable


# ═══════════════════════════════════════════════════════════════════════════════
# 观察者抽象基类 —— 所有具体观察者必须实现的统一接口
# ═══════════════════════════════════════════════════════════════════════════════

class Observer(ABC):
    """观察者接口 —— 定义 update() 方法，由 Subject 调用以传递通知"""

    @abstractmethod
    def update(self, temperature: float, humidity: float, pressure: float):
        """Subject 状态变化时调用此方法通知观察者

        Args:
            temperature: 当前温度（摄氏度）
            humidity: 当前湿度（百分比）
            pressure: 当前气压（hPa）
        """
        pass


# ═══════════════════════════════════════════════════════════════════════════════
# Subject 抽象基类 —— 维护观察者列表，负责注册、注销和通知
# ═══════════════════════════════════════════════════════════════════════════════

class Subject(ABC):
    """主题抽象基类 —— 所有被观察者的公共接口"""

    @abstractmethod
    def attach(self, observer: Observer):
        """注册（订阅）一个观察者"""
        pass

    @abstractmethod
    def detach(self, observer: Observer):
        """注销（取消订阅）一个观察者"""
        pass

    @abstractmethod
    def notify(self):
        """通知所有已注册的观察者"""
        pass


# ═══════════════════════════════════════════════════════════════════════════════
# 1. 经典推模型 (Push Model) — Subject 主动推送数据给 Observer
#    数据作为 update() 的参数传递，Observer 被动接收
# ═══════════════════════════════════════════════════════════════════════════════

class WeatherStation(Subject):
    """气象站 —— 具体 Subject（被观察者）

    推模型：定期从传感器读取温湿度气压数据，
    状态变化时调用 notify() 将最新数据推送给所有注册的 Observer。

    特点：
    - Observer 无需主动查询，数据随通知一并到达
    - 适合数据量小、所有 Observer 需要的字段大致相同的场景
    - 缺点：Observer 可能收到不需要的数据字段
    """

    def __init__(self, name: str = "中央气象站"):
        self._name = name
        self._observers: list[Observer] = []
        # 气象数据（被观察的状态）
        self._temperature: float = 0.0
        self._humidity: float = 0.0
        self._pressure: float = 1013.25

    def attach(self, observer: Observer):
        """注册观察者 —— 添加到通知列表"""
        if observer not in self._observers:
            self._observers.append(observer)
            print(f"📋 [{self._name}] 注册观察者: {observer}")

    def detach(self, observer: Observer):
        """注销观察者 —— 从通知列表中移除

        ⚠️ 重要：必须提供 detach 机制，否则可能导致内存泄漏 ——
        已销毁的 Observer 对象仍被 Subject 引用，无法被 GC 回收。
        """
        if observer in self._observers:
            self._observers.remove(observer)
            print(f"📋 [{self._name}] 注销观察者: {observer}")

    def notify(self):
        """推模型通知：将所有最新数据推送给每个观察者

        遍历观察者列表，逐一调用 update() 并传入当前气象数据。
        遍历期间若某观察者抛出异常，默认会中断后续通知 ——
        生产环境可考虑 try/except 包裹以隔离异常观察者。
        """
        print(f"📡 [{self._name}] 推送通知 → {len(self._observers)} 个观察者")
        for observer in self._observers:
            observer.update(self._temperature, self._humidity, self._pressure)

    def set_measurements(self, temperature: float, humidity: float, pressure: float):
        """更新气象数据并触发通知 —— 模拟传感器数据写入

        这是 Subject 状态变更的入口：
        1. 保存最新读数
        2. 调用 notify() 推送更新

        Args:
            temperature: 温度（°C）
            humidity: 湿度（%）
            pressure: 气压（hPa）
        """
        self._temperature = temperature
        self._humidity = humidity
        self._pressure = pressure
        self.notify()

    # ── 拉模型相关属性：允许 Observer 主动拉取数据 ──

    @property
    def temperature(self) -> float:
        """当前温度（拉模型入口点之一）"""
        return self._temperature

    @property
    def humidity(self) -> float:
        """当前湿度（拉模型入口点之一）"""
        return self._humidity

    @property
    def pressure(self) -> float:
        """当前气压（拉模型入口点之一）"""
        return self._pressure

    @property
    def observer_count(self) -> int:
        """当前已注册的观察者数量"""
        return len(self._observers)

    def __str__(self):
        return self._name


# ═══════════════════════════════════════════════════════════════════════════════
# 具体观察者 —— 不同用途的显示面板
# ═══════════════════════════════════════════════════════════════════════════════

class CurrentConditionsDisplay(Observer):
    """当前状况面板 —— 显示实时温湿度

    推模型：被动接收 Subject 推送的数据并直接显示。
    这是最简单的 Observer 实现。
    """

    def __init__(self, name: str = "当前状况面板"):
        self._name = name
        self._temperature: float = 0.0
        self._humidity: float = 0.0

    def update(self, temperature: float, humidity: float, pressure: float):
        """接收 Subject 推送的数据并刷新显示"""
        self._temperature = temperature
        self._humidity = humidity
        self._display()

    def _display(self):
        """内部显示逻辑"""
        print(f"🌤️  [{self._name}] 当前温度: {self._temperature}°C, "
              f"湿度: {self._humidity}%")

    @property
    def temperature(self) -> float:
        return self._temperature

    @property
    def humidity(self) -> float:
        return self._humidity

    def __str__(self):
        return self._name


class StatisticsDisplay(Observer):
    """统计数据面板 —— 记录历史温度并显示统计信息

    推模型：每次 update() 时记录温度值，
    可以输出历史的最高/最低/平均温度。
    """

    def __init__(self, name: str = "统计数据面板"):
        self._name = name
        self._temperatures: list[float] = []

    def update(self, temperature: float, humidity: float, pressure: float):
        """接收推送数据并统计数据"""
        self._temperatures.append(temperature)
        self._display()

    def _display(self):
        """显示统计摘要"""
        if not self._temperatures:
            return
        count = len(self._temperatures)
        avg_temp = sum(self._temperatures) / count
        min_temp = min(self._temperatures)
        max_temp = max(self._temperatures)
        print(f"📊 [{self._name}] 样本数: {count} "
              f"| 平均: {avg_temp:.1f}°C "
              f"| 最低: {min_temp:.1f}°C "
              f"| 最高: {max_temp:.1f}°C")

    @property
    def sample_count(self) -> int:
        """数据样本数量"""
        return len(self._temperatures)

    @property
    def average_temperature(self) -> float:
        """平均温度"""
        if not self._temperatures:
            return 0.0
        return sum(self._temperatures) / len(self._temperatures)

    def __str__(self):
        return self._name


class ForecastDisplay(Observer):
    """天气预报面板 —— 根据气压变化预测趋势

    推模型：接收当前数据并与上一次记录比较，
    基于气压变化率预测短期天气趋势。
    """

    def __init__(self, name: str = "天气预报面板"):
        self._name = name
        self._last_pressure: float = 1013.25
        self._current_pressure: float = 1013.25

    def update(self, temperature: float, humidity: float, pressure: float):
        """接收推送数据并基于气压变化做预测"""
        self._last_pressure = self._current_pressure
        self._current_pressure = pressure
        self._display()

    def _display(self):
        """显示天气预报"""
        delta = self._current_pressure - self._last_pressure
        if delta > 1:
            forecast = "☀️ 天气即将转好（气压上升）"
        elif delta < -1:
            forecast = "🌧️ 天气可能变差（气压下降）"
        else:
            forecast = "⛅ 天气基本稳定（气压不变）"
        print(f"🔮 [{self._name}] 当前气压: {self._current_pressure:.1f} hPa "
              f"| 变化: {delta:+.1f} | {forecast}")

    @property
    def current_pressure(self) -> float:
        return self._current_pressure

    def __str__(self):
        return self._name


# ═══════════════════════════════════════════════════════════════════════════════
# 2. 拉模型 (Pull Model) — Observer 主动从 Subject 拉取所需数据
#    Subject 只发出"状态已变化"信号，Observer 根据自身需求选择性拉取
# ═══════════════════════════════════════════════════════════════════════════════

class PullWeatherStation(Subject):
    """拉模型气象站 —— 只通知"状态已变"，不传递具体数据

    与推模型的区别：
    - Subject: notify() 调用 observer.update() 时不传参数（或只传 self）
    - Observer: update() 方法内部通过 subject 引用主动拉取需要的数据
    - 优点：Observer 按需获取，减少不必要的数据传输
    - 缺点：Observer 需要持有 Subject 引用，耦合度略高
    """

    def __init__(self, name: str = "拉模型气象站"):
        self._name = name
        self._observers: list["PullObserver"] = []
        self._temperature: float = 0.0
        self._humidity: float = 0.0
        self._pressure: float = 1013.25
        self._wind_speed: float = 0.0  # 额外的数据字段

    def attach(self, observer: "PullObserver"):
        """注册拉模型观察者"""
        if observer not in self._observers:
            self._observers.append(observer)
            print(f"📋 [{self._name}] 注册拉模型观察者: {observer}")

    def detach(self, observer: "PullObserver"):
        """注销拉模型观察者"""
        if observer in self._observers:
            self._observers.remove(observer)
            print(f"📋 [{self._name}] 注销拉模型观察者: {observer}")

    def notify(self):
        """拉模型通知：只告知状态已变，由 Observer 自行拉取数据"""
        print(f"📡 [{self._name}] 触发拉模型通知 → {len(self._observers)} 个观察者")
        for observer in self._observers:
            observer.update(self)

    def set_measurements(self, temperature: float, humidity: float,
                         pressure: float, wind_speed: float = 0.0):
        """更新数据并触发拉模型通知"""
        self._temperature = temperature
        self._humidity = humidity
        self._pressure = pressure
        self._wind_speed = wind_speed
        self.notify()

    @property
    def temperature(self) -> float:
        return self._temperature

    @property
    def humidity(self) -> float:
        return self._humidity

    @property
    def pressure(self) -> float:
        return self._pressure

    @property
    def wind_speed(self) -> float:
        return self._wind_speed

    @property
    def observer_count(self) -> int:
        return len(self._observers)

    def __str__(self):
        return self._name


class PullObserver(ABC):
    """拉模型观察者接口 —— update() 接收 Subject 引用而非具体数据"""

    @abstractmethod
    def update(self, subject: PullWeatherStation):
        """Subject 状态变化通知，由监听者自行从 subject 拉取所需数据"""
        pass


class PullTemperatureDisplay(PullObserver):
    """拉模型温度显示 —— 只关心温度，从 Subject 中主动拉取

    对比推模型：此 Observer 只拉取自己需要的 temperature，
    忽略 humidity、pressure、wind_speed 等无关数据。
    """

    def __init__(self, name: str = "拉模型温度面板"):
        self._name = name
        self._temperature: float = 0.0

    def update(self, subject: PullWeatherStation):
        """从 Subject 主动拉取温度数据（其他字段不关心）"""
        self._temperature = subject.temperature
        print(f"🔄 [{self._name}] 拉取温度: {self._temperature}°C"
              f"（忽略湿度、气压、风速）")

    @property
    def temperature(self) -> float:
        return self._temperature

    def __str__(self):
        return self._name


class PullWindDisplay(PullObserver):
    """拉模型风速显示 —— 只关心风速

    展示了拉模型的优势：新增字段（wind_speed）时，
    不影响已有的观察者（它们只拉取自己关心的字段）。
    """

    def __init__(self, name: str = "拉模型风速面板"):
        self._name = name
        self._wind_speed: float = 0.0

    def update(self, subject: PullWeatherStation):
        """从 Subject 主动拉取风速数据"""
        self._wind_speed = subject.wind_speed
        print(f"🔄 [{self._name}] 拉取风速: {self._wind_speed} m/s")

    @property
    def wind_speed(self) -> float:
        return self._wind_speed

    def __str__(self):
        return self._name


# ═══════════════════════════════════════════════════════════════════════════════
# 3. Pythonic 回调函数风格 —— 弱化接口，用函数注册代替类继承
#    利用 Python 一等函数特性，Observer 可以是任意可调用对象
# ═══════════════════════════════════════════════════════════════════════════════

class EventSubject:
    """基于回调函数的轻量级 Subject —— Pythonic 观察者模式

    与经典 OOP 实现不同：
    - 观察者不再是实现特定接口的类，而是任意可调用对象（函数/lambda）
    - 注册/注销不再依赖类类型匹配，直接比较函数对象引用
    - 极度简洁，适合脚本和小型应用场景

    ⚠️ 局限性：
    - lambda 匿名函数无法从外部 detach（没有引用）
    - 无类型约束，回调签名靠约定保障
    - 不适合复杂观察者需要维护内部状态的场景
    """

    def __init__(self, name: str = "事件主题"):
        self._name = name
        # _callbacks 存储可调用对象（函数、lambda、绑定的方法）
        self._callbacks: list[Callable] = []
        self._temperature: float = 0.0
        self._humidity: float = 0.0

    def subscribe(self, callback: Callable):
        """注册回调 —— 任何可调用对象都可以成为"观察者"

        Args:
            callback: 签名为 callback(temperature, humidity) 的可调用对象
        """
        if callback not in self._callbacks:
            self._callbacks.append(callback)
            name = getattr(callback, "__name__", repr(callback))
            print(f"🔗 [{self._name}] 注册回调: {name}")

    def unsubscribe(self, callback: Callable):
        """注销回调 —— 通过函数引用移除"""
        if callback in self._callbacks:
            self._callbacks.remove(callback)
            name = getattr(callback, "__name__", repr(callback))
            print(f"🔗 [{self._name}] 注销回调: {name}")

    def notify(self):
        """触发所有已注册的回调"""
        print(f"📡 [{self._name}] 触发回调 → {len(self._callbacks)} 个订阅者")
        for callback in self._callbacks:
            callback(self._temperature, self._humidity)

    def set_measurements(self, temperature: float, humidity: float):
        """更新数据并触发回调"""
        self._temperature = temperature
        self._humidity = humidity
        self.notify()

    @property
    def observer_count(self) -> int:
        return len(self._callbacks)

    def __str__(self):
        return self._name


# ═══════════════════════════════════════════════════════════════════════════════
# 4. 简单事件系统 —— 基于字典的多事件类型注册/触发
#    类似 DOM 事件模型：按事件名分组管理回调
# ═══════════════════════════════════════════════════════════════════════════════

class SimpleEventSystem:
    """简单的发布-订阅事件总线

    特性：
    - 事件按名称分组（"temperature_change", "humidity_alert" 等）
    - 每个事件名下可有多个回调
    - 支持带任意参数的触发，参数传递给所有匹配的回调
    - 适用于应用内跨模块解耦通信

    与现代消息队列/事件总线的区别：
    - 进程内同步调用（不是异步消息）
    - 无持久化（重启后事件丢失）
    - 无消息确认/重试机制
    """

    def __init__(self):
        # 事件名 → 回调列表 的映射
        self._events: dict[str, list[Callable]] = {}

    def on(self, event_name: str, callback: Callable):
        """注册事件监听器

        Args:
            event_name: 事件名称（自定义字符串）
            callback: 事件触发时调用的回调函数
        """
        if event_name not in self._events:
            self._events[event_name] = []
        if callback not in self._events[event_name]:
            self._events[event_name].append(callback)
            cb_name = getattr(callback, "__name__", repr(callback))
            print(f"🔗 [事件系统] 注册 '{event_name}' → {cb_name}")

    def off(self, event_name: str, callback: Callable):
        """注销事件监听器"""
        if event_name in self._events and callback in self._events[event_name]:
            self._events[event_name].remove(callback)
            cb_name = getattr(callback, "__name__", repr(callback))
            print(f"🔗 [事件系统] 注销 '{event_name}' → {cb_name}")

    def emit(self, event_name: str, *args, **kwargs):
        """触发指定事件 —— 调用所有已注册的回调

        Args:
            event_name: 要触发的事件名称
            *args: 传递给回调的位置参数
            **kwargs: 传递给回调的关键字参数
        """
        if event_name in self._events:
            callbacks = list(self._events[event_name])
            print(f"📡 [事件系统] 触发 '{event_name}' → {len(callbacks)} 个回调")
            for callback in callbacks:
                callback(*args, **kwargs)

    def clear(self):
        """清空所有事件注册"""
        self._events.clear()

    @property
    def event_names(self) -> list[str]:
        """返回所有已注册的事件名"""
        return list(self._events.keys())

    def listener_count(self, event_name: str) -> int:
        """返回指定事件的监听器数量"""
        return len(self._events.get(event_name, []))


# ═══════════════════════════════════════════════════════════════════════════════
# 演示入口
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # ── 1. 经典推模型演示 ──
    print("=" * 60)
    print("1. 经典推模型 (Push Model)")
    print("=" * 60)

    weather_station = WeatherStation("北京气象站")

    current_display = CurrentConditionsDisplay()
    stats_display = StatisticsDisplay()
    forecast_display = ForecastDisplay()

    weather_station.attach(current_display)
    weather_station.attach(stats_display)
    weather_station.attach(forecast_display)

    print("\n--- 第一次测量 ---")
    weather_station.set_measurements(25.5, 65.0, 1013.0)
    print("\n--- 第二次测量 ---")
    weather_station.set_measurements(27.8, 70.0, 1010.0)
    print("\n--- 第三次测量 ---")
    weather_station.set_measurements(22.1, 90.0, 1007.0)

    print("\n--- 注销当前状况面板 ---")
    weather_station.detach(current_display)
    weather_station.set_measurements(20.0, 85.0, 1009.0)

    # ── 2. 拉模型演示 ──
    print("\n" + "=" * 60)
    print("2. 拉模型 (Pull Model)")
    print("=" * 60)

    pull_station = PullWeatherStation()

    temp_display = PullTemperatureDisplay()
    wind_display = PullWindDisplay()

    pull_station.attach(temp_display)
    pull_station.attach(wind_display)

    print("\n--- 拉模型测量（含风速） ---")
    pull_station.set_measurements(30.0, 50.0, 1015.0, wind_speed=12.5)
    pull_station.set_measurements(28.0, 55.0, 1013.0, wind_speed=8.0)

    # ── 3. Pythonic 回调风格演示 ──
    print("\n" + "=" * 60)
    print("3. Pythonic 回调函数风格")
    print("=" * 60)

    event_subject = EventSubject("回调气象站")

    def log_temperature(temp, humidity):
        """函数形式的观察者：打印温度日志"""
        print(f"📝 [日志回调] 温度告警: {temp}°C (阈值: 30°C)"
              + (" ⚠️ 高温!" if temp > 30 else ""))

    def save_to_db(temp, humidity):
        """函数形式的观察者：模拟数据库存储"""
        print(f"💾 [数据库回调] 保存记录: temp={temp}, humidity={humidity}")

    event_subject.subscribe(log_temperature)
    event_subject.subscribe(save_to_db)

    event_subject.set_measurements(32.0, 45.0)  # 触发高温告警
    event_subject.set_measurements(28.0, 60.0)  # 正常范围

    event_subject.unsubscribe(log_temperature)
    print("\n--- 注销日志回调后 ---")
    event_subject.set_measurements(35.0, 40.0)

    # ── 4. 简单事件系统演示 ──
    print("\n" + "=" * 60)
    print("4. 简单事件系统 (Event Bus)")
    print("=" * 60)

    bus = SimpleEventSystem()

    def handle_temperature_change(value):
        print(f"🌡️  温度变化事件: {value}°C")

    def handle_humidity_alert(value):
        print(f"💧 湿度告警事件: {value}%")

    def handle_all_sensor_data(sensor_name, value):
        print(f"📡 传感器 [{sensor_name}]: {value}")

    bus.on("temperature_change", handle_temperature_change)
    bus.on("humidity_alert", handle_humidity_alert)
    bus.on("sensor_data", handle_all_sensor_data)

    print("\n--- 触发不同事件 ---")
    bus.emit("temperature_change", 36.5)
    bus.emit("humidity_alert", 95)
    bus.emit("sensor_data", "风速传感器", 15.2)
    bus.emit("sensor_data", "气压传感器", 1008.3)

    print(f"\n已注册事件: {bus.event_names}")
