# agent-playbook

這裡維護 Codex 的合作規則、按任務讀取的指南及共用個人技能。先選你要做的事。

| 目標 | 從這裡開始 | 完成時核對 |
|---|---|---|
| 讓 Codex 採用合作規則 | [複製核心](#直接複製到-codex) | 實際載入的核心及首行版本 |
| 判斷該用哪個技能、何時不用 | [依交付物選用技能](skills/CONTEXT.md) | 當前客戶端的入口與所需成果 |
| 查共用技能的來源、授權或依賴 | [技能來源](skills/README.md) | 與來源版本及套件原文相符 |
| 同步裝置、離線使用或回復 | [裝置範圍](docs/device-sync.md) → [安裝與驗證](docs/installation.md) | 核心、指南、可選技能與客戶端分開驗 |
| 查服務子網域、用途或主機 | [自架服務一覽](docs/selfhost-services.md) | 動態狀態另查服務契約 |
| 開發 momonong.me 自用服務或修改首頁 | [首頁卡片](guides/service-integration.md#首頁卡片)與[自用服務的 Git 交付](guides/engineering.md#自用服務的-git-交付) | 英文標題、專屬圖示、子網域與各 repo 遠端合併結果。部署另需授權 |
| 維護這個 repo | [維護規則](AGENTS.md) → [版本與驗證](#版本與驗證) | 來源、固定版本、變更範圍及測試 |

## 直接複製到 Codex

開啟 **[instructions/codex.md](instructions/codex.md)**，在 GitHub 按 **Copy raw file**，或全選[純文字](https://raw.githubusercontent.com/momonong/agent-playbook/main/instructions/codex.md)，完整貼到 Codex 個人指示並儲存。Windows、Linux、macOS 用同一份，無需改路徑、變數或版本，也不用先 clone 或安裝。貼在普通聊天只適用於該對話。

核心是第一層。依當前動作讀所有命中的章節與必要契約，技能則讀選中的實際入口。同版已讀內容可以重用。貼上核心不會安裝技能、自動匯入所有文件或保證模型每次遵守。

## 文件入口

| 當前問題 | 主要指南 |
|---|---|
| 只討論還是執行、深問、交接、委派、授權與回報 | [合作](guides/collaboration.md) |
| 指定外部 CLI 的資料、資源及接續範圍 | [外部執行](guides/external-execution.md) |
| 學習主軸、教學與進度 | [學習](guides/learning.md) |
| 主對話、子代理、推理深度與速度 | [模型](guides/model-selection.md) |
| 路徑、負載、分支、實作、驗證、交付與清理 | [工程](guides/engineering.md) |
| 模型服務、配額、家用伺服器、私人預覽、國網訓練 | [服務與運算資源](guides/service-integration.md) |

## 儲存與定位

首行 `guides-commit` 固定詳細指南。依[核心的定位順序](instructions/codex.md#詳細指南按需讀取)使用同版快照、本機 repo 的 Git 物件或同版 GitHub。每台裝置解析自己的 Codex home，不能套用其他電腦的絕對路徑。沒有本機副本就需要網路與可用工具。缺必要文件時只停止相依操作。

下載模型權重前，按[工程指南](guides/engineering.md#路徑與執行環境)核對實際主機、OS 及快取。[指定筆電的 Windows 規則](docs/windows-model-storage.md)只用於該環境。

## 一個對話、一個目標

同一目標由原對話承接討論、實作、驗證、修正及交付。只要求討論就停在討論，授權後在原處接續。深問方案見[合作指南](guides/collaboration.md#使用-grill-me-深問方案)。選技能或委派不改交付責任。模型預設 **GPT-6.3 Astra**，深度及使用者指定例外見[模型指南](guides/model-selection.md)。

## 4090 桌機的共用資源

在指定 Ubuntu 桌機啟動重型工作前，先看[共用主機負載](guides/engineering.md#共用主機負載)。`playbook-heavy` 與 Codex 鉤子須[另行安裝與驗證](docs/installation.md#4090-重型工作工具)。

## 開發與學習並行

指定 learn 按[學習指南](guides/learning.md)使用已確認案例與獲授權筆記。工程決策及驗收留在原目標對話。

## 外部 CLI task

使用 agy 等工具前，依[外部執行指南](guides/external-execution.md)核對指定工具／供應商、資料、操作及資源的階段授權。

## 共用 API 服務

開啟或分享網站請用[自架服務一覽](docs/selfhost-services.md)中的子網域。程式接入另查各服務的 API 路徑和認證要求。

- 查家中模型的試用、文字與影片 API，見[家用模型接入](docs/home-model-api-integration.md)與[正式站 API 文件](https://selfhost.momonong.me/#reference)。
- 查專案配額、路由與資料政策，先讀[服務指南](guides/service-integration.md#api-配額與供應商路由api-quota-broker)，再看[專案接入與固定手冊](docs/quota-project-integration.md)。
- 查部署現況或變更共用設定，依[伺服器文件定位規則](guides/service-integration.md#家用伺服器selfhost-servers)核對來源、版本及現場。這些入口不授權接入、部署或切換既有呼叫。

## 私人 HTML 交付

[工程指南](guides/engineering.md#html-交付)規定可達性、渲染與原稿。只有本次獲授權且已配置的預覽才走[私人 HTML 預覽](guides/service-integration.md#私人-html-預覽html-preview)。

## 可選：本機安裝／更新

取得已合併的來源後，按[安裝流程](docs/installation.md#一次安裝流程)預覽、核對當前雜湊、備份安裝及 check。需要 Git 和 Python 3.11+。clone、pull 或切分支都不會改變已安裝內容。

- 預設安裝核心及釘選的 Markdown 快照。加 `--with-skills` 才同步[受管清單](skills/README.md#manifest-契約)中的個人技能。
- [Superpowers](docs/installation.md#superpowers-官方插件)、[獨立學術技能](docs/academic-research-skills.md)及裝置自有技能分別核對。安裝不改模型、推理深度或其他設定，不搬技能或恢復任務。客戶端發現、既有對話重載及技能執行另驗。

## 回復

取得回復授權後，按[備份、衝突與回復](docs/installation.md#備份衝突與回復)保存現況，原子恢復選定版本、核對雜湊及重新載入。保留舊快照與備份，清理另需授權。

## 版本與驗證

1. 按[維護規則](AGENTS.md)選對檔案。歷史決策及已取代規則從[遷移記錄](docs/migration-2026-09-30.md)追溯，[原文](archive/original-2026-09-30.md)以 `8193e2c0cddbedd9a80412b761309422aed61fa6` 為基準。
2. 指南變動時，依授權先提交指南和相關文件，再用該完整 SHA 更新核心首行與遠端網址。保留指南提交的歷史。快照裡的舊核心只供追溯，不覆蓋生效核心。
3. 檢查差異、路徑及固定版本，從 repo 根目錄執行 `uv run --locked python -m unittest discover -s tests -v`。跨平台測試矩陣見 repo 的 `.github/workflows/validate.yml`。按實際 CI 結果回報，不能從本機通過推定其他平台。

## 官方載入行為參考

2026-09-30 核對的[AGENTS.md 載入方式](https://learn.chatgpt.com/docs/agent-configuration/agents-md)與[個人指示](https://learn.chatgpt.com/docs/personalize)。本機仍要核對實際檔案、override 與客戶端行為。
