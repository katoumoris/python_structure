"""
外观模式（Facade Pattern）单元测试

测试覆盖：
  1. ComputerFacade.start() 启动顺序正确
  2. ComputerFacade.shutdown() 清理流程正确
  3. 外观简化复杂子系统交互（对比直接操作子系统）
  4. VideoConverterFacade.convert() 单次调用完成多步骤
  5. 外观模式 vs 无外观模式的代码复杂度对比
  6. 外观不封装子系统：允许直接访问子系统
"""

import pytest
from structural.facade.facade import (
    CPU,
    Memory,
    HardDrive,
    ComputerFacade,
    Codec,
    MPEG4Codec,
    OGGCodec,
    BitrateReader,
    AudioMixer,
    VideoConverterFacade,
    demo_without_facade,
    demo_with_facade,
)


class TestCPU:
    """测试子系统类 CPU"""

    def test_freeze(self):
        """测试 CPU 冻结"""
        cpu = CPU()
        result = cpu.freeze()
        assert "CPU" in result
        assert "冻结" in result
        assert not cpu.is_executing()

    def test_execute(self):
        """测试 CPU 执行指令"""
        cpu = CPU()
        result = cpu.execute("引导程序")
        assert "CPU" in result
        assert "引导程序" in result
        assert cpu.is_executing()


class TestMemory:
    """测试子系统类 Memory"""

    def test_load(self):
        """测试内存加载数据"""
        mem = Memory()
        result = mem.load("0x0000", "引导程序")
        assert "内存" in result
        assert "0x0000" in result
        assert "引导程序" in result
        assert len(mem.data) == 1

    def test_clear(self):
        """测试内存清空"""
        mem = Memory()
        mem.load("0x0000", "引导程序")
        result = mem.clear()
        assert "清空" in result
        assert len(mem.data) == 0


class TestHardDrive:
    """测试子系统类 HardDrive"""

    def test_read_existing_sector(self):
        """测试读取存在的扇区"""
        hd = HardDrive()
        result = hd.read("boot")
        assert "硬盘" in result
        assert "引导程序" in result

    def test_write(self):
        """测试写入扇区"""
        hd = HardDrive()
        result = hd.write("config", "配置文件")
        assert "硬盘" in result
        assert "config" in result
        assert "配置文件" in result


class TestComputerFacade:
    """测试 ComputerFacade 外观类"""

    def test_start_returns_correct_log_count(self):
        """
        测试 ComputerFacade.start() 返回正确的步骤日志数量

        启动应该包含 7 个步骤：
          1. CPU freeze
          2. HardDrive read boot
          3. Memory load boot
          4. HardDrive read kernel
          5. Memory load kernel
          6. CPU execute boot
          7. CPU execute kernel
        """
        computer = ComputerFacade()
        logs = computer.start()
        assert len(logs) == 7

    def test_start_first_step_is_cpu_freeze(self):
        """
        测试启动流程第一步是冻结 CPU

        启动顺序至关重要：必须先冻结 CPU 才能进行后续操作
        """
        computer = ComputerFacade()
        logs = computer.start()
        assert "CPU" in logs[0]
        assert "冻结" in logs[0]

    def test_start_includes_memory_load(self):
        """
        测试启动流程包含内存加载步骤

        引导程序和内核必须先加载到内存，CPU 才能执行
        """
        computer = ComputerFacade()
        logs = computer.start()
        memory_logs = [log for log in logs if "内存" in log]
        assert len(memory_logs) == 2
        assert "引导程序" in memory_logs[0]
        assert "操作系统内核" in memory_logs[1]

    def test_start_includes_hard_drive_read(self):
        """
        测试启动流程包含硬盘读取步骤

        需要从硬盘 boot 和 kernel 扇区读取数据
        """
        computer = ComputerFacade()
        logs = computer.start()
        hd_logs = [log for log in logs if "硬盘" in log]
        assert len(hd_logs) == 2
        assert "boot" in hd_logs[0]
        assert "kernel" in hd_logs[1]

    def test_start_includes_cpu_execution(self):
        """
        测试启动流程包含 CPU 执行步骤

        加载完成后 CPU 需要执行引导程序和内核
        """
        computer = ComputerFacade()
        logs = computer.start()
        execute_logs = [log for log in logs if "执行" in log]
        assert len(execute_logs) == 2
        assert "引导程序" in execute_logs[0]
        assert "操作系统内核" in execute_logs[1]

    def test_start_call_order_is_correct(self):
        """
        测试启动流程的先后顺序正确

        正确顺序：
          freeze → read(boot) → load(boot) → read(kernel) → load(kernel) → execute(boot) → execute(kernel)
        """
        computer = ComputerFacade()
        logs = computer.start()

        # 验证关键顺序约束
        freeze_idx = next(i for i, log in enumerate(logs) if "冻结" in log)
        first_mem_idx = next(i for i, log in enumerate(logs) if "内存" in log)
        first_exec_idx = next(i for i, log in enumerate(logs) if "执行" in log)

        assert freeze_idx < first_mem_idx, "冻结必须在内存加载之前"
        assert first_mem_idx < first_exec_idx, "内存加载必须在执行之前"

    def test_shutdown_cleans_up(self):
        """
        测试关机流程正确清理资源

        关机流程应包含：
          1. 冻结 CPU
          2. 清空内存
          3. 关机完成
        """
        computer = ComputerFacade()
        logs = computer.shutdown()
        assert len(logs) == 3
        assert "CPU" in logs[0]
        assert "清空" in logs[1]
        assert "关机完成" in logs[2]

    def test_facade_exposes_subsystems(self):
        """
        测试外观类允许直接访问子系统

        这是外观模式与适配器模式的关键区别：
        外观不封装/隐藏子系统，客户端可以绕过外观直接操作子系统
        """
        computer = ComputerFacade()

        assert isinstance(computer.cpu, CPU)
        assert isinstance(computer.memory, Memory)
        assert isinstance(computer.hard_drive, HardDrive)

        # 可以直接调用子系统方法而不会报错
        result = computer.cpu.execute("自定义指令")
        assert "自定义指令" in result

    def test_state_is_reset_between_starts(self):
        """
        测试每次 start() 调用状态是独立的

        连续两次启动应返回相同数量和顺序的日志
        """
        computer = ComputerFacade()
        logs1 = computer.start()
        logs2 = computer.start()
        assert len(logs1) == len(logs2)
        assert logs1 == logs2

    def test_start_after_shutdown_works(self):
        """
        测试关机后可以再次正常启动

        启动 → 关机 → 启动 的完整生命周期应该正常工作
        """
        computer = ComputerFacade()
        computer.start()
        computer.shutdown()
        logs = computer.start()
        assert len(logs) == 7
        assert "冻结" in logs[0]


class TestFacadeSimplification:
    """
    测试外观模式相对于直接操作子系统的简化效果

    这个测试类专门对比「有外观」和「无外观」两种方式，
    展示外观模式如何降低客户端的认知负担和代码量。
    """

    def test_without_facade_requires_manual_coordination(self):
        """
        测试：不使用外观模式时，客户端必须手动协调子系统

        这是反模式演示：客户端需要了解每个子系统的接口和调用顺序。
        任何调用顺序错误或遗漏都会导致启动失败。
        """
        logs = demo_without_facade()
        assert len(logs) == 7

        # 无外观时，客户端代码必须做到：
        # 1. 知道 CPU、Memory、HardDrive 三个类的存在
        # 2. 知道每个类的方法签名
        # 3. 知道正确的调用顺序（先 freeze 再 read 再 load 再 execute）
        # 4. 知道 boot 和 kernel 扇区名称
        assert "CPU" in logs[0]
        assert "硬盘" in logs[1]
        assert "内存" in logs[2]

    def test_with_facade_is_one_method_call(self):
        """
        测试：使用外观模式时，客户端只需调用一个方法

        所有子系统的协调逻辑被封装在 ComputerFacade 内部，
        客户端只需调用 start() 即可获得正确的结果。
        """
        logs = demo_with_facade()
        assert len(logs) == 7

        # 对比：demo_with_facade() 的实现内部只有两行代码
        #   computer = ComputerFacade()
        #   return computer.start()
        assert "CPU" in logs[0]
        assert "硬盘" in logs[1]

    def test_facade_vs_no_facade_results_are_equivalent(self):
        """
        测试：使用外观和不使用外观产生相同结果

        无论客户端是自己协调子系统还是通过外观调用，
        最终执行的启动流程应该完全相同。
        """
        without = demo_without_facade()
        with_f = demo_with_facade()

        # 两种方式应产生相同数量的步骤日志
        assert len(without) == len(with_f)

        # 每个步骤的类型应该对应一致
        # 步骤 0: CPU freeze
        assert "CPU" in without[0] and "CPU" in with_f[0]
        # 步骤 1: HardDrive read
        assert "硬盘" in without[1] and "硬盘" in with_f[1]
        # 步骤 6: CPU execute kernel
        assert "执行" in without[6] and "执行" in with_f[6]


class TestVideoConverterFacade:
    """测试 VideoConverterFacade 外观类"""

    def test_convert_ogg_to_mp4(self):
        """
        测试 OGG 格式视频转换为 MP4

        这是外观模式的核心价值：
        客户端只需一行 convert() 调用，无需了解内部复杂的子系统交互
        """
        converter = VideoConverterFacade()
        logs = converter.convert("my_video.ogg", "mp4")

        assert len(logs) == 6

        # 验证使用了 OGGCodec 作为源解码器
        assert "OGGCodec" in logs[0]
        assert "解码" in logs[0]

        # 验证码率读取
        assert "BitrateReader" in logs[1]
        assert "读取" in logs[1]

        # 验证码率转换使用目标编解码器
        assert "BitrateReader" in logs[2]
        assert "转换" in logs[2]

        # 验证编码为 MPEG4 格式
        assert "MPEG4Codec" in logs[3]
        assert "编码" in logs[3]

        # 验证音频修复
        assert "AudioMixer" in logs[4]

        # 验证最终输出文件名
        assert "my_video.mp4" in logs[5]

    def test_convert_mp4_to_ogg(self):
        """
        测试 MP4 格式视频转换为 OGG

        验证外观类能根据目标格式自动选择正确的编解码器
        """
        converter = VideoConverterFacade()
        logs = converter.convert("video.mp4", "ogg")

        assert len(logs) == 6

        # 源文件是 mp4，应使用 MPEG4Codec 解码
        assert "MPEG4Codec" in logs[0]

        # 目标格式是 ogg，应使用 OGGCodec 编码
        assert "OGGCodec" in logs[3]

        # 输出文件应为 .ogg
        assert "video.ogg" in logs[5]

    def test_convert_includes_all_required_steps(self):
        """
        测试转换流程包含所有必要步骤

        完整的转换流程：解码 → 读取码率 → 转换码率 → 编码 → 修复音频 → 完成
        """
        converter = VideoConverterFacade()
        logs = converter.convert("test.mp4", "avi")

        steps_keywords = ["解码", "读取", "转换", "编码", "AudioMixer", "完成"]
        for keyword in steps_keywords:
            found = any(keyword in log for log in logs)
            assert found, f"缺少步骤关键词：{keyword}"

    def test_converter_state_is_independent(self):
        """
        测试每次 convert() 调用状态独立

        连续转换两个不同格式的文件不应相互影响
        """
        converter = VideoConverterFacade()

        # 先转换一个 OGG 文件到 MP4
        logs1 = converter.convert("a.ogg", "mp4")
        # 再转换一个 MP4 文件到 OGG
        logs2 = converter.convert("b.mp4", "ogg")

        # 第一个转换应使用 OGGCodec 解码
        assert "OGGCodec" in logs1[0]
        # 第二个转换应使用 MPEG4Codec 解码
        assert "MPEG4Codec" in logs2[0]

    def test_convert_without_extension(self):
        """
        测试无扩展名文件的转换

        当文件名没有扩展名时，外观类应能优雅降级
        """
        converter = VideoConverterFacade()
        logs = converter.convert("unknown_file", "mp4")

        assert len(logs) == 6
        assert "unknown_file.mp4" in logs[-1]


class TestSubsystemIndependence:
    """
    测试外观模式不封装子系统的特性

    外观不阻止客户端直接使用子系统类。
    这是外观模式与适配器/代理等模式的核心区别。
    """

    def test_can_use_cpu_directly(self):
        """
        测试客户端可以绕过外观直接使用 CPU

        当客户端需要精细控制时（如执行特定指令），
        可以直接操作子系统而不通过外观
        """
        cpu = CPU()
        cpu.freeze()
        result = cpu.execute("自定义指令")
        assert "自定义指令" in result
        assert cpu.is_executing()

    def test_can_use_memory_directly(self):
        """
        测试客户端可以绕过外观直接使用 Memory

        外观提供了便捷的 start/shutdown 接口，
        但不阻止客户端直接操作内存进行特殊场景的数据处理
        """
        memory = Memory()
        memory.load("0xFFFF", "特殊数据")
        assert len(memory.data) == 1
        assert "特殊数据" in memory.data

    def test_can_use_hard_drive_directly(self):
        """
        测试客户端可以绕过外观直接使用 HardDrive

        例如，在需要直接读写特定扇区进行数据恢复时，
        客户端可以直接调用 HardDrive 的方法
        """
        hd = HardDrive()
        hd.write("custom", "自定义数据")
        result = hd.read("custom")
        assert "自定义数据" in result

    def test_subsystem_instances_accessible_through_facade(self):
        """
        测试通过外观类获取的子系统实例可以独立使用

        外观的 cpu/memory/hard_drive 属性返回真实子系统对象，
        客户端可以获取后直接操作
        """
        computer = ComputerFacade()
        computer.start()

        # 通过外观获取 CPU 实例后直接调用
        cpu = computer.cpu
        assert cpu.is_executing()

        # 通过外观获取内存实例查看加载的数据
        memory = computer.memory
        assert len(memory.data) == 2
        assert "引导程序" in memory.data
        assert "操作系统内核" in memory.data


class TestCrossModuleInteractions:
    """
    测试跨模块的交互场景
    """

    def test_full_lifecycle(self):
        """
        测试完整的计算机生命周期

        启动 → 使用子系统 → 关机的完整流程
        """
        computer = ComputerFacade()
        start_logs = computer.start()
        assert len(start_logs) == 7

        # 运行时可以直接访问子系统进行特殊操作
        computer.hard_drive.write("log", "系统日志")
        assert "系统日志" in computer.hard_drive.read("log")

        shutdown_logs = computer.shutdown()
        assert len(shutdown_logs) == 3

    def test_subclass_codec(self):
        """
        测试编解码器子类的多态行为

        外观模式常常与工厂模式或多态配合使用
        """
        mpeg4 = MPEG4Codec()
        ogg = OGGCodec()

        # 不同的编解码器产生不同的日志
        mpeg4_log = mpeg4.decode("video.mp4", "mp4")
        ogg_log = ogg.decode("video.ogg", "ogg")

        assert "MPEG4Codec" in mpeg4_log
        assert "OGGCodec" in ogg_log

        # 但接口一致（多态）
        assert "解码" in mpeg4_log
        assert "解码" in ogg_log

    def test_bitrate_reader_with_different_codecs(self):
        """
        测试 BitrateReader 与不同 Codec 配合工作

        外观类负责选择合适的 Codec 传给 BitrateReader
        """
        mpeg4 = MPEG4Codec()
        ogg = OGGCodec()

        result1 = BitrateReader.read("video.mp4", mpeg4)
        result2 = BitrateReader.read("video.ogg", ogg)

        assert "MPEG4Codec" in result1
        assert "OGGCodec" in result2
