# 备忘录模式 (Memento Pattern)

## 一、模式概述

**备忘录模式**是一种行为型设计模式，它允许在不破坏封装性的前提下，捕获并保存一个对象的内部状态，并在之后将该对象恢复到原先保存的状态。

**核心思想**：将"状态快照"的创建和恢复职责从业务对象中分离，通过引入专门的 `Memento` 对象来承载状态数据，使外部对象可以在不暴露业务对象内部细节的情况下保存和恢复其状态。

## 二、问题背景

在软件开发中，经常需要实现"撤销"功能：

- **文本编辑器**：用户按 Ctrl+Z 撤销最近的编辑操作，按 Ctrl+Y 重做
- **绘图软件**：撤销上一步画笔轨迹，恢复被删除的图形
- **游戏存档**：保存当前游戏进度，玩家失败后可以读档重新开始
- **数据库事务**：事务提交前如果发生错误，需要回滚到事务开始前的状态
- **表单填写**：多步骤表单中，用户返回上一步时恢复之前填写的数据

实现这些功能的**核心矛盾**是：

> 对象的状态通常被封装为私有属性，外部无法直接访问。但如果为了实现撤销而将所有内部状态暴露出来，就会破坏封装性，使对象的使用者可以随意修改其内部数据。

**备忘录模式**通过让对象自己负责创建和恢复快照，完美解决了这个矛盾：

```
                        ┌─────────────────────┐
                        │    Originator        │
                        │  (TextEditor)        │
                        │                     │
                        │ - content: str       │  ← 私有状态，外部不可直接访问
                        │ - cursor_position    │
                        │                     │
                        │ + save() → Memento   │  ← Originator 自己创建快照
                        │ + restore(Memento)   │  ← Originator 自己恢复快照
                        └──────────┬──────────┘
                                   │
                                   │ 使用宽接口（读/写 Memento 内部数据）
                                   ▼
                        ┌─────────────────────┐
                        │      Memento         │
                        │ (TextEditorMemento)  │
                        │                     │
                        │ + content: str       │  ← 不可变快照
                        │ + cursor_position    │
                        └──────────┬──────────┘
                                   │
                                   │ 只持有，不查看（窄接口约定）
                                   ▼
                        ┌─────────────────────┐
                        │     Caretaker        │
                        │     (History)        │
                        │                     │
                        │ - undo_stack: list   │
                        │ - redo_stack: list   │
                        │                     │
                        │ + undo(editor)       │
                        │ + redo(editor)       │
                        └─────────────────────┘
```

## 三、适用场景

| 场景 | 说明 |
|------|------|
| **撤销/重做** | 文本编辑器、图形编辑器、IDE 中的 Undo/Redo 功能的核心实现 |
| **游戏存档** | RPG/SLG 游戏中保存进度（Save/Load），支持"后悔"操作 |
| **事务回滚** | 操作序列中某一步失败时，回滚到上一次保存的快照状态 |
| **多步骤向导** | 用户在多页表单中前进/后退，每一步保存状态快照 |
| **快照备份** | 定期保存对象状态，系统崩溃后恢复到最近的检查点 |
| **断点续传** | 长时间运行的任务保存中间结果，支持从断点恢复 |
| **浏览器历史** | 浏览器前进/后退按钮的实现（`window.history`） |

## 四、架构时序图

```mermaid
sequenceDiagram
    participant Client as 客户端 (Client)
    participant Editor as 发起人 (TextEditor)
    participant History as 管理者 (History)
    participant Memento as 备忘录 (TextEditorMemento)

    Note over Client,Memento: ── 保存状态流程 ──

    Client->>Editor: type_text("Hello")
    Client->>Editor: save()
    Editor->>Memento: 创建 TextEditorMemento(content="Hello", cursor=5)
    Editor-->>Client: 返回 Memento
    Client->>History: push(memento)
    History->>History: undo_stack.append(memento)

    Note over Client,Memento: ── 继续编辑 ──

    Client->>Editor: type_text(" World")
    Note over Editor: 内容变为 "Hello World"

    Note over Client,Memento: ── 撤销流程 ──

    Client->>History: undo(editor)
    History->>History: 弹出 undo_stack 栈顶作为当前状态
    History->>History: 将当前状态推入 redo_stack
    History->>Editor: restore(previous_memento)
    Editor->>Memento: 读取 memento.content, memento.cursor_position
    Editor->>Editor: 恢复到 "Hello", cursor=5

    Note over Client,Memento: ── 重做流程 ──

    Client->>History: redo(editor)
    History->>History: 弹出 redo_stack 栈顶
    History->>Editor: restore(target_memento)
    Editor->>Editor: 恢复到 "Hello World", cursor=11
```

## 五、类图结构

```mermaid
classDiagram
    class TextEditorMemento {
        <<frozen dataclass>>
        +content: str
        +cursor_position: int
    }

    class TextEditor {
        -_content: str
        -_cursor_position: int
        +type_text(text)
        +delete_text(count)
        +move_cursor(position)
        +save() TextEditorMemento
        +restore(memento)
        +content: str (property)
        +cursor_position: int (property)
    }

    class History {
        -_undo_stack: list[TextEditorMemento]
        -_redo_stack: list[TextEditorMemento]
        -_max_history: int
        +push(memento)
        +undo(editor) bool
        +redo(editor) bool
        +clear()
        +undo_depth: int (property)
        +redo_depth: int (property)
    }

    class SimpleMementoEditor {
        +content: str
        +cursor_position: int
        +save() dict
        +restore(snapshot)
        +deep_save() dict
        +type_text(text)
    }

    TextEditor ..> TextEditorMemento : 创建/读取（宽接口）
    History --> TextEditorMemento : 持有但不读取（窄接口）
    History ..> TextEditor : 调用 restore()
```

## 六、实现细节

### 6.1 三种角色的职责分离

```
┌──────────────────┐       ┌──────────────────────┐       ┌──────────────────┐
│   Originator      │       │      Memento          │       │    Caretaker     │
│   (TextEditor)    │  创建  │  (TextEditorMemento)  │  持有  │    (History)     │
│                  │──────▶│                      │◀──────│                  │
│ 负责：            │  恢复  │ 负责：                │       │ 负责：            │
│ 1. 管理自身状态    │◀──────│ 1. 承载状态快照        │       │ 1. 存储 Memento  │
│ 2. 创建快照(save) │       │ 2. 保证不可变性        │       │ 2. 管理栈结构    │
│ 3. 恢复快照        │       │                      │       │ 3. 提供 undo/redo│
│ (restore)        │       │                      │       │                  │
└──────────────────┘       └──────────────────────┘       └──────────────────┘
```

### 6.2 宽接口 vs 窄接口

这是备忘录模式中最精妙的设计考量：

| 接口类型 | 使用者 | 权限 | 说明 |
|---------|--------|------|------|
| **宽接口 (Wide Interface)** | Originator | 可读可写 Memento 所有字段 | Originator 创建和恢复 Memento 时需要完全访问其内部数据 |
| **窄接口 (Narrow Interface)** | Caretaker | 只能持有 Memento 对象，不查看/修改内容 | Caretaker 只负责存储管理，不应关心快照的具体内容 |

在本 Python 实现中：
- `TextEditor.save()` 和 `restore()` 直接读写 `TextEditorMemento` 的 `content` 和 `cursor_position` 字段 —— **宽接口**
- `History` 类只持有 `list[TextEditorMemento]`，从未访问 memento 的内部字段 —— **窄接口（约定）**

> ⚠️ **注意**：Python 不像 C++/Java 那样有访问控制修饰符（如 C++ 的 `friend` 类），因此窄接口的约束更多是**约定**而非语言强制。Python 的解决方式是使用 `frozen=True` 的 dataclass 保证 Memento 接收后不可修改。

### 6.3 双栈结构的撤销/重做机制

```
时间线:  T1 ──▶ T2 ──▶ T3 ──▶ T4 ──▶ T5
操作:   输入A   输入B   撤销    撤销    重做

undo_stack 变化:
  T1: [A]
  T2: [A, AB]
  T3: [A]              ← 弹出 AB，推入 redo_stack
       redo_stack: [AB]
  T4: []               ← 弹出 A（当前状态），推入 redo_stack
       redo_stack: [AB, A]
  T5: [A]              ← 从 redo_stack 弹出 A
       redo_stack: [AB]
```

**关键规则**：
1. 每次 `push()` 新快照时，清空 `redo_stack`（新操作使旧的重做路径失效）
2. `undo()` 时：从 `undo_stack` 弹出当前状态 → 推入 `redo_stack` → 恢复 `undo_stack` 的新栈顶
3. `redo()` 时：从 `redo_stack` 弹出目标状态 → 推入 `undo_stack` → 恢复到该状态

### 6.4 Memento 的不可变性

使用 Python 的 `@dataclass(frozen=True)` 实现：

```python
@dataclass(frozen=True)
class TextEditorMemento:
    content: str
    cursor_position: int
```

- `frozen=True` 使得实例创建后所有字段变为只读
- 任何修改尝试都会抛出 `FrozenInstanceError`
- 保证了快照在传递过程中不会被意外修改
- 配合 `str` 和 `int` 这两个不可变类型，实现了完全的不可变性

### 6.5 历史记录上限

为避免栈无限增长导致内存溢出，`History` 支持设置最大栈深度：

```python
# 只保留最近 50 个状态
history = History(max_history=50)

# 只保留最近 3 个状态
history = History(max_history=3)
```

当栈满时，最旧的快照（索引 0）会被自动丢弃。这类似于编辑器中的"撤销步数上限"设置。

### 6.6 Pythonic 替代方案：copy 模块

对于简单场景，可以直接使用 Python 的 `copy` 模块，无需定义专门的 Memento 类：

| 方式 | 使用场景 | 优势 | 劣势 |
|------|---------|------|------|
| `copy.copy` (浅拷贝) | 状态属性都是不可变类型 | 简单快速 | 不隔离嵌套可变对象 |
| `copy.deepcopy` (深拷贝) | 状态包含嵌套可变对象 | 完全隔离 | 性能开销大，可能拷贝不需要的数据 |

```python
import copy

# 简易方式：直接拷贝 __dict__
snapshot = copy.copy(editor.__dict__)   # 浅拷贝
snapshot = copy.deepcopy(editor.__dict__)  # 深拷贝

# 恢复
editor.__dict__.update(snapshot)
```

## 七、优缺点

### 优点

| 优点 | 说明 |
|------|------|
| **不破坏封装** | 状态快照由 Originator 自己创建和恢复，外部无需了解内部结构 |
| **简化 Originator** | 撤销/重做逻辑由 Caretaker 管理，Originator 只需提供 save/restore 接口 |
| **状态完整性** | 快照一旦创建就不可变，保证恢复时状态一致 |
| **支持多级撤销** | 通过栈结构自然支持多步撤销和重做 |
| **关注点分离** | Originator（业务逻辑）、Memento（数据载体）、Caretaker（存储管理）各司其职 |

### 缺点

| 缺点 | 说明 |
|------|------|
| **内存开销** | 每次保存都创建完整的状态副本，对于大对象（如图像、大型文档）内存开销显著 |
| **性能开销** | 频繁创建快照需要大量内存分配和拷贝，可能成为性能瓶颈 |
| **快照粒度控制** | 如果 Originator 状态复杂，可能每次只改变了少量数据，却需要保存整个状态 |
| **时序依赖** | Caretaker 需要保证 push/undo/redo 的调用顺序正确，否则可能导致状态错乱 |
| **Python 封装的局限** | Python 缺乏语言级的"友元"访问控制，窄接口纯粹是约定 |

### 内存优化策略

1. **增量快照 (Incremental Snapshot)**：只保存变化的部分，而非完整状态
2. **状态压缩**：对大型内容（如文本、图像）使用压缩算法减少内存
3. **历史上限**：设置栈深度上限，超出时丢弃最旧的快照
4. **弱引用**：对于可重新计算的状态，使用弱引用而非完整拷贝
5. **命令模式结合**：使用 Command 模式记录操作历史，通过反向执行命令实现撤销（而非保存完整状态快照）

## 八、Python 生态中的备忘录模式

### 8.1 `copy` 模块 —— 内置的快照工具

Python 标准库的 `copy` 模块是最直接的备忘录模式工具：

```python
import copy

# 浅拷贝：适用于不可变类型组成的状态
snapshot = copy.copy(obj)

# 深拷贝：适用于包含嵌套可变对象的状态
snapshot = copy.deepcopy(obj)
```

### 8.2 Jupyter Notebook 的 Checkpoint

Jupyter Notebook 的自动保存和检查点机制是备忘录模式的经典应用：

- 每隔一定时间自动保存当前 notebook 的状态（所有 cell 的内容和输出）
- 用户可以通过 `File → Revert to Checkpoint` 恢复到之前的检查点
- 每个检查点就是一个 Memento，Jupyter 内部管理这些检查点的创建和清理

```python
# Jupyter 内部概念（简化）
checkpoint = {
    "cells": copy.deepcopy(notebook.cells),
    "metadata": copy.deepcopy(notebook.metadata),
    "timestamp": time.time(),
}
```

### 8.3 Django 事务回滚

Django 的数据库事务机制体现了备忘录思想：

```python
from django.db import transaction

# 保存点 (Savepoint) 就是事务中的 Memento
with transaction.atomic():
    user.name = "新名称"
    user.save()              # 操作 1

    sid = transaction.savepoint()  # 创建保存点（Memento）

    user.email = "new@email.com"
    user.save()              # 操作 2

    # 如果操作 2 出错，回滚到保存点
    transaction.savepoint_rollback(sid)
    # user.email 恢复为旧值，但 user.name 保持为新名称
```

### 8.4 Git Stash

Git 的 `stash` 命令是备忘录模式的绝佳例子：

```bash
# 保存当前工作区状态（创建 Memento）
git stash push -m "功能开发到一半的状态"

# 工作区被清空，可以切换到其他分支工作
git checkout main
# ... 处理紧急 bug ...

# 恢复之前保存的状态（从 Memento 恢复）
git stash pop
```

- `git stash` = `Originator.save()` —— 创建当前工作区的快照
- `.git/refs/stash` 及其 reflog = `Caretaker` —— 保存所有 stash 的栈
- stash 的内容本身 = `Memento` —— 不可被直接修改的状态快照

Git 内部使用双向链表维护 stash 栈，支持 push/pop/apply/drop 操作，与 `History` 类的 undo/redo 双栈设计异曲同工。

### 8.5 `pickle` 模块 —— 序列化持久化

使用 `pickle` 将对象状态序列化保存，实现跨进程/跨时间的备忘录：

```python
import pickle

# 保存状态到文件（持久化 Memento）
with open('editor_state.pkl', 'wb') as f:
    pickle.dump(editor.__dict__, f)

# 从文件恢复状态
with open('editor_state.pkl', 'rb') as f:
    state = pickle.load(f)
    editor.__dict__.update(state)
```

### 8.6 `dataclasses.asdict` / `dataclasses.astuple`

对于 dataclass 对象，可以方便地将其转换为 dict/tuple 作为快照：

```python
from dataclasses import dataclass, asdict, astuple

@dataclass
class Document:
    title: str
    content: str
    version: int

doc = Document("标题", "内容...", 1)
# 创建不可变快照
snapshot = asdict(doc)  # {'title': '标题', 'content': '内容...', 'version': 1}
```

## 九、运行测试

```bash
# 运行 demo
cd behavioral/memento
python memento.py

# 运行所有测试
pytest test_memento.py -v

# 运行测试并显示 print 输出
pytest test_memento.py -v -s

# 运行特定测试类
pytest test_memento.py::TestHistoryUndo -v
pytest test_memento.py::TestHistoryRedo -v
pytest test_memento.py::TestHistoryLimit -v
```

## 十、扩展方向

以下是可以基于当前实现进一步扩展的方向：

- **增量快照**：只保存前后状态的差异（diff），而非完整状态副本，大幅减少内存占用
- **快照压缩**：对大型文本内容使用 zlib/lzma 压缩，减少内存开销
- **持久化历史**：将 Memento 序列化到磁盘或数据库，支持跨会话的撤销/重做
- **选择性快照**：Originator 支持筛选需要保存的字段（如只保存 content 不保存 cursor_position）
- **快照版本管理**：为 Memento 添加版本号和创建时间，支持时间线浏览
- **异步快照**：在后台线程中创建快照，避免阻塞主线程
- **快照合并**：将连续的微小变化合并为一个大快照，减少快照数量
- **分支历史**：支持从历史中的任意节点创建分支（类似 Git 的分支概念）
