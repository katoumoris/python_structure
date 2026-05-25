# GoF 23 种设计模式 — Python 实现

本项目用 Python 实现了 GoF（Gang of Four）23 种经典设计模式，每种模式配备独立目录、详细文档和清晰测试用例。

## 目录结构

```
python_structure/
├── README.md
├── requirements.txt
├── .gitignore
├── creational/              # 创建型模式（5 种）
│   ├── abstract_factory/    # 抽象工厂
│   ├── builder/             # 建造者
│   ├── factory_method/      # 工厂方法
│   ├── prototype/           # 原型
│   └── singleton/           # 单例
├── structural/              # 结构型模式（7 种）
│   ├── adapter/             # 适配器
│   ├── bridge/              # 桥接
│   ├── composite/           # 组合
│   ├── decorator/           # 装饰器
│   ├── facade/              # 外观
│   ├── flyweight/           # 享元
│   └── proxy/               # 代理
└── behavioral/              # 行为型模式（11 种）
    ├── chain_of_responsibility/  # 责任链
    ├── command/                  # 命令
    ├── interpreter/              # 解释器
    ├── iterator/                 # 迭代器
    ├── mediator/                 # 中介者
    ├── memento/                  # 备忘录
    ├── observer/                 # 观察者
    ├── state/                    # 状态
    ├── strategy/                 # 策略
    ├── template_method/          # 模板方法
    └── visitor/                  # 访问者
```

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 运行全部测试
pytest

# 运行特定模式的测试
pytest creational/singleton/

# 查看详细输出（含模式运行日志）
pytest -v -s
```

## 每个模式目录包含
- **实现代码** — 清晰注释的模式实现
- **测试用例** — 小而清晰的测试，展示模式运行逻辑
- **README.md** — 详尽文档：问题背景、架构图、实现细节、优劣分析、Python 生态关联
