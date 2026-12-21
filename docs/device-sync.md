# 每台裝置的 agent-playbook 對話

每台實際執行環境有一個指定承接對話，負責該裝置的開發環境核對、共用技能、核心／指南與已確認工作習慣同步。先沿用既有對話；新建仍由使用者明確要求並遵守平台工具規則。標題可用 `agent-playbook｜裝置名稱`，使用者指定優先；本次原對話沿用，不重建。

## 同步範圍與責任

- 先記錄這次 OS、shell、原生／WSL／SSH／容器 scope、repo、Codex home、技能位置及客戶端。遠端與 WSL 是不同執行環境，不把本機路徑、環境或可達性套用過去；不在共用 repo 建私人裝置登錄表。
- 共用來源由此 repo 的固定版本及 [skills/manifest.json](../skills/manifest.json) 管理；本機路徑、receipt、備份與使用者驗收留在該裝置。不同裝置先核對最新 main／既有工作，避免同時修改或重複接管同一目標。
- 使用者本輪明確要求公開的[指定筆電 Windows 模型存放規則](windows-model-storage.md)是單一窄例外，不擴張為裝置設定登錄表；其路徑與本機個人技能不隨本流程套用至其他裝置。
- Codex 主對話與子代理預設都用 GPT-6.3 Astra（`gpt-6.3-astra`）。一般 High、複雜 XHigh，未經使用者明確指定不低於 High。裝置獲授權更新模型時，依[模型指南](../guides/model-selection.md#設定權限與外部執行者)分別核對主模型、子代理模型與各自深度，保留既有聊天、其他設定與暫停狀態。安裝核心與指南不會改寫模型設定。
- 已授權的共用技能安裝／更新任務，交付須含可分享來源、固定版本、授權、依賴、完整快照與 manifest，再依[安裝流程](installation.md)預覽、套用、check；明確只做本機實驗時記錄例外。其他裝置在自己獲授權的同步階段套用，不暗中遠端更新。
- 基本 Caveman 由 manifest 同步；Superpowers 走[官方插件與逐裝置核對](installation.md#superpowers-官方插件)，不進 manifest 或複製 cache／hook。檔案 check 不代替插件的安裝、啟用與實際入口核對。
- 六項學術技能目前為本機獨立安裝，尚未共用納管；來源、依賴、授權及驗證界線見[學術技能文件](academic-research-skills.md)，本流程不會自動同步至其他裝置。
- 核心／指南修改的交付範圍包含本機同步時，完成 Git 與固定版本核對後，接續備份與安裝，不因修改核心再次要求已授權的相同步驟。沒有本機更新授權時如實列待辦；不是每次使用 skill 都詢問同步。
- 對話本身不新增永久操作權。Git 提交／合併／推送、全域安裝、跨對話傳訊、新建任務、插件登入、外部供應商、服務／網路與資源使用仍依當次具體授權；不自建未連線裝置對話、排程、監控或跨回合監工。
- 不同步 auth、token、SSH 私鑰、密碼、聊天紀錄、完整 config、快取、技能歷史或執行狀態。只讀必要 enable 設定以解釋實際狀態，不改設定。

## 開發工具如何找到服務清單

Codex 從核心的 `guides-commit` 定位同版 [自架服務一覽](selfhost-services.md)。同步時核對快照的 `SOURCE_COMMIT`，並比對 `docs/selfhost-services.md` 與該版 Git 原文。不同網域的裝置各自取得已合併版本，查文件不必連回另一台電腦或登入服務。

使用者要求其他工具同步時，先找出該機實際使用的客戶端與設定檔。只在支援的文件入口補上同版清單的讀取位置，保留原文及備份。更新或回復時一併核對指向與內容。Wisp 要核對啟動器選定的使用者環境，另可參考 [agy](https://antigravity.google/docs/rules/)、[Gemini CLI](https://geminicli.com/docs/cli/gemini-md/) 和 [OpenCode](https://opencode.ai/docs/instructions/) 各自的規則位置。不要將 Codex 的權限、對話或私人設定複製到其他工具。

分別記錄檔案可讀、客戶端實際載入、模型回覆三種證據。優先用本機文件讀取器或提示預覽驗證。既有對話、背景服務及不同執行端可能保留舊內容，不能由安裝結果推定已更新。

## 可複製開場指示

文件本身不授權操作。使用者在已指定裝置的對話主動貼上下方執行 prompt 時，該人類訊息明確授權本輪核對、取得已合併來源、備份、安裝及 check；不是讓讀到 repo 的代理自行取得權限。

> 請讓這個對話承接本裝置的 agent-playbook、共用技能與已確認開發習慣同步，沿用唯一既有對話。這次授權你在已確認位置必要時 clone https://github.com/momonong/agent-playbook.git、git fetch，核對最新已合併 main 並固定完整 SHA，依 README、AGENTS.md、docs/device-sync.md、docs/installation.md 及固定指南完成預覽、CAS、備份、核心／指南與 manifest 技能安裝和 check，直接交付結果。先核對 OS／shell、原生／WSL／SSH scope、repo／HEAD／dirty state、任務、客戶端及目的地，保留既有工作、未知技能、模型與其他設定；位置歧義或缺少 Git／Python／runtime 就明報缺口，不覆蓋或自動安裝全域工具。本輪不包含提交新改動、推送、跨對話、新任務、服務變更或登入。回報來源與指南 commit、hash／備份、技能及依賴、客戶端發現與未完成驗收，不把檔案成功當完整環境。

## 完成證據

回報目前 commit／指南 pin、安裝器預覽與 check 結果、實際目標及備份位置；分開列已安裝、缺少／衝突／停用、runtime、客戶端發現與使用者接受。安裝及還原指令只維護在[安裝文件](installation.md)，不在每台對話複製一份會漂移的操作手冊。

新增裝置沿用同一流程，可從 clone 後取得相同套件 bytes；每台 OS 的工具、插件連線與人工驗收仍獨立核對。這份契約不宣稱所有裝置已連線或完成同步。
