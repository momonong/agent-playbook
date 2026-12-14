# Codex 主對話與子代理統一使用 GPT-6.3 Astra

2026-12-14 使用者要求「全面更新到 6.3 astra 使用」，涵蓋預設模型安排與派工。這項決策取代 [2026-11-18 的模型分配](update-2026-11-18-gpt-6-2-model-policy.md)，保留原先的推理深度、速度與授權界線。

## 需求與規則

| 使用情境 | 決策與核對方式 |
|---|---|
| 新工作、一般實作、複雜研究及驗證 | 主對話統一預設 `gpt-6.3-astra`。依[模型指南](../guides/model-selection.md#工作起點與調配)選擇深度，一般 High、複雜 XHigh |
| 已獲授權的派工 | [明示派工與子代理預設](../guides/model-selection.md#subagents-與上下文成本)都用同一模型。另核對子工作深度、繼承及自訂代理設定，不因角色切換模型 |
| 設定不符或不可用 | 回報限制，不自動退回舊模型、採用低於 High 的深度、提高速度或增加付費。使用者另有明確指定時依其指定 |
| 既有聊天、裝置與外部服務 | 保留已選深度及暫停狀態。本次只更新本機模型預設及共用規則，不批次改聊天、其他裝置、外部 CLI 或應用後端 |

## 依據與驗證界線

本次核對 [OpenAI 的 GPT-6.3 Astra 說明](https://learn.chatgpt.com/docs/whats-new/gpt-63-astra)、[子代理設定順序](https://learn.chatgpt.com/docs/agent-configuration/subagents)及[設定欄位](https://learn.chatgpt.com/docs/config-file/config-reference)。當台 Codex 模型清單與派工工具都列出 `gpt-6.3-astra`、`high` 和 `xhigh`。統一使用此模型及 High 下限是使用者的選擇。未以個人工作量測品質、時間或用量差異。

使用者確認本次提交、推送、合併及備份安裝本機全域指示。先提交指南，再將[核心](../instructions/codex.md#模型設定)首行與遠端網址釘選到同一完整 SHA。合併後依[安裝流程](installation.md#一次安裝流程)核對來源、預覽、備份及快照。另依[裝置契約](device-sync.md#同步範圍與責任)核對模型設定，僅變更必要欄位。安裝與設定的驗證不能證明既有對話已重新載入或實際派工已執行。
