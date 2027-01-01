# ReceiptGate

**你的 Agent 说“做完了”。ReceiptGate 来验。**

[English](README.md)

Coding agent 谎报完成是常态：测试根本没跑、文件根本没写、帖子根本没发出去、
“修复”顺手改了半个仓库。ReceiptGate 是一个 fail-closed 的完成证明门：
由人或 CI 拥有的**契约**声明任务完成时必须为真的条件，ReceiptGate 亲自逐项
复核——命令、文件、HTTP、git 改动范围、JSON 字段——并出具哈希链**回执**。
任一项不过，门就不过。Agent 的说法不是证据，回执才是。

适配 Codex、Claude Code、OpenCode、Cursor 及一切支持 MCP 的 agent。
零依赖，Python 3.9+。

## 快速开始

```bash
git clone https://github.com/Linus995/receiptgate.git
cd receiptgate && pip install -e .

receiptgate init --template coding        # 生成契约模板
receiptgate verify receiptgate.contract.json --ledger receipts.jsonl
echo $?                                    # 0 = 证明完成，1 = 没完成
receiptgate ledger receipts.jsonl          # 验证哈希链
```

不止代码——外部副作用才是 agent 最爱谎报的地方：发帖、部署、生成文件，
都可以用 `http` / `file`（含新鲜度，防拿昨天的产物充数）检查证明。

## 检查类型

| 类型 | 证明什么 |
|---|---|
| `command` | 命令真跑了且退出码符合预期（输出留哈希） |
| `file` | 文件存在、大小/哈希/内容符合，可要求新鲜 |
| `http` | URL 真上线，状态码和内容符合 |
| `git_scope` | Agent 只动了允许的路径 |
| `json_field` | 结构化产出数值达标 |

## 集成

- **MCP server**：`receiptgate mcp`，agent 声称完成前先调 `verify_contract`。
- **GitHub Action**：agent 提的 PR 必须带通过的回执。
- **Stop hook**：契约不过，不许 agent 结束回合。示例在 `integrations/`。
- **回执账本**：append-only 哈希链 JSONL，改历史回执会被 `receiptgate ledger` 抓出。

## 设计原则

1. **契约不归 agent 所有**，人/CI 定，agent 来满足。
2. **Fail closed**：文件缺失、超时、报错一律算失败，不跳过。
3. **证据留哈希**：每项检查记录所见内容的哈希。
4. **不用 LLM 当裁判**：只做确定性检查，模型评模型正是谎报完成的来源。

## 许可证

MIT © Linus995
