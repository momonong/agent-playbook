# 家用模型 API 接入

應用管理資料、提示詞、工具及可見結果。Self-host Models 管理模型執行、容量、派送與影片工作。以下模型及呼叫身分於 2026-12-12 核對。部署或模型異動後，應用須依自己的權限重新查詢。[模型契約](https://github.com/momonong/selfhost-models/blob/ede7c519f471049b31fe792d14e0fe79e8f9f89d/docs/home-inference.md) · [HP 部署配置](https://github.com/momonong/selfhost-servers/blob/c5a57d14c71a7b6c85f701b5d9f746a3e889ad16/deploy/selfhost/production/gateway.hp.json)

## 取得正式 API 文件

開啟正式站的「API 文件」，按區塊頂端的 **複製全部 API 文件**。即使所有端點都收合，也能一次複製文字推論、模型清單、建立影片、查詢影片狀態與下載影片的契約及 cURL 範例，連同共用的認證與錯誤處理說明。只需要其中一項時，展開該端點按「複製給 AI 開發工具」。[開啟正式站 API 文件](https://selfhost.momonong.me/#reference)

新服務依下表選擇獲准的共用 API 入口，向維護者取得該服務專用的 bearer 與模型權限。正式文件的 cURL 範例由後端環境變數 `SELFHOST_API_KEY` 讀取金鑰，以 `Authorization: Bearer` 標頭送出。將文件交給開發工具時保留範例中的變數，實際值由該服務的秘密設定注入。

## 選擇入口

網頁從子網域首頁進入，公開 API 保留 `/selfhost/v1`。若複製的 cURL 範例仍用根網域，新接入按下表核對主機和完整前綴，例如 `GET https://selfhost.momonong.me/selfhost/v1/models`。已綁定入口的工具及未結案工作沿用原契約，不換站重送。

| 使用情境 | 契約 |
| --- | --- |
| 自己在瀏覽器問答或生成影片 | 開啟 [Selfhost API](https://selfhost.momonong.me/)，用網站帳號登入。 |
| 服務後端呼叫家用電腦 | 向 Self-host Models 維護者確認資料可以經既有 HTTPS 入口，取得該服務專用 bearer。共用 base URL 為 `https://selfhost.momonong.me/selfhost/v1`。 |
| HP 上獲准的服務 | 私有 base URL 為 `http://127.0.0.1:18601/v1`。Notes 和 Knowledge Hub 由執行帳號載入專用憑證。 |
| 已配置持久推論或影片分析的同機服務 | 使用該 selfhost-models 專用 API，按該部署的位址、憑證與能力使用。[固定版同機接入契約](https://github.com/momonong/selfhost-models/blob/98c49ef5022a512bc340c85689697bb20054affe/docs/client-integration.md)也索引持久工作與影片分析。 |
| 敏感資料或需要專案政策、路由與配額 | 先核對已授權的私有路徑或 [Quota 專案接入](quota-project-integration.md)。私有 Notes 助理依實際部署核對 `local_only` 與獨立認證。 |

「模型在家裡執行」描述推論所在位置。經公開 HTTPS 送到 Selfhost API 時，Cloudflare 與 HP 位於請求路徑上，應依資料政策選擇能否使用。瀏覽器帳密供人操作。以程式接入時，依該服務獲准的模型與資料用途界定測試範圍。Bearer 不放在公開前端、URL、聊天、指示詞、Git、範例或日誌。

## 選模型與送出請求

| 模型 ID | 已有部署紀錄 | 功能 |
| --- | --- | --- |
| `qwen4-35b-a3b` | RTX 4090 桌機 | 文字 |
| `minimax-h3` | DGX Spark | 文字、圖片首幀、短片動作或音訊引導的有聲短片 |

1. 選擇上表符合資料政策的 base URL，在其下呼叫 `GET /models`。從應用實際執行的位置送出專用 bearer；回傳的文字模型依 caller 過濾，冷模型也可能列在清單中。
2. 對同一 base URL 下的 `POST /chat/completions` 送出明確的 `model`、`messages` 及 `max_tokens`。首次用一題合成文字，例如「17 加 25 是多少？」。支援非串流的身分可用短請求核對模型 ID、可見的 `choices[0].message.content` 與 `finish_reason`。
3. 文字送到 4090 的 Qwen4。Spark 專門執行影片工作，同時間可在桌機問答。每項新工作各自保留一個 `Idempotency-Key`。
4. 影片依該端點的授權與輸入契約在 base URL 下呼叫 `POST /videos`。接受後保存回傳 ID，使用原憑證查 `GET /videos/{id}`，完成後從同一工作 ID 的 `/content` 取得 MP4。

工作台的「影片生成」可在描述下方選一個 32 MiB 以內的引導素材。圖片作為第一幀，短片取開頭 22 幀（約 0.92 秒），音訊從開頭引導成片聲軌。服務後端使用同一影片端點，以選填的 `guide.kind` 與 `guide.data` 傳送有界的 RGB24 或 PCM。三種模式均已由正式 API 生成兩秒的有聲 MP4，並在輸出驗到首幀色塊、位移和變調。[複製完整欄位與範例](https://selfhost.momonong.me/#reference)

文字請求範例。標頭使用 `Authorization: Bearer` 加上應用專用憑證，並附 `Content-Type: application/json` 和該次的 `Idempotency-Key`。

```json
{
  "model": "qwen4-35b-a3b",
  "messages": [{"role": "user", "content": "17 加 25 是多少？"}],
  "max_tokens": 256,
  "stream": false
}
```

呼叫端設定有界連線／讀取逾時並關閉通用 POST 自動重試。文字只有收到 `503 model_loading`、`dispatched: false` 和 `Retry-After` 時，才依等待時間有界重試原請求並沿用原 key。斷線、逾時或結果不明時保留原 key 或影片 ID，依當前契約對帳，不改 key、換模型或改送雲端。影片的明確未接受狀態及下載範圍，以 [Selfhost API 文件](https://selfhost.momonong.me/#reference)為準。

文字串流使用 `stream: true`，讀取 SSE 的 `choices[0].delta.content`；確認 `finish_reason` 及 `[DONE]` 後結束該段。若 finish_reason 為 `length`，可見文字可能尚未答完。

## 各應用接法與實測範圍

| 應用／caller | 後端接法 | 從應用驗收 |
| --- | --- | --- |
| Notes 助理／`notes` | HP 私有 base，openai transport、local_only，Qwen4。原生 ID `Qwen/Qwen4-35B-A3B` 在私有路徑受支援。 | 使用正式程式、服務身分與空白暫存日誌，合成對話應回傳可見內容並寫回 ready。 |
| Notes 章節／`notes-chapters` | HP 私有 base，專屬憑證限定 `qwen4-35b-a3b`，維持 `local_only`。 | 正式章節程序在隔離日誌完成合成摘要並寫回 ready，耗時 2.5 秒。舊的未確認請求保留原 key。 |
| KaChing PDF 與網頁摘要／`kaching` | 核准的 HTTPS base，`qwen4-35b-a3b`。模型憑證由執行環境注入。 | 兩個工具分別讀取合成 PDF、HTML，核對模型摘要。12/10 已實得 36、42 的對應摘要。 |
| Knowledge Hub 文章追問／`knowledge-hub` | HP 私有 base。正式服務設定 `KH_ARTICLE_MODEL=qwen4-35b-a3b`，使用專屬 bearer 送出結構化文字串流。 | 從正式文章頁送出一次追問，點引用核對固定版本，重開文章確認同一筆紀錄。實測結果見下節。 |
| 工作台／`web-portal`；機器整合／`integration` | 前者由登入服務驗證人員身分，後者使用機器 bearer，各依已授權模型和資料用途。 | 以合成輸入確認文字串流；影片以原身分查同一個工作 ID。 |

Quota 的加密、`local_only`、圖像和持久派送，以及影片分析的取樣與觀察，沿用各自的專用 API。H3 處理的是影片生成。新增服務時，由維護者將專屬 bearer 及模型權限對應到服務帳號；先在該服務的真實入口以合成資料取得可見結果，再登錄驗收範圍。

## Knowledge Hub 文章追問

HP 的正式閱讀站使用服務身分 `knowledge-hub`。維護者配置該身分的專屬 bearer，讓服務帳號從 `/etc/knowledge-hub/home-api.token` 載入。文章頁的「送出追問」經後端呼叫 `http://127.0.0.1:18601/v1/chat/completions`，指定 `qwen4-35b-a3b`、`stream: true`、JSON Schema 與 `reasoning_effort: none`。此身分只獲准走 HP 私有入口使用 RTX 4090 的 Qwen4。

應用先保存操作識別，再把它當作 `Idempotency-Key` 送出。模型收到本次問題及該固定版本允許傳送的文章段落。應用逐項檢查引用錨點與引文，再將回答存回原問題。私人附件、私人理解與未送出的草稿留在 Knowledge Hub。此設定適用於文章追問，即時教學及每日簡報有各自的設定。

2026-12-12 已在登入後的正式站完成驗收。從「合成驗收文章｜夜間採樣紀錄」送出一次追問，回答共有 41 筆樣本，其中藍色 17 筆、綠色 24 筆。點「核對原文依據」中的「原文段落」，畫面切至同版的「原文與證據」並定位到 `#summary`。從該處點開來源頁，三個數字與原文相符。離開後重新開啟同一篇文章，原問題、回答與三項可展開的引用仍在。

## 驗收與除錯

- 從應用主機分開核對入口可達、錯誤 bearer 被拒絕、正確 bearer 可列模型、指定模型能產生可見內容，以及應用本身能收到並顯示結果。入口頁顯示正常只證明網站可達。
- Notes 無法呼叫時，先核對正式版本選用的 transport、政策、base URL、憑證載入和 model ID，再從 Notes 後端以合成內容驗證 HP 到 4090 的路徑。保留筆記資料、排程和未確認請求。其他模型成功或測試環境成功均須另列證據。
- 確認部署前先盤點現有程序、同機埠、GPU 排程、模型權重與資料版本。服務維運由相應 repo 紀錄實際部署、主機差異、回復步驟及每個模型的驗收。Playbook 維護接入流程和索引。
