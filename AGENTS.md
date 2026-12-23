# Development agent contract


## 2026-11-26｜通用 Agent 组织工程约束

任何任务先明确意图、版本化输入输出、权限、验收标准和预算；组织形态由依赖图、关键路径、读写冲突和交接成本决定，默认最简单可行执行方式。仅并行可隔离、独立验证的任务。执行者与独立验收者分离，证据绑定产物版本。状态、事件、失败原因、checkpoint、有限重试和人工接管可观测；不确定副作用先对账。复用业务语义与经过验证的能力，平台原生实现由适配器负责。以合格交付全成本和新需求验证周期为目标。详见 docs/AGENT-PRODUCTION-PRINCIPLES-2026-11-26.md；现有 Skill 运行边界不变。

## 原任务内的状态变换

按[开发计划](docs/AGENT-PRODUCTION-PRINCIPLES-2026-11-26.md#state-over-action)在原交付范围内落实。涉及工具、观察或经验策略时，保留宿主授权边界，由独立验证者读回实际结果。只有需要判定收益时才做[环境四组对照](agentic-project-development/references/agent-evaluation-standard.md#environment-comparison)。普通局部修改继续轻量验证，不增加常驻角色、队列或强制基准。
