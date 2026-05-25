"""
外观模式（Facade Pattern）实现

为子系统中的一组接口提供一个统一的高层接口，使得子系统更容易使用。

本文件包含两个示例：
  1. ComputerFacade（计算机启动/关机）：展示外观模式的核心概念
  2. VideoConverterFacade（视频转换）：展示实际场景中的应用

核心思想：
  - 外观类封装了子系统的复杂性，对外提供简化的接口
  - 客户端只与外观类交互，无需了解子系统内部细节
  - 外观不阻止客户端直接访问子系统（与适配器模式的关键区别）
"""

from typing import List


# ═══════════════════════════════════════════════════════════════════════════════
# 示例 1：计算机启动（ComputerFacade）
# ═══════════════════════════════════════════════════════════════════════════════


class CPU:
    """
    子系统类：CPU（中央处理器）

    负责执行指令，是计算机的核心运算单元。
    客户端通常不需要直接操作 CPU 的 freeze/execute 方法。
    """

    def __init__(self):
        self._executing = False

    def freeze(self) -> str:
        """
        冻结 CPU 当前状态，准备接收新指令

        Returns:
            操作日志
        """
        self._executing = False
        return "CPU: 冻结当前状态"

    def execute(self, instruction: str) -> str:
        """
        执行指定指令

        Args:
            instruction: 要执行的指令内容

        Returns:
            操作日志
        """
        self._executing = True
        return f"CPU: 执行指令「{instruction}」"

    def is_executing(self) -> bool:
        """返回 CPU 是否正在执行指令"""
        return self._executing


class Memory:
    """
    子系统类：内存（Memory）

    负责数据加载和存储，是 CPU 与硬盘之间的桥梁。
    客户端不应直接调用 Memory 的 load 方法，而是通过外观类间接使用。
    """

    def __init__(self):
        self._data: List[str] = []

    def load(self, address: str, data: str) -> str:
        """
        将数据加载到指定内存地址

        Args:
            address: 内存地址
            data: 要加载的数据

        Returns:
            操作日志
        """
        self._data.append(data)
        return f"内存: 将「{data}」加载到地址 {address}"

    def clear(self) -> str:
        """
        清空内存数据

        Returns:
            操作日志
        """
        self._data = []
        return "内存: 已清空所有数据"

    @property
    def data(self) -> List[str]:
        """返回当前内存中的数据列表"""
        return list(self._data)


class HardDrive:
    """
    子系统类：硬盘（HardDrive）

    负责数据的持久化读写操作。
    客户端不应直接操作扇区级别的读写，而是通过外观类使用。
    """

    def __init__(self):
        self._sectors: dict = {
            "boot": "引导程序",
            "kernel": "操作系统内核",
        }

    def read(self, sector: str) -> str:
        """
        从指定扇区读取数据

        Args:
            sector: 扇区名称

        Returns:
            操作日志
        """
        data = self._sectors.get(sector, "空数据")
        return f"硬盘: 从扇区「{sector}」读取「{data}」"

    def write(self, sector: str, data: str) -> str:
        """
        向指定扇区写入数据

        Args:
            sector: 扇区名称
            data: 要写入的数据

        Returns:
            操作日志
        """
        self._sectors[sector] = data
        return f"硬盘: 向扇区「{sector}」写入「{data}」"


class ComputerFacade:
    """
    外观类：ComputerFacade

    封装了 CPU、Memory、HardDrive 三个子系统的复杂交互流程，
    对外只暴露 start() 和 shutdown() 两个简洁方法。

    设计要点：
      - 外观持有子系统的引用（组合关系）
      - 在 start() 中编排多个子系统的调用顺序
      - 客户端只需知道「启动」和「关机」两个概念，无需了解内部流程

    使用示例:
        computer = ComputerFacade()
        logs = computer.start()
        # 无需关心 CPU.freeze() → Memory.load() → CPU.execute() 的调用顺序
    """

    def __init__(self):
        """
        初始化计算机外观

        在构造时创建所有子系统实例。
        这样客户端完全不需要知道子系统的存在。
        """
        self._cpu = CPU()
        self._memory = Memory()
        self._hard_drive = HardDrive()
        self._boot_logs: List[str] = []

    def start(self) -> List[str]:
        """
        启动计算机

        按照正确的顺序执行启动流程：
          1. 冻结 CPU
          2. 从硬盘读取引导程序加载到内存
          3. 从硬盘读取内核加载到内存
          4. CPU 执行引导程序
          5. CPU 执行内核

        Returns:
            启动过程的日志列表，每条日志记录一个步骤

        这是外观模式的核心价值：将复杂的多步骤操作简化为一个方法调用
        """
        self._boot_logs = []

        # 步骤 1：冻结 CPU，准备启动流程
        self._boot_logs.append(self._cpu.freeze())

        # 步骤 2-3：从硬盘加载引导程序和内核到内存
        self._boot_logs.append(self._hard_drive.read("boot"))
        self._boot_logs.append(
            self._memory.load("0x0000", "引导程序")
        )
        self._boot_logs.append(self._hard_drive.read("kernel"))
        self._boot_logs.append(
            self._memory.load("0x1000", "操作系统内核")
        )

        # 步骤 4-5：CPU 依次执行引导程序和内核
        self._boot_logs.append(self._cpu.execute("引导程序"))
        self._boot_logs.append(self._cpu.execute("操作系统内核"))

        return self._boot_logs

    def shutdown(self) -> List[str]:
        """
        关闭计算机

        按照正确的顺序执行关机流程：
          1. 终止 CPU 执行
          2. 清空内存数据
          3. 完成关机

        Returns:
            关机过程的日志列表
        """
        logs = []

        # 步骤 1：冻结 CPU，停止所有指令执行
        logs.append(self._cpu.freeze())

        # 步骤 2：清空内存中的临时数据
        logs.append(self._memory.clear())

        # 步骤 3：关机完成
        logs.append("计算机: 关机完成")

        return logs

    @property
    def cpu(self) -> CPU:
        """
        暴露子系统引用（外观模式不封装子系统）

        外观与适配器的关键区别：
          外观不会阻止客户端直接访问子系统。
          如果客户端需要更精细的控制，可以直接获取子系统对象进行操作。
        """
        return self._cpu

    @property
    def memory(self) -> Memory:
        """暴露内存子系统引用"""
        return self._memory

    @property
    def hard_drive(self) -> HardDrive:
        """暴露硬盘子系统引用"""
        return self._hard_drive


# ═══════════════════════════════════════════════════════════════════════════════
# 示例 2：视频转换器（VideoConverterFacade）
# ═══════════════════════════════════════════════════════════════════════════════


class Codec:
    """
    子系统类：编解码器

    负责具体的编码/解码算法。
    实际场景中可能有数十种 Codec 子类（MPEG4Codec、OGGCodec 等），
    外观类负责根据文件格式自动选择合适的编解码器。
    """

    def decode(self, filename: str, fmt: str) -> str:
        """
        解码视频文件

        Args:
            filename: 源文件名
            fmt: 源文件格式

        Returns:
            操作日志
        """
        return f"{self.__class__.__name__}: 解码 {filename}（格式：{fmt}）"

    def encode(self, data: str, fmt: str) -> str:
        """
        编码视频数据

        Args:
            data: 已处理的视频数据
            fmt: 目标格式

        Returns:
            操作日志
        """
        return f"{self.__class__.__name__}: 编码为 {fmt} 格式"


class MPEG4Codec(Codec):
    """MPEG4 编解码器"""
    pass


class OGGCodec(Codec):
    """OGG 编解码器"""
    pass


class BitrateReader:
    """
    子系统类：码率读取器

    负责读取和转换视频的码率。
    这是一个复杂的子系统，包含压缩、解压、帧分析等底层操作。
    外观类封装了这些细节，客户端只需传入文件名和目标码率。
    """

    @staticmethod
    def read(filename: str, codec: Codec) -> str:
        """
        读取视频文件的原始数据

        Args:
            filename: 源文件名
            codec: 使用的编解码器

        Returns:
            操作日志
        """
        return f"BitrateReader: 读取 {filename} 的码率数据（使用 {codec.__class__.__name__}）"

    @staticmethod
    def convert(buffer: str, codec: Codec) -> str:
        """
        转换视频码率

        Args:
            buffer: 原始视频数据标识
            codec: 目标编解码器

        Returns:
            操作日志
        """
        return f"BitrateReader: 转换码率 → 使用 {codec.__class__.__name__}"


class AudioMixer:
    """
    子系统类：音频混合器

    负责视频中音频轨道的提取、修复和重新混入。
    这是一个高度复杂的子系统，外观类将其简化为 fix() 方法。
    """

    @staticmethod
    def fix(filename: str) -> str:
        """
        修复和优化音频轨道

        Args:
            filename: 视频文件名

        Returns:
            操作日志
        """
        return f"AudioMixer: 修复 {filename} 的音频轨道"


class VideoConverterFacade:
    """
    外观类：VideoConverterFacade

    封装了视频格式转换的全部复杂性：
      - Codec 选择（MPEG4 / OGG）
      - BitrateReader 读取和转换
      - AudioMixer 音频修复

    对外只暴露一个 convert() 方法。

    这正是外观模式的典型现实应用：一个视频转换库可能有几十个类，
    但用户只需要 VideoConverter.convert("video.ogg", "mp4") 就完成所有操作。

    使用示例:
        converter = VideoConverterFacade()
        result = converter.convert("my_video.ogg", "mp4")
        # 无需了解 Codec、BitrateReader、AudioMixer 的存在
    """

    def __init__(self):
        """初始化转换器所需的子系统组件"""
        self._mpeg4_codec = MPEG4Codec()
        self._ogg_codec = OGGCodec()
        self._bitrate_reader = BitrateReader()
        self._audio_mixer = AudioMixer()

    def convert(self, filename: str, target_format: str) -> List[str]:
        """
        转换视频格式（外观模式的简化接口）

        内部自动完成：
          1. 根据源文件扩展名选择合适的编解码器
          2. 解码源文件
          3. 读取码率数据
          4. 转换为目标码率
          5. 编码为目标格式
          6. 修复音频轨道

        Args:
            filename: 源视频文件名
            target_format: 目标格式（如 'mp4', 'avi'）

        Returns:
            转换过程中每个步骤的日志列表
        """
        logs: List[str] = []

        # 步骤 1：根据文件扩展名推断源格式，选择源编解码器
        source_ext = filename.split(".")[-1] if "." in filename else "unknown"
        if source_ext == "ogg":
            source_codec = self._ogg_codec
        else:
            source_codec = self._mpeg4_codec

        # 步骤 2：解码源文件
        logs.append(source_codec.decode(filename, source_ext))

        # 步骤 3：读取原始码率数据
        logs.append(self._bitrate_reader.read(filename, source_codec))

        # 步骤 4：确定目标编解码器，转换码率
        if target_format == "ogg":
            dest_codec: Codec = self._ogg_codec
        else:
            dest_codec: Codec = self._mpeg4_codec
        logs.append(self._bitrate_reader.convert("缓冲区数据", dest_codec))

        # 步骤 5：编码为目标格式
        logs.append(dest_codec.encode("转换后的数据", target_format))

        # 步骤 6：修复音频轨道
        logs.append(self._audio_mixer.fix(filename))

        # 步骤 7：完成
        output_name = filename.rsplit(".", 1)[0] + "." + target_format
        logs.append(f"VideoConverter: 转换完成 → {output_name}")

        return logs


# ═══════════════════════════════════════════════════════════════════════════════
# 演示代码：对比使用外观模式和不使用外观模式的差异
# ═══════════════════════════════════════════════════════════════════════════════


def demo_without_facade() -> List[str]:
    """
    不使用外观模式：客户端直接操作所有子系统

    问题：
      - 客户端需要了解 CPU、Memory、HardDrive 的所有接口
      - 客户端需要知道正确的调用顺序
      - 如果子系统接口变更，客户端代码也需要修改
      - 同样的启动逻辑如果需要在多处使用，会导致大量重复代码
    """
    cpu = CPU()
    memory = Memory()
    hd = HardDrive()

    logs: List[str] = []
    logs.append(cpu.freeze())
    logs.append(hd.read("boot"))
    logs.append(memory.load("0x0000", "引导程序"))
    logs.append(hd.read("kernel"))
    logs.append(memory.load("0x1000", "操作系统内核"))
    logs.append(cpu.execute("引导程序"))
    logs.append(cpu.execute("操作系统内核"))
    return logs


def demo_with_facade() -> List[str]:
    """
    使用外观模式：客户端只与 ComputerFacade 交互

    优点：
      - 客户端只需知道 start() 一个方法
      - 调用顺序由外观类统一管理
      - 子系统变更时只需修改外观类，客户端代码不受影响
      - 复用简单：多处启动只需一行 computer.start()
    """
    computer = ComputerFacade()
    return computer.start()


if __name__ == "__main__":
    print("=" * 60)
    print("外观模式演示 —— ComputerFacade")
    print("=" * 60)

    computer = ComputerFacade()
    print("\n▶ 启动计算机：")
    for log in computer.start():
        print(f"  {log}")

    print("\n▶ 关机：")
    for log in computer.shutdown():
        print(f"  {log}")

    print("\n" + "=" * 60)
    print("外观模式演示 —— VideoConverterFacade")
    print("=" * 60)

    converter = VideoConverterFacade()
    print("\n▶ 转换视频（ogg → mp4）：")
    for log in converter.convert("my_video.ogg", "mp4"):
        print(f"  {log}")

    print("\n▶ 对比：不使用外观模式（直接操作子系统）vs 使用外观模式")
    print(f"  无外观：{len(demo_without_facade())} 行子系统交互代码")
    print(f"  有外观：computer.start() 一行搞定")
