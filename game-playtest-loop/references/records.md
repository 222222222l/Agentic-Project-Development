# 单条确定性路线对账

优先使用宿主已有的回放工具。备用检查器只核对记录一致性，不启动引擎，也不能证明输入真实发生。冻结独立预期，保留其原始字节与实际构建文件。让受信采集器读取输入并直接记录指定状态投影。不要根据预期生成观测。

示例 plan.json

```json
{"route":"stage1/reset","inputs":["0:start","60:retry"],"checks":[{"tick":1,"state":{"running":true}},{"tick":61,"state":{"coins":0}}]}
```

示例 trace.json 结构如下。替换摘要占位，使用实测数据。

```json
{"route":"stage1/reset","plan_sha256":"PLAN_HASH","build_sha256":"BUILD_HASH","checks":[{"tick":1,"state":{"running":true}},{"tick":61,"state":{"coins":0}}]}
```

从 Skill 目录执行 `python3 scripts/check_trace.py plan.json trace.json build.html`。SHA-256 使用小写十六进制。多文件工程使用覆盖实际运行文件的可信清单作为第三个参数并另验清单成员。tick 为严格递增的非负整数，同一 tick 合并状态。字段、类型和顺序须完全符合示例，JSON 对象键序不限。失败返回非零。仅用于精确值，帧耗时与主观打分单独处理。
