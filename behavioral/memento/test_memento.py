"""
备忘录模式 (Memento Pattern) 测试文件

测试覆盖：
1. TextEditor 的保存和恢复
2. History 多步骤撤销
3. 撤销后重做
4. Memento 不可变性
5. 历史记录上限
6. Pythonic copy 方式
"""

import pytest
from behavioral.memento.memento import (
    TextEditorMemento,
    TextEditor,
    History,
    SimpleMementoEditor,
)


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 TextEditorMemento（备忘录）
# ═══════════════════════════════════════════════════════════════════════════════

class TestTextEditorMemento:
    """测试 Memento 的创建与不可变性"""

    def test_create_memento(self):
        """创建 Memento 时应正确保存状态"""
        memento = TextEditorMemento(content="Hello", cursor_position=5)
        assert memento.content == "Hello"
        assert memento.cursor_position == 5

    def test_memento_is_immutable(self):
        """Memento 是不可变的（frozen dataclass），修改属性应抛出异常"""
        memento = TextEditorMemento(content="Hello", cursor_position=5)

        with pytest.raises(Exception):
            memento.content = "World"

        with pytest.raises(Exception):
            memento.cursor_position = 10

    def test_memento_equality(self):
        """相同状态的 Memento 应该相等"""
        m1 = TextEditorMemento(content="Hello", cursor_position=5)
        m2 = TextEditorMemento(content="Hello", cursor_position=5)
        m3 = TextEditorMemento(content="World", cursor_position=5)
        assert m1 == m2
        assert m1 != m3

    def test_memento_repr(self):
        """Memento 的字符串表示应包含关键信息"""
        m = TextEditorMemento(content="Hello, World! This is a very long text", cursor_position=42)
        rep = repr(m)
        assert "cursor_position=42" in rep

    def test_original_content_not_affected_by_editor_change(self):
        """Editor 修改状态后，之前保存的 Memento 不应受影响（不可变性验证）"""
        editor = TextEditor("initial", 7)
        memento = editor.save()

        assert memento.content == "initial"
        assert memento.cursor_position == 7

        # 修改编辑器状态
        editor.type_text(" modified")

        # Memento 内容不变
        assert memento.content == "initial"
        assert memento.cursor_position == 7


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 TextEditor（发起人 / Originator）
# ═══════════════════════════════════════════════════════════════════════════════

class TestTextEditor:
    """测试 TextEditor 的基本操作和备忘录方法"""

    def test_initial_state(self):
        """初始编辑器应为空内容和光标位置 0"""
        editor = TextEditor()
        assert editor.content == ""
        assert editor.cursor_position == 0

    def test_type_text(self):
        """输入文本后内容和光标应更新"""
        editor = TextEditor()
        editor.type_text("Hello")
        assert editor.content == "Hello"
        assert editor.cursor_position == 5

    def test_type_text_append(self):
        """追加输入文本"""
        editor = TextEditor("Hello", 5)
        editor.type_text(" World")
        assert editor.content == "Hello World"
        assert editor.cursor_position == 11

    def test_type_text_at_cursor(self):
        """在光标位置插入文本（非末尾）"""
        editor = TextEditor("HelloWorld", 5)
        editor.type_text(" ")
        assert editor.content == "Hello World"
        assert editor.cursor_position == 6

    def test_delete_text(self):
        """删除光标前的字符"""
        editor = TextEditor("Hello World", 6)
        editor.delete_text(1)
        assert editor.content == "HelloWorld"
        assert editor.cursor_position == 5

    def test_delete_text_more_than_available(self):
        """删除数量超过光标前字符时只删除可删除的部分"""
        editor = TextEditor("Hi", 1)
        editor.delete_text(5)
        assert editor.content == "i"
        assert editor.cursor_position == 0

    def test_move_cursor(self):
        """移动光标到合法位置"""
        editor = TextEditor("Hello", 3)
        editor.move_cursor(0)
        assert editor.cursor_position == 0
        editor.move_cursor(5)
        assert editor.cursor_position == 5

    def test_move_cursor_clamped(self):
        """光标移动到越界位置时被限制在合法范围"""
        editor = TextEditor("Test")
        editor.move_cursor(100)
        assert editor.cursor_position == 4
        editor.move_cursor(-5)
        assert editor.cursor_position == 0

    def test_save_and_restore(self):
        """保存状态后修改，再恢复到保存时的状态"""
        editor = TextEditor("Hello", 5)
        memento = editor.save()

        editor.type_text(" World")
        assert editor.content == "Hello World"
        assert editor.cursor_position == 11

        editor.restore(memento)
        assert editor.content == "Hello"
        assert editor.cursor_position == 5

    def test_save_multiple_times(self):
        """多次保存和恢复应正确追踪各自的状态"""
        editor = TextEditor("A", 1)
        m1 = editor.save()

        editor.type_text("B")
        m2 = editor.save()

        editor.type_text("C")
        assert editor.content == "ABC"

        editor.restore(m2)
        assert editor.content == "AB"

        editor.restore(m1)
        assert editor.content == "A"

    def test_str_representation(self):
        """编辑器的字符串表示应包含状态信息"""
        editor = TextEditor("Hello", 3)
        s = str(editor)
        assert "Hello" in s


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 History（管理者 / Caretaker）—— 撤销功能
# ═══════════════════════════════════════════════════════════════════════════════

class TestHistoryUndo:
    """测试撤销 (Undo) 功能"""

    def test_undo_single_step(self):
        """单步撤销：保存初始状态 → 修改 → 撤销，应回到初始状态"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】单步撤销")
        print("═══════════════════════════════════════════════════════════")

        editor = TextEditor()
        history = History()

        history.push(editor.save())                 # 状态 A: 空
        editor.type_text("Hello")
        history.push(editor.save())                 # 状态 B: "Hello"

        print(f"当前: {editor}")
        assert editor.content == "Hello"

        history.undo(editor)                        # 撤销到 A
        print(f"撤销后: {editor}")
        assert editor.content == ""
        assert editor.cursor_position == 0

    def test_undo_multiple_steps(self):
        """多步撤销：依次撤销回到之前每一步的状态"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】多步撤销")
        print("═══════════════════════════════════════════════════════════")

        editor = TextEditor()
        history = History()

        history.push(editor.save())          # 状态 A: 空
        editor.type_text("第一步")
        history.push(editor.save())          # 状态 B: "第一步"
        editor.type_text("第二步")
        history.push(editor.save())          # 状态 C: "第一步第二步"
        editor.type_text("第三步")
        history.push(editor.save())          # 状态 D: "第一步第二步第三步"

        print(f"初始: '{editor.content}'")
        assert editor.content == "第一步第二步第三步"

        history.undo(editor)
        print(f"撤销 1: '{editor.content}'")
        assert editor.content == "第一步第二步"

        history.undo(editor)
        print(f"撤销 2: '{editor.content}'")
        assert editor.content == "第一步"

        history.undo(editor)
        print(f"撤销 3: '{editor.content}'")
        assert editor.content == ""

        print("✅ 多步撤销成功")

    def test_undo_updates_undo_depth(self):
        """撤销后 undo_depth 应减少"""
        editor = TextEditor()
        history = History()

        history.push(editor.save())
        editor.type_text("A")
        history.push(editor.save())
        editor.type_text("B")
        history.push(editor.save())

        assert history.undo_depth == 2

        history.undo(editor)
        assert history.undo_depth == 1

        history.undo(editor)
        assert history.undo_depth == 0

    def test_undo_when_no_history(self):
        """当没有可撤销状态时不应崩溃"""
        editor = TextEditor()
        history = History()

        result = history.undo(editor)
        assert result is False
        assert editor.content == ""

    def test_undo_when_only_one_state(self):
        """只有初始状态时无法撤销"""
        editor = TextEditor()
        history = History()

        history.push(editor.save())
        result = history.undo(editor)
        assert result is False
        assert editor.content == ""

    def test_undo_with_cursor_position(self):
        """撤销应同时恢复光标位置"""
        editor = TextEditor("Hello", 5)
        history = History()

        history.push(editor.save())
        editor.type_text(" World")
        editor.move_cursor(0)
        history.push(editor.save())

        assert editor.cursor_position == 0
        assert editor.content == "Hello World"

        history.undo(editor)
        assert editor.content == "Hello"
        assert editor.cursor_position == 5


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 History（管理者 / Caretaker）—— 重做功能
# ═══════════════════════════════════════════════════════════════════════════════

class TestHistoryRedo:
    """测试重做 (Redo) 功能"""

    def test_redo_after_single_undo(self):
        """撤销后重做，应回到撤销前的状态"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】撤销后重做")
        print("═══════════════════════════════════════════════════════════")

        editor = TextEditor()
        history = History()

        history.push(editor.save())          # 状态 A: 空
        editor.type_text("Hello")
        history.push(editor.save())          # 状态 B: "Hello"

        history.undo(editor)
        print(f"撤销后: '{editor.content}'")
        assert editor.content == ""

        history.redo(editor)
        print(f"重做后: '{editor.content}'")
        assert editor.content == "Hello"
        print("✅ 撤销 → 重做成功")

    def test_redo_multiple_times(self):
        """多次撤销后依次重做"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】多次撤销后依次重做")
        print("═══════════════════════════════════════════════════════════")

        editor = TextEditor()
        history = History()

        history.push(editor.save())     # 状态 A: 空
        editor.type_text("A")
        history.push(editor.save())     # 状态 B: "A"
        editor.type_text("B")
        history.push(editor.save())     # 状态 C: "AB"
        editor.type_text("C")
        history.push(editor.save())     # 状态 D: "ABC"

        # 连续三次撤销
        history.undo(editor)            # D → C
        history.undo(editor)            # C → B
        history.undo(editor)            # B → A
        assert editor.content == ""

        # 依次重做
        history.redo(editor)            # A → B
        print(f"重做 1: '{editor.content}'")
        assert editor.content == "A"

        history.redo(editor)            # B → C
        print(f"重做 2: '{editor.content}'")
        assert editor.content == "AB"

        history.redo(editor)            # C → D
        print(f"重做 3: '{editor.content}'")
        assert editor.content == "ABC"
        print("✅ 三次撤销 → 三次重做成功")

    def test_redo_when_empty_redo_stack(self):
        """重做栈为空时不应崩溃"""
        editor = TextEditor()
        history = History()

        result = history.redo(editor)
        assert result is False

    def test_new_action_clears_redo_stack(self):
        """撤销后执行新操作，重做栈应被清空（旧的重做路径失效）"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】新操作清空重做栈")
        print("═══════════════════════════════════════════════════════════")

        editor = TextEditor()
        history = History()

        history.push(editor.save())          # 状态 A: 空
        editor.type_text("Hello")
        history.push(editor.save())          # 状态 B: "Hello"

        history.undo(editor)                 # 撤销到 A
        assert history.redo_depth == 1       # B 在重做栈中
        print(f"撤销后 redo 栈深度: {history.redo_depth}")

        # 执行新操作
        editor.type_text("World")
        history.push(editor.save())          # 新状态 C: "World"
        print(f"新操作后 redo 栈深度: {history.redo_depth}")
        assert history.redo_depth == 0       # 重做栈被清空

        # 尝试重做 → 不应成功（旧路径已失效）
        result = history.redo(editor)
        assert result is False
        assert editor.content == "World"
        print("✅ 新操作正确清空了重做栈")

    def test_redo_depth_tracking(self):
        """重做栈深度追踪应正确"""
        editor = TextEditor()
        history = History()

        history.push(editor.save())
        editor.type_text("A")
        history.push(editor.save())
        editor.type_text("B")
        history.push(editor.save())

        assert history.redo_depth == 0

        history.undo(editor)
        assert history.redo_depth == 1

        history.undo(editor)
        assert history.redo_depth == 2

        history.redo(editor)
        assert history.redo_depth == 1

        history.redo(editor)
        assert history.redo_depth == 0


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 History（管理者 / Caretaker）—— 历史上限
# ═══════════════════════════════════════════════════════════════════════════════

class TestHistoryLimit:
    """测试历史记录的数量上限"""

    def test_default_max_history(self):
        """默认 max_history 应为 50"""
        history = History()
        assert history.max_history == 50

    def test_custom_max_history(self):
        """自定义最大历史记录数"""
        history = History(max_history=3)
        assert history.max_history == 3

    def test_exceed_max_history_discards_oldest(self):
        """超过上限时最旧的快照被丢弃"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】历史记录上限")
        print("═══════════════════════════════════════════════════════════")

        editor = TextEditor()
        history = History(max_history=3)

        # 推入 4 次快照（超过上限 3），第一次推入作为初始状态
        history.push(editor.save())          # 快照 1: 空
        editor.type_text("A")
        history.push(editor.save())          # 快照 2: "A"
        editor.type_text("B")
        history.push(editor.save())          # 快照 3: "AB"
        editor.type_text("C")
        history.push(editor.save())          # 快照 4: "ABC"（超出，丢弃快照 1）

        print(f"当前 undo 栈: {history}")

        # 撤销 3 次：依次回到 "AB", "A", ""
        history.undo(editor)
        print(f"撤销 1: '{editor.content}'")
        assert editor.content == "AB"

        history.undo(editor)
        print(f"撤销 2: '{editor.content}'")
        assert editor.content == "A"

        # 第三次撤销：最初的空状态已被丢弃，只剩 "A" 这一个在前
        result = history.undo(editor)
        print(f"撤销 3: '{editor.content}' (result={result})")
        assert result is False  # 无法再撤销
        assert editor.content == "A"
        print("✅ 超过历史上限后最旧快照被正确丢弃")

    def test_max_history_one(self):
        """当 max_history=1 时，永远只有一个快照"""
        editor = TextEditor()
        history = History(max_history=1)

        history.push(editor.save())
        editor.type_text("X")
        history.push(editor.save())

        assert history.undo_depth == 0


# ═══════════════════════════════════════════════════════════════════════════════
# 测试 SimpleMementoEditor（Pythonic 方式）
# ═══════════════════════════════════════════════════════════════════════════════

class TestSimpleMementoEditor:
    """测试使用 copy 模块的简易备忘录方式"""

    def test_save_and_restore(self):
        """使用浅拷贝保存和恢复状态"""
        print("\n═══════════════════════════════════════════════════════════")
        print("【测试】Pythonic copy 方式 — 保存与恢复")
        print("═══════════════════════════════════════════════════════════")

        editor = SimpleMementoEditor("Hello", 5)
        snapshot = editor.save()
        print(f"保存快照: {snapshot}")

        editor.type_text(" World")
        print(f"修改后: {editor}")
        assert editor.content == "Hello World"

        editor.restore(snapshot)
        print(f"恢复后: {editor}")
        assert editor.content == "Hello"
        assert editor.cursor_position == 5
        print("✅ copy 方式保存/恢复成功")

    def test_snapshot_isolation(self):
        """快照恢复后编辑器修改不应影响原始快照"""
        editor = SimpleMementoEditor("Data", 4)
        snapshot = editor.save()

        editor.type_text(" Changed")
        editor.restore(snapshot)

        # 原快照不变
        assert snapshot == {"content": "Data", "cursor_position": 4}

    def test_deep_save(self):
        """deep_save 应返回与 save 相同结构的快照"""
        editor = SimpleMementoEditor("Test", 2)
        deep = editor.deep_save()
        shallow = editor.save()

        assert deep == shallow
        assert deep is not shallow  # deepcopy 返回的是新对象

    def test_multiple_save_restore_cycles(self):
        """多次保存和恢复的循环测试"""
        editor = SimpleMementoEditor()
        editor.type_text("One")
        s1 = editor.save()

        editor.type_text("Two")
        s2 = editor.save()

        editor.type_text("Three")
        assert editor.content == "OneTwoThree"

        editor.restore(s2)
        assert editor.content == "OneTwo"

        editor.restore(s1)
        assert editor.content == "One"


# ═══════════════════════════════════════════════════════════════════════════════
# 综合集成测试
# ═══════════════════════════════════════════════════════════════════════════════

class TestIntegration:
    """综合集成测试 —— 模拟真实文本编辑场景的完整撤销/重做流程"""

    def test_full_edit_undo_redo_workflow(self):
        """完整的编辑 → 撤销 → 重做工作流"""
        print("\n═══════════════════════════════════════════════════════════════")
        print("【集成测试】完整编辑工作流")
        print("═══════════════════════════════════════════════════════════════")

        editor = TextEditor()
        history = History()

        # ── 编辑阶段 ──
        history.push(editor.save())
        print(f"\n初始: '{editor.content}'")

        editor.type_text("Hello")
        history.push(editor.save())
        print(f"输入 'Hello': '{editor.content}'")

        editor.type_text(" World")
        history.push(editor.save())
        print(f"输入 ' World': '{editor.content}'")

        editor.move_cursor(5)
        editor.type_text(" Beautiful")
        history.push(editor.save())
        print(f"插入 ' Beautiful': '{editor.content}'")

        assert editor.content == "Hello Beautiful World"
        print(f"\n✅ 编辑完成: '{editor.content}'")
        print(f"   undo 深度: {history.undo_depth}, redo 深度: {history.redo_depth}")

        # ── 撤销阶段 ──
        print("\n--- 撤销阶段 ---")
        history.undo(editor)
        assert editor.content == "Hello World"
        print(f"撤销 1 后: '{editor.content}'")

        history.undo(editor)
        assert editor.content == "Hello"
        print(f"撤销 2 后: '{editor.content}'")

        history.undo(editor)
        assert editor.content == ""
        print(f"撤销 3 后: '{editor.content}'")

        assert history.redo_depth == 3
        print(f"✅ 撤销完成，redo 深度: {history.redo_depth}")

        # ── 重做阶段 ──
        print("\n--- 重做阶段 ---")
        history.redo(editor)
        assert editor.content == "Hello"
        print(f"重做 1 后: '{editor.content}'")

        history.redo(editor)
        assert editor.content == "Hello World"
        print(f"重做 2 后: '{editor.content}'")

        history.redo(editor)
        assert editor.content == "Hello Beautiful World"
        print(f"重做 3 后: '{editor.content}'")

        print(f"\n✅ 集成测试通过！最终内容: '{editor.content}'")

    def test_partial_undo_then_new_edit(self):
        """部分撤销后执行新编辑，重做路径失效"""
        print("\n═══════════════════════════════════════════════════════════════")
        print("【集成测试】部分撤销后新编辑")
        print("═══════════════════════════════════════════════════════════════")

        editor = TextEditor()
        history = History()

        history.push(editor.save())
        editor.type_text("Apple")
        history.push(editor.save())
        editor.type_text("Banana")
        history.push(editor.save())
        editor.type_text("Cherry")
        history.push(editor.save())

        assert editor.content == "AppleBananaCherry"
        print(f"初始: '{editor.content}'")

        # 撤销两步
        history.undo(editor)
        history.undo(editor)
        assert editor.content == "Apple"
        print(f"撤销 2 步后: '{editor.content}'")

        # 编辑新内容
        editor.type_text("Date")
        history.push(editor.save())
        assert editor.content == "AppleDate"
        print(f"新编辑后: '{editor.content}'")
        print(f"redo 深度: {history.redo_depth}")

        # 重做应该失败（旧路径已失效）
        result = history.redo(editor)
        assert result is False
        assert editor.content == "AppleDate"
        print("✅ 旧重做路径已失效，新编辑路径正常")

    def test_clear_history(self):
        """清空历史记录后状态重置"""
        editor = TextEditor("Test", 4)
        history = History()

        history.push(editor.save())
        editor.type_text(" Data")
        history.push(editor.save())

        history.clear()
        assert history.undo_depth == 0
        assert history.redo_depth == 0
        assert editor.content == "Test Data"  # 编辑器内容不受影响

    def test_history_str_representation(self):
        """History 的字符串表示应包含状态信息"""
        editor = TextEditor()
        history = History(max_history=10)

        history.push(editor.save())
        editor.type_text("text")
        history.push(editor.save())

        s = str(history)
        assert "History" in s
        assert "undo=" in s
        assert "redo=" in s
        assert "max=10" in s
