# 家用模型 API 接入

## 選擇入口

| 使用情境 | 契約 |
| --- | --- |
| 自己在瀏覽器試用或比較模型 | 開啟 [Selfhost API](https://momonong.me/selfhost/)，用網站帳號登入。公開的 [API 文件](https://momonong.me/selfhost/#reference) 可逐一複製給開發工具。 |
| 服務後端呼叫家用電腦 | 向 Self-host Models 維護者確認資料可以經既有 HTTPS 入口，取得該服務專用 bearer。共用 base URL 為 `https://momonong.me/selfhost/v1`。 |
| 程式與模型在同一台主機 | 若已配置直接使用 `modelctl`，按該部署的位址、憑證與能力使用。[固定版同機接入契約](https://github.com/momonong/selfhost-models/blob/6dbab742ec96e1f9987712bba6c5b0208dce752f/docs/client-integration.md)也索引持久工作與影片分析。 |
| 敏感資料或需要專案政策、路由與配額 | 先核對已授權的私有路徑或 [Quota 專案接入](quota-project-integration.md)。私有 Notes 助理依實際部署核對 `local_only` 與獨立認證。 |

「模型在家裡執行」描述推論所在位置。經公開 HTTPS 送到 Selfhost API 時，Cloudflare 與 HP 位於請求路徑上，應依資料政策選擇能否使用。瀏覽器帳密供人操作。程式的 bearer 由維護者私下配置，由後端的秘密設定注入。各應用使用自己的憑證，並確認允許的模型、資料用途及測試範圍。Bearer 不放在公開前端、URL、聊天、指示詞、Git、範例或日誌。

## 選模型與送出請求

| 模型 ID | 已有部署紀錄 | 功能 |
| --- | --- | --- |
| `qwen4-35b-a3b` | RTX 4090 桌機 | 文字 |
| `minimax-m2.7` | DGX Spark | 文字 |
| `deepseek-v4-flash` | DGX Spark | 文字 |
| `minimax-h3` | DGX Spark | 依提示產生含音軌的短片 |

1. 從應用實際執行的位置，用專用 bearer 呼叫 `GET /selfhost/v1/models`。文字清單是可選模型，冷模型也可能列在清單中。
2. 對 `POST /selfhost/v1/chat/completions` 送出明確的 `model`、`messages` 及 `max_tokens`。首次用一題合成文字，例如「17 加 25 是多少？」。使用非串流的短請求，核對模型 ID、可見的 `choices[0].message.content` 與 `finish_reason`。
3. 比較模型時，對同一題分別送出不同的模型 ID，各自保留一個新的 `Idempotency-Key` 和結果。Spark 兩個文字模型共用一個載入槽，循序比較可避免同時換模。4090 的 Qwen4 與 Spark 的文字模型由不同主機執行。
4. 影片依該端點的授權與輸入契約呼叫 `POST /selfhost/v1/videos`。接受後保存回傳 ID，使用原憑證查 `GET /selfhost/v1/videos/{id}`，完成後從同一工作 ID 的 `/content` 取得 MP4。Spark 的文字與影片共用 GPU。

文字請求範例。標頭使用 `Authorization: Bearer` 加上應用專用憑證，並附 `Content-Type: application/json` 和該次的 `Idempotency-Key`。

```json
{
  "model": "qwen4-35b-a3b",
  "messages": [{"role": "user", "content": "17 加 25 是多少？"}],
  "max_tokens": 256,
  "stream": false
}
```

呼叫端設定有界連線／讀取逾時並關閉通用 POST 自動重試。文字只有收到 `503 model_loading`、`dispatched: false` 和 `Retry-After` 時，才依等待時間有界重試原請求並沿用原 key。斷線、逾時或結果不明時保留原 key 或影片 ID，依當前契約對帳，不改 key、換模型或改送雲端。影片的明確未接受狀態及下載範圍，以 [Selfhost API 文件](https://momonong.me/selfhost/#reference)為準。

## 驗收與除錯

- 從應用主機分開核對入口可達、錯誤 bearer 被拒絕、正確 bearer 可列模型、指定模型能產生可見內容，以及應用本身能收到並顯示結果。入口頁顯示正常只證明網站可達。
- Notes 無法呼叫時，先核對正式版本選用的 transport、政策、base URL、憑證載入和 model ID，再從 Notes 後端以合成內容驗證 HP 到 4090 的路徑。保留筆記資料、排程和未確認請求。其他模型成功或測試環境成功均須另列證據。
- 確認部署前先盤點現有程序、同機埠、GPU 排程、模型權重與資料版本。服務維運由相應 repo 紀錄實際部署、主機差異、回復步驟及每個模型的驗收。Playbook 維護接入流程和索引。
