"""
备忘录模式 (Memento Pattern) 实现

在不破坏封装性的前提下，捕获一个对象的内部状态，
并在该对象之外保存这个状态，以便之后可以将对象恢复到原先保存的状态。

结构: Originator → Memento → Caretaker
"""

from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Optional


# ═══════════════════════════════════════════════════════════════════════════════
# Memento（备忘录）—— 不可变的状态快照，存储 Originator 的内部状态
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass(frozen=True)
class TextEditorMemento:
    """文本编辑器状态快照 —— 不可变（frozen dataclass）

    备忘录模式的核心约束：
    - Memento 对象一旦创建就不可修改，保证状态快照的完整性
    - 只有 Originator 可以访问 Memento 的内部数据（宽接口）
    - Caretaker 只能持有 Memento，不能查看/修改其内容（窄接口）

    使用 frozen=True 的 dataclass 在 Python 中自然实现不可变性。
    """

    content: str
    cursor_position: int

    def __repr__(self) -> str:
        preview = self.content[:30] + "..." if len(self.content) > 30 else self.content
        return (
            f"TextEditorMemento(content='{preview}', cursor_position={self.cursor_position})"
        )


# ═══════════════════════════════════════════════════════════════════════════════
# Originator（发起人）—— 需要保存/恢复状态的对象
# ═══════════════════════════════════════════════════════════════════════════════

class TextEditor:
    """文本编辑器 —— Originator（发起人）

    职责：
    1. 维护当前状态（content, cursor_position）
    2. 创建包含当前状态快照的 Memento（save）
    3. 从 Memento 中恢复状态（restore）

    宽接口 vs 窄接口：
    - Originator 拥有宽接口：可以读写 Memento 中的所有字段
    - Caretaker（History）只拥有窄接口：只能持有 Memento 对象，无法访问其内部数据
      在 Python 中，虽然技术上 Caretaker 可以访问，但这是约定而非语言强制
    """

    def __init__(self, content: str = "", cursor_position: int = 0):
        self._content = content
        self._cursor_position = cursor_position

    # ── 状态修改方法 ──────────────────────────────────────────────────────────

    def type_text(self, text: str):
        """在光标位置插入文本"""
        pos = self._cursor_position
        self._content = self._content[:pos] + text + self._content[pos:]
        self._cursor_position = pos + len(text)
        print(f"  ✏️  输入: '{text}' → 内容: '{self._content}'")

    def delete_text(self, count: int = 1):
        """删除光标前的字符"""
        pos = self._cursor_position
        if pos > 0 and count > 0:
            start = max(0, pos - count)
            deleted = self._content[start:pos]
            self._content = self._content[:start] + self._content[pos:]
            self._cursor_position = start
            print(f"  ⌫ 删除: '{deleted}' → 内容: '{self._content}'")

    def move_cursor(self, position: int):
        """移动光标到指定位置"""
        self._cursor_position = max(0, min(position, len(self._content)))
        print(f"  ↕ 光标移至: {self._cursor_position}")

    # ── 备忘录相关方法 ────────────────────────────────────────────────────────

    def save(self) -> TextEditorMemento:
        """创建当前状态的快照（Memento）

        Originator 创建 Memento 并设置其状态 —— 这是宽接口的使用。
        返回的 Memento 对象是不可变的，后续修改 Originator 不会影响已保存的快照。
        """
        memento = TextEditorMemento(
            content=self._content,
            cursor_position=self._cursor_position,
        )
        print(f"  💾 保存状态: {memento}")
        return memento

    def restore(self, memento: TextEditorMemento):
        """从 Memento 恢复状态

        Originator 读取 Memento 的内部数据并恢复到自身状态 —— 宽接口的使用。
        恢复后 Originator 的状态与创建 Memento 时完全一致。
        """
        self._content = memento.content
        self._cursor_position = memento.cursor_position
        print(f"  ↩️  恢复状态: {memento}")

    # ── 属性访问 ──────────────────────────────────────────────────────────────

    @property
    def content(self) -> str:
        return self._content

    @property
    def cursor_position(self) -> int:
        return self._cursor_position

    def __str__(self) -> str:
        preview = self._content if self._content else "(空)"
        return f"TextEditor(content='{preview}', cursor={self._cursor_position})"


# ═══════════════════════════════════════════════════════════════════════════════
# Caretaker（管理者）—— 负责保存和管理 Memento，但不操作其内容
# ═══════════════════════════════════════════════════════════════════════════════

class History:
    """历史记录 —— Caretaker（管理者）

    职责：
    1. 持有 Memento 对象的栈（undo_stack），仅负责存储
    2. 不查看、不修改 Memento 的内容（窄接口约定）
    3. 提供 undo/redo 操作

    双栈设计：
    - undo_stack：保存已执行操作的历史快照，支持撤销
    - redo_stack：保存已撤销的快照，支持重做

    历史限制：
    - 可设置 max_history 限制栈深度，避免内存无限增长
    - 当栈满时，最旧的快照会被丢弃
    """

    def __init__(self, max_history: int = 50):
        self._undo_stack: list[TextEditorMemento] = []
        self._redo_stack: list[TextEditorMemento] = []
        self._max_history = max_history

    def push(self, memento: TextEditorMemento):
        """保存一个状态快照到撤销栈

        每次 push 都会清空 redo_stack，因为新操作使旧的重做路径失效。
        这是编辑器的标准行为：如果你撤销后做了新编辑，之前被撤销的状态就不可恢复了。
        """
        self._redo_stack.clear()
        self._undo_stack.append(memento)
        # 栈深度限制：超出时丢弃最旧的快照
        if len(self._undo_stack) > self._max_history:
            discarded = self._undo_stack.pop(0)
            print(f"  🗑️  历史栈已满，丢弃最旧快照: {discarded}")

    def undo(self, editor: TextEditor) -> bool:
        """撤销：恢复到上一个保存的状态

        流程：
        1. 从 undo_stack 弹出栈顶（当前状态）
        2. 将当前状态保存到 redo_stack（以便后续重做）
        3. 取出 undo_stack 的新栈顶作为上一个状态
        4. 调用 editor.restore() 恢复到该状态

        Args:
            editor: 需要恢复状态的 Originator 对象

        Returns:
            bool: 是否成功撤销（栈中至少有一个历史状态）
        """
        if len(self._undo_stack) <= 1:
            print("  ⚠️ 没有可撤销的操作")
            return False

        # 弹出当前状态并推入重做栈
        current = self._undo_stack.pop()
        self._redo_stack.append(current)

        # 获取上一个状态并恢复
        previous = self._undo_stack[-1]
        editor.restore(previous)
        print(f"  ↩️  撤销完成，undo 栈深度: {len(self._undo_stack)}")
        return True

    def redo(self, editor: TextEditor) -> bool:
        """重做：恢复到最近撤销的状态

        流程：
        1. 从 redo_stack 弹出栈顶
        2. 保存当前编辑器状态到 undo_stack
        3. 调用 editor.restore() 恢复到弹出的状态

        Args:
            editor: 需要恢复状态的 Originator 对象

        Returns:
            bool: 是否成功重做
        """
        if not self._redo_stack:
            print("  ⚠️ 没有可重做的操作")
            return False

        # 弹出重做栈中的状态
        target = self._redo_stack.pop()
        self._undo_stack.append(target)
        editor.restore(target)
        print(f"  ↪ 重做完成，redo 栈深度: {len(self._redo_stack)}")
        return True

    @property
    def undo_depth(self) -> int:
        """撤销栈中可用于撤销的状态数（不含当前状态）"""
        return max(0, len(self._undo_stack) - 1)

    @property
    def redo_depth(self) -> int:
        """重做栈深度"""
        return len(self._redo_stack)

    @property
    def max_history(self) -> int:
        return self._max_history

    def clear(self):
        """清空所有历史记录"""
        self._undo_stack.clear()
        self._redo_stack.clear()
        print("  🧹 历史记录已清空")

    def __str__(self) -> str:
        return (
            f"History(undo={len(self._undo_stack)} 条, "
            f"redo={len(self._redo_stack)} 条, "
            f"max={self._max_history})"
        )


# ═══════════════════════════════════════════════════════════════════════════════
# Pythonic 方式：使用 copy / deepcopy 实现简易备忘录
# ═══════════════════════════════════════════════════════════════════════════════

class SimpleMementoEditor:
    """使用 copy 模块实现简易备忘录 —— Pythonic 替代方案

    当 Originator 状态比较简单（基本类型或浅层结构）时，
    可以直接使用 Python 的 copy 模块保存和恢复状态，
    无需定义专门的 Memento 类。

    适用条件：
    - 状态属性都是不可变类型（str, int, tuple 等）→ 使用 copy.copy 即可
    - 状态包含可变嵌套对象（list, dict 等）→ 需要使用 copy.deepcopy
    - 不需要跨进程/跨网络传输快照

    这种方法虽然简单，但牺牲了：
    1. 显式的宽接口/窄接口分离
    2. Memento 的不可变性保证
    3. 对快照内容的精确控制（Originator 可以选择性保存状态）
    """

    def __init__(self, content: str = "", cursor_position: int = 0):
        self.content = content
        self.cursor_position = cursor_position

    def save(self) -> dict:
        """使用浅拷贝创建状态快照

        对于 str 和 int 类型的状态，浅拷贝就足够了。
        返回 dict 作为轻量级快照载体。
        """
        return copy.copy(self.__dict__)

    def restore(self, snapshot: dict):
        """从快照字典恢复状态"""
        self.__dict__.update(snapshot)

    def deep_save(self) -> dict:
        """使用深拷贝创建状态快照

        当状态包含嵌套可变对象时使用，确保完全隔离。
        """
        return copy.deepcopy(self.__dict__)

    def type_text(self, text: str):
        pos = self.cursor_position
        self.content = self.content[:pos] + text + self.content[pos:]
        self.cursor_position = pos + len(text)

    def __str__(self) -> str:
        return f"SimpleMementoEditor(content='{self.content}', cursor={self.cursor_position})"


# ═══════════════════════════════════════════════════════════════════════════════
# 演示入口
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # ── 1. 基本备忘录模式演示 ──
    print("=" * 60)
    print("1. 基本备忘录模式 —— 保存与恢复")
    print("=" * 60)

    editor = TextEditor()
    history = History(max_history=10)

    # 初始状态保存
    history.push(editor.save())

    editor.type_text("Hello")
    history.push(editor.save())

    editor.type_text(" World")
    history.push(editor.save())

    editor.move_cursor(0)
    editor.type_text("Hi, ")
    history.push(editor.save())

    print(f"\n当前状态: {editor}")

    # ── 2. 撤销演示 ──
    print("\n" + "=" * 60)
    print("2. 撤销 (Undo) 演示")
    print("=" * 60)

    history.undo(editor)  # 撤销 "Hi, " 输入
    print(f"撤销 1 次后: {editor}")

    history.undo(editor)  # 撤销光标移动（回到 "Hello World"）
    print(f"撤销 2 次后: {editor}")

    history.undo(editor)  # 撤销 " World" 输入
    print(f"撤销 3 次后: {editor}")

    # ── 3. 重做演示 ──
    print("\n" + "=" * 60)
    print("3. 重做 (Redo) 演示")
    print("=" * 60)

    history.redo(editor)  # 恢复 " World"
    print(f"重做 1 次后: {editor}")

    history.redo(editor)  # 恢复光标移动（回到 "Hello World"）
    print(f"重做 2 次后: {editor}")

    history.redo(editor)  # 恢复 "Hi, " 输入
    print(f"重做 3 次后: {editor}")

    history.redo(editor)  # 无更多可重做的状态
    print(f"重做 4 次后: {editor}")

    # ── 4. 新操作清空重做栈演示 ──
    print("\n" + "=" * 60)
    print("4. 撤销后新操作清空重做栈")
    print("=" * 60)

    history.undo(editor)  # 撤销一次
    print(f"撤销后: {editor}")
    print(f"重做栈深度: {history.redo_depth}")

    # 执行新操作 → 重做栈被清空
    editor.type_text("Goodbye")
    history.push(editor.save())
    print(f"执行新操作后: {editor}")
    print(f"重做栈深度: {history.redo_depth}")

    history.redo(editor)  # 无重做 → 旧的重做路径已失效

    # ── 5. Pythonic 方式演示 ──
    print("\n" + "=" * 60)
    print("5. Pythonic 方式 —— copy.copy 实现简易备忘录")
    print("=" * 60)

    simple_editor = SimpleMementoEditor()
    simple_editor.type_text("Python")

    snapshot = simple_editor.save()
    print(f"保存快照: {snapshot}")

    simple_editor.type_text(" Memento")
    print(f"修改后: {simple_editor}")

    simple_editor.restore(snapshot)
    print(f"恢复后: {simple_editor}")

    # ── 6. 状态总结 ──
    print("\n" + "=" * 60)
    print("6. 最终状态")
    print("=" * 60)
    print(f"  Editor: {editor}")
    print(f"  {history}")
    print("\n✅ 备忘录模式演示完成")
