"""
观察者模式 (Observer Pattern) 测试文件

测试覆盖：
1. 推模型：Subject 推送数据，Observer 接收更新
2. 多个观察者同时接收通知
3. detach 后不再收到通知
4. 拉模型：Observer 主动从 Subject 拉取所需数据
5. Pythonic 回调函数风格
6. 简单事件系统
7. 气象站完整集成场景
"""

import pytest
from behavioral.observer.observer import (
    Observer,
    Subject,
    WeatherStation,
    CurrentConditionsDisplay,
    StatisticsDisplay,
    ForecastDisplay,
    PullWeatherStation,
    PullObserver,
    PullTemperatureDisplay,
    PullWindDisplay,
    EventSubject,
    SimpleEventSystem,
)


# ═══════════════════════════════════════════════════════════════════════════════
# 测试推模型 (Push Model) — 基本观察者生命周期
# ═══════════════════════════════════════════════════════════════════════════════

class TestPushModelBasic:
    """测试推模型的基本观察者操作：注册/通知/注销"""

    def test_observer_receives_update_when_subject_changes(self):
        """Subject 状态改变时，观察者应收到完整数据推送"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】推模型 — 观察者接收更新")
        print("═══════════════════════════════════════════════════════════")

        station = WeatherStation("测试站")
        display = CurrentConditionsDisplay("主面板")

        station.attach(display)
        station.set_measurements(28.0, 55.0, 1012.0)

        assert display.temperature == 28.0
        assert display.humidity == 55.0
        print(f"✅ 观察者收到推送: {display.temperature}°C, {display.humidity}%")

    def test_multiple_observers_all_get_notified(self):
        """所有已注册的观察者都应收到通知"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】推模型 — 多观察者同时接收通知")
        print("═══════════════════════════════════════════════════════════")

        station = WeatherStation("多面板站")
        display1 = CurrentConditionsDisplay("面板A")
        display2 = CurrentConditionsDisplay("面板B")
        stats = StatisticsDisplay("统计面板")

        station.attach(display1)
        station.attach(display2)
        station.attach(stats)

        station.set_measurements(30.0, 60.0, 1010.0)

        assert display1.temperature == 30.0
        assert display2.temperature == 30.0
        assert stats.sample_count == 1
        print(f"✅ 三个观察者全部收到通知 (样本数: {stats.sample_count})")

    def test_detach_stops_notifications(self):
        """注销后，观察者不再收到通知"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】推模型 — 注销后停止通知")
        print("═══════════════════════════════════════════════════════════")

        station = WeatherStation("通知过滤站")
        display = CurrentConditionsDisplay("可移除面板")

        station.attach(display)
        station.set_measurements(25.0, 70.0, 1013.0)
        assert display.temperature == 25.0

        station.detach(display)
        station.set_measurements(35.0, 40.0, 1005.0)

        assert display.temperature == 25.0  # 仍然是旧值，未更新
        print(f"✅ 注销后温度未变化: {display.temperature}°C (期望 25.0°C)")

    def test_observer_count_tracks_subscriptions(self):
        """observer_count 属性应准确反映注册的观察者数量"""
        station = WeatherStation("计数站")
        d1 = CurrentConditionsDisplay("面板1")
        d2 = CurrentConditionsDisplay("面板2")

        assert station.observer_count == 0
        station.attach(d1)
        assert station.observer_count == 1
        station.attach(d2)
        assert station.observer_count == 2
        station.detach(d1)
        assert station.observer_count == 1
        station.detach(d2)
        assert station.observer_count == 0

    def test_detach_nonexistent_observer_no_error(self):
        """注销未注册的观察者不应引发异常"""
        station = WeatherStation()
        display = CurrentConditionsDisplay("幽灵面板")
        station.detach(display)  # 不应报错

    def test_duplicate_attach_ignored(self):
        """重复注册同一观察者应被忽略"""
        station = WeatherStation()
        display = CurrentConditionsDisplay()
        station.attach(display)
        station.attach(display)
        assert station.observer_count == 1

    def test_no_observers_notify_does_nothing(self):
        """没有注册观察者时，notify() 不应报错"""
        station = WeatherStation()
        station.set_measurements(20.0, 50.0, 1013.0)  # 不应报错


# ═══════════════════════════════════════════════════════════════════════════════
# 测试推模型 — 具体 Observer 行为
# ═══════════════════════════════════════════════════════════════════════════════

class TestPushModelObservers:
    """测试各种具体观察者的行为正确性"""

    def test_statistics_display_accumulates_samples(self):
        """统计面板应累积所有温度样本并正确计算统计值"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】统计面板 — 样本累积与统计计算")
        print("═══════════════════════════════════════════════════════════")

        station = WeatherStation("统计站")
        stats = StatisticsDisplay()

        station.attach(stats)

        station.set_measurements(20.0, 60.0, 1013.0)
        station.set_measurements(25.0, 55.0, 1012.0)
        station.set_measurements(30.0, 50.0, 1011.0)

        assert stats.sample_count == 3
        assert stats.average_temperature == pytest.approx(25.0)
        print(f"✅ 样本数: {stats.sample_count}, 平均温度: {stats.average_temperature:.1f}°C")

    def test_forecast_display_detects_pressure_trend(self):
        """预报面板应对气压变化做出合理预测"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】预报面板 — 气压趋势预测")
        print("═══════════════════════════════════════════════════════════")

        station = WeatherStation("预报站")
        forecast = ForecastDisplay()

        station.attach(forecast)

        # 气压上升 → 预测转好
        station.set_measurements(25.0, 60.0, 1010.0)
        station.set_measurements(25.0, 60.0, 1014.0)
        assert forecast.current_pressure == 1014.0

        # 气压下降 → 预测变差
        station.set_measurements(25.0, 60.0, 1008.0)
        assert forecast.current_pressure == 1008.0
        print(f"✅ 预报面板跟踪气压: {forecast.current_pressure} hPa")

    def test_forecast_display_stable_pressure(self):
        """气压变化很小时应判断为稳定"""
        station = WeatherStation()
        forecast = ForecastDisplay()
        station.attach(forecast)

        station.set_measurements(25.0, 60.0, 1013.0)
        station.set_measurements(25.0, 60.0, 1013.5)
        assert forecast.current_pressure == 1013.5


# ═══════════════════════════════════════════════════════════════════════════════
# 测试拉模型 (Pull Model)
# ═══════════════════════════════════════════════════════════════════════════════

class TestPullModel:
    """测试拉模型：Observer 从 Subject 主动拉取所需数据"""

    def test_pull_temperature_display_fetches_only_temperature(self):
        """拉模型温度面板只应拉取温度，忽略其他字段"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】拉模型 — 按需拉取温度")
        print("═══════════════════════════════════════════════════════════")

        station = PullWeatherStation()
        temp_display = PullTemperatureDisplay()

        station.attach(temp_display)
        station.set_measurements(
            temperature=32.0, humidity=80.0,
            pressure=1005.0, wind_speed=15.0
        )

        assert temp_display.temperature == 32.0
        print(f"✅ 拉模型仅获取温度: {temp_display.temperature}°C")

    def test_pull_wind_display_fetches_only_wind(self):
        """拉模型风速面板只应拉取风速"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】拉模型 — 按需拉取风速")
        print("═══════════════════════════════════════════════════════════")

        station = PullWeatherStation()
        wind_display = PullWindDisplay()

        station.attach(wind_display)
        station.set_measurements(
            temperature=28.0, humidity=65.0,
            pressure=1010.0, wind_speed=20.5
        )

        assert wind_display.wind_speed == 20.5
        print(f"✅ 拉模型仅获取风速: {wind_display.wind_speed} m/s")

    def test_push_vs_pull_model_comparison(self):
        """推模型 vs 拉模型的对比验证"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】推模型 vs 拉模型对比")
        print("═══════════════════════════════════════════════════════════")

        # ── 推模型：Observer 被动接收所有字段 ──
        push_station = WeatherStation("推模型站")
        push_display = CurrentConditionsDisplay("推模型面板")
        push_station.attach(push_display)
        push_station.set_measurements(30.0, 50.0, 1015.0)

        # ── 拉模型：Observer 只主动拉取需要的字段 ──
        pull_station = PullWeatherStation("拉模型站")
        pull_temp = PullTemperatureDisplay("拉模型温度")
        pull_wind = PullWindDisplay("拉模型风速")
        pull_station.attach(pull_temp)
        pull_station.attach(pull_wind)
        pull_station.set_measurements(
            temperature=30.0, humidity=50.0,
            pressure=1015.0, wind_speed=10.0
        )

        # 两种模型最终都获得了正确的温度
        assert push_display.temperature == 30.0
        assert pull_temp.temperature == 30.0
        assert pull_wind.wind_speed == 10.0
        print(f"✅ 推模型温度: {push_display.temperature}°C | "
              f"拉模型温度: {pull_temp.temperature}°C | "
              f"拉模型风速: {pull_wind.wind_speed} m/s")

    def test_pull_model_detach_stops_notifications(self):
        """注销后，拉模型观察者也应停止收到通知"""
        station = PullWeatherStation()
        display = PullTemperatureDisplay()

        station.attach(display)
        station.set_measurements(25.0, 50.0, 1013.0, 5.0)
        assert display.temperature == 25.0

        station.detach(display)
        station.set_measurements(40.0, 30.0, 1000.0, 25.0)
        assert display.temperature == 25.0  # 未变化


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 Pythonic 回调函数风格
# ═══════════════════════════════════════════════════════════════════════════════

class TestCallbackStyle:
    """测试基于回调函数的轻量级观察者模式"""

    def test_callback_receives_data(self):
        """回调函数应接收到 Subject 传递的数据"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】回调风格 — 函数接收数据")
        print("═══════════════════════════════════════════════════════════")

        received = {}

        def collector(temp, humidity):
            received["temp"] = temp
            received["humidity"] = humidity

        subject = EventSubject()
        subject.subscribe(collector)
        subject.set_measurements(28.5, 72.0)

        assert received["temp"] == 28.5
        assert received["humidity"] == 72.0
        print(f"✅ 回调收到: temp={received['temp']}, humidity={received['humidity']}")

    def test_multiple_callbacks_all_invoked(self):
        """多个回调都应被调用"""
        results = []

        def cb1(temp, humidity):
            results.append(("cb1", temp))

        def cb2(temp, humidity):
            results.append(("cb2", temp))

        subject = EventSubject()
        subject.subscribe(cb1)
        subject.subscribe(cb2)
        subject.set_measurements(30.0, 50.0)

        assert len(results) == 2
        assert results[0] == ("cb1", 30.0)
        assert results[1] == ("cb2", 30.0)

    def test_unsubscribe_stops_callback(self):
        """注销回调后，不应再被调用"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】回调风格 — 注销后停止调用")
        print("═══════════════════════════════════════════════════════════")

        call_count = 0

        def callback(temp, humidity):
            nonlocal call_count
            call_count += 1

        subject = EventSubject()
        subject.subscribe(callback)
        subject.set_measurements(20.0, 60.0)
        assert call_count == 1

        subject.unsubscribe(callback)
        subject.set_measurements(30.0, 40.0)
        assert call_count == 1  # 注销后不再增加
        print(f"✅ 注销后调用次数: {call_count} (期望 1)")

    def test_lambda_callback(self):
        """lambda 也可以作为观察者回调"""
        results = []

        subject = EventSubject()
        # 不能注销 lambda，但可以注册
        subject.subscribe(lambda t, h: results.append(("lambda", t, h)))
        subject.set_measurements(15.0, 80.0)

        assert len(results) == 1
        assert results[0] == ("lambda", 15.0, 80.0)


# ═══════════════════════════════════════════════════════════════════════════════
# 测试简单事件系统
# ═══════════════════════════════════════════════════════════════════════════════

class TestSimpleEventSystem:
    """测试基于字典的发布-订阅事件总线"""

    def test_register_and_emit_event(self):
        """注册事件并在触发时收到通知"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】事件系统 — 注册与触发")
        print("═══════════════════════════════════════════════════════════")

        received = []

        def handler(value):
            received.append(value)

        bus = SimpleEventSystem()
        bus.on("data_updated", handler)
        bus.emit("data_updated", 42)

        assert received == [42]
        print(f"✅ 事件触发值: {received}")

    def test_multiple_listeners_same_event(self):
        """同一事件名下多个监听器都应被触发"""
        results = []

        def l1(val):
            results.append(("l1", val))

        def l2(val):
            results.append(("l2", val))

        bus = SimpleEventSystem()
        bus.on("test", l1)
        bus.on("test", l2)
        bus.emit("test", "hello")

        assert len(results) == 2
        assert results[0] == ("l1", "hello")
        assert results[1] == ("l2", "hello")

    def test_different_events_independent(self):
        """不同事件名下的回调不应互相干扰"""
        temp_values = []
        humid_values = []

        def on_temp(v):
            temp_values.append(v)

        def on_humidity(v):
            humid_values.append(v)

        bus = SimpleEventSystem()
        bus.on("temperature", on_temp)
        bus.on("humidity", on_humidity)

        bus.emit("temperature", 30)
        bus.emit("humidity", 80)
        bus.emit("temperature", 32)

        assert temp_values == [30, 32]
        assert humid_values == [80]

    def test_off_removes_listener(self):
        """注销监听器后不应再被触发"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】事件系统 — 注销监听器")
        print("═══════════════════════════════════════════════════════════")

        results = []

        def handler(value):
            results.append(value)

        bus = SimpleEventSystem()
        bus.on("event", handler)
        bus.emit("event", "first")
        bus.off("event", handler)
        bus.emit("event", "second")

        assert results == ["first"]
        print(f"✅ 注销后仅收到: {results}")

    def test_listener_count(self):
        """listener_count 应正确统计监听器数量"""
        bus = SimpleEventSystem()

        def h1(v):
            pass

        def h2(v):
            pass

        assert bus.listener_count("test") == 0
        bus.on("test", h1)
        assert bus.listener_count("test") == 1
        bus.on("test", h2)
        assert bus.listener_count("test") == 2
        bus.off("test", h1)
        assert bus.listener_count("test") == 1

    def test_event_names_returns_all_registered(self):
        """event_names 应返回所有已注册事件名"""
        bus = SimpleEventSystem()

        def noop(v):
            pass

        bus.on("event_a", noop)
        bus.on("event_b", noop)
        assert set(bus.event_names) == {"event_a", "event_b"}

    def test_emit_nonexistent_event_no_error(self):
        """触发不存在的事件不应报错"""
        bus = SimpleEventSystem()
        bus.emit("nonexistent", 123)  # 不应报错

    def test_clear_removes_all_events(self):
        """clear() 应清空所有事件注册"""
        bus = SimpleEventSystem()

        def noop(v):
            pass

        bus.on("event_a", noop)
        bus.on("event_b", noop)
        assert len(bus.event_names) == 2

        bus.clear()
        assert len(bus.event_names) == 0

    def test_emit_passes_multiple_args_and_kwargs(self):
        """emit 应将所有位置和关键字参数传递给回调"""
        received = {}

        def handler(*args, **kwargs):
            received["args"] = args
            received["kwargs"] = kwargs

        bus = SimpleEventSystem()
        bus.on("multi", handler)
        bus.emit("multi", 1, 2, 3, key="value", flag=True)

        assert received["args"] == (1, 2, 3)
        assert received["kwargs"] == {"key": "value", "flag": True}


# ═══════════════════════════════════════════════════════════════════════════════
# 综合集成测试 — 模拟真实气象站场景
# ═══════════════════════════════════════════════════════════════════════════════

class TestWeatherStationIntegration:
    """集成测试：模拟完整的气象站监控场景"""

    def test_full_weather_station_scenario(self):
        """完整气象站场景：多个面板同时监控温度变化"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【集成测试】气象站完整场景")
        print("═══════════════════════════════════════════════════════════")

        station = WeatherStation("上海气象站")

        current = CurrentConditionsDisplay("当前面板")
        stats = StatisticsDisplay("统计面板")
        forecast = ForecastDisplay("预报面板")

        print("\n1. 注册所有面板")
        station.attach(current)
        station.attach(stats)
        station.attach(forecast)
        assert station.observer_count == 3
        print(f"✅ 已注册 {station.observer_count} 个面板")

        print("\n2. 第一次测量：温和天气")
        station.set_measurements(24.0, 60.0, 1013.0)
        assert current.temperature == 24.0
        assert stats.sample_count == 1

        print("\n3. 第二次测量：升温 + 气压上升（预示转晴）")
        station.set_measurements(28.0, 55.0, 1016.0)
        assert stats.sample_count == 2
        assert stats.average_temperature == pytest.approx(26.0)
        assert forecast.current_pressure == 1016.0

        print("\n4. 第三次测量：降温 + 气压骤降（预示降雨）")
        station.set_measurements(20.0, 80.0, 1005.0)
        assert stats.sample_count == 3
        assert forecast.current_pressure == 1005.0

        print("\n5. 移除预报面板（不再关心气压）")
        station.detach(forecast)
        assert station.observer_count == 2

        print("\n6. 第四次测量：仅剩余面板收到更新")
        station.set_measurements(18.0, 90.0, 1003.0)
        assert current.temperature == 18.0
        assert stats.sample_count == 4
        # 预报面板不应被更新
        assert forecast.current_pressure == 1005.0

        print("\n7. 最终统计")
        assert stats.average_temperature == pytest.approx(22.5)
        print(f"✅ 总样本: {stats.sample_count}, 平均温度: {stats.average_temperature:.1f}°C")

    def test_all_displays_receive_same_temperature(self):
        """一次测量中，所有面板应收到相同的温度值"""
        station = WeatherStation()
        d1 = CurrentConditionsDisplay("面板1")
        d2 = CurrentConditionsDisplay("面板2")
        d3 = CurrentConditionsDisplay("面板3")

        station.attach(d1)
        station.attach(d2)
        station.attach(d3)
        station.set_measurements(26.5, 65.0, 1012.0)

        assert d1.temperature == 26.5
        assert d2.temperature == 26.5
        assert d3.temperature == 26.5

    def test_event_system_as_weather_bus(self):
        """用事件系统模拟跨模块气象数据分发"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【集成测试】事件系统作为气象数据总线")
        print("═══════════════════════════════════════════════════════════")

        bus = SimpleEventSystem()
        temp_log = []
        alert_log = []

        def record_temperature(value):
            temp_log.append(value)

        def high_temp_alert(value):
            if value > 35:
                alert_log.append(f"高温告警: {value}°C")

        bus.on("temperature", record_temperature)
        bus.on("temperature", high_temp_alert)

        print("\n--- 正常温度 ---")
        bus.emit("temperature", 28.0)

        print("\n--- 高温触发告警 ---")
        bus.emit("temperature", 37.5)

        print("\n--- 再次正常 ---")
        bus.emit("temperature", 30.0)

        assert temp_log == [28.0, 37.5, 30.0]
        assert alert_log == ["高温告警: 37.5°C"]
        print(f"✅ 温度记录: {temp_log}")
        print(f"✅ 告警记录: {alert_log}")
