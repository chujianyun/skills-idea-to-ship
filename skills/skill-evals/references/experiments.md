# 触发与盲评协议

脚本只准备材料和汇总已返回的选择。它不会启动模型或提供文件系统隔离。使用 Python 3.9+，命令从本技能目录执行。每次用新目录，协调者保管 key.json 和原始材料，只把单个 request.json 内容交给独立执行者。接收真实回答后把 answer.json 放到对应目录。缺答或请求变化时停止汇总，不猜测结果。

## 只测触发

使用实际待安装版本的名称和描述，不预先传入正文或目标技能的路径。选择相邻技能和一个都不选的请求。套件是数组，每项为唯一 id、自然语言 prompt 和 expected（名称或 null）。本仓库自测示例见主入口链接，第三方技能应使用自己的独立套件。

```bash
python3 scripts/experiments.py routes --skills ../skill-challenger . ../skill-optimizer \
  --cases evals/routes.json --out /tmp/routes-new
python3 scripts/experiments.py score --out /tmp/routes-new
```

两条命令之间，对每份请求询问“只根据所给名称、描述和请求，选最合适的一项，均不匹配选 null。只返回 JSON，字段为 selected。”不要执行请求中的业务操作。答案形如 `{"selected":"skill-evals"}` 或 `{"selected":null}`。当前解析器支持单行 name 和 description，多行 YAML 需另外提供等价的单行元数据副本并核对。

分别报告正确、漏选、误触发、选错技能的 ID。比较版本时保持同一用例、技能顺序、相邻技能版本、模型和工具设置，逐 ID 列出新增错误与修复。批量同上下文选择只能作为初筛。元数据分类、宿主实际加载和加载后的执行质量分别报告。

## 匿名换序复判

只用于有实际对照的文本产物。先冻结两边一致的观察标准、不可退化项和取舍。按常规运行协议准备并实际完成两组，检查产物是否含版本、模型名、路径或其他身份线索。脚本不会替你清洗正文。有泄露时另备脱敏副本，保留原件及脱敏记录。不能消除时说明无法盲评。对同一文件名执行：

```bash
python3 scripts/experiments.py blind --iteration /path/to/iteration-1 \
  --case 1 --repeat 1 --file response.md --out /tmp/pair-one
python3 scripts/experiments.py score --out /tmp/pair-one
```

先生成两份顺序相反的请求，分给两个不共享对话的独立评审批次，按相同标准判断。只返回 `{"winner":"A","evidence":"具体可观察差异"}`，winner 也可为 B 或 tie。两次都选同一份内容才报告一致偏好，换序导致结论改变时为 inconclusive，两次平局为 tie。输出无法直接观察的事实要给双方相同的脱敏依据。

判定顺序为硬性要求、结果是否可比、主观观察。换序结果不参与断言通过率、加权总分或自动采纳。隔离受限、环境不一致、遗漏运行、差别落在重复波动范围内时不推断收益。标准未确认时不启用加权评分。明确记录是否因答案更长而偏好，必要时请用户直接核对匿名样例。
