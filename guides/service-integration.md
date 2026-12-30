# 共用服務與運算資源入口

查詢自架服務的網站、用途或主機，先看同版[自架服務一覽](../docs/selfhost-services.md)。清單隨指南快照安裝。查核現況或操作服務時，接著依下列對應章節核對來源。

只在任務涉及下列服務或運算資源時讀取。這份指南保存跨專案的安全界線及文件路由；endpoint、主機清單、SSH、網路、部署設定與操作流程，以各來源 repo 的契約及當次現場核對為準。這些規則不授權連線、部署、提交計算或修改共用服務。

## 本機模型：selfhost-models

- 只有使用者要求本機模型，或專案已決定採用 selfhost-models 時接入；不要因指南存在就替每個專案接模型。
- 跨主機呼叫家用 GPU、比較不同模型或產生影片，先讀[家用模型 API 接入](../docs/home-model-api-integration.md)。依應用的資料政策選擇家庭共用入口或已授權的私有路徑，從應用實際執行的位置驗證。
- 應用要經共用 Quota HTTPS 使用本地或雲端模型時，先讀下方 [Quota 入口](#api-配額與供應商路由api-quota-broker)與[共用接入說明](../docs/quota-project-integration.md)；本節是直接整合 selfhost-models 的契約，不以其 worker 憑證取代專案 token。
- 直接接入同機模型執行端時，優先用已指定／登錄位置，否則按 [工程指南](engineering.md) 解析 `<projects-root>/selfhost-models`；先讀 `docs/client-integration.md`。
- 本機文件不可讀時，可讀 [遠端接入契約](https://github.com/momonong/selfhost-models/blob/main/docs/client-integration.md)；遠端版本不代表本機部署，仍須核對。
- 依所選入口的契約核對位址、認證、就緒與模型清單。同機執行端有 `/health/ready` 和 `/v1/models`；家庭共用入口以已認證的模型清單及有界推論核對。使用實際 model ID 和已宣告的能力。
- 專用 API key 由維護者依該入口契約私下配置。採既有同機檔案方式時，按服務擁有者指定的實際路徑讀取。不得輸出到原始碼、Git、聊天或日誌。
- 不能假設開發電腦已部署；找不到服務不自行安裝、啟動或複製部署。依目前 OS、主機、容器／WSL／VM 的網路確認 localhost，不猜跨環境位址。
- 接入不代表可改共用模型服務；部署、重啟、切 backend、GPU 使用、網路／認證調整及對外開放須核對當次授權及其他工作的影響。不自行開 LAN／公網，也不假設跨容器可連。
- 超出範圍由原目標對話向使用者確認，不預設跨對話決策鏈。

## API 配額與供應商路由：api-quota-broker

- 自用／自架應用需要共用雲端或本地模型 API、配額管理或供應商路由時，先評估既有 `api-quota-broker` 與需求是否相符；不因入口存在就替換現有整合。它是應用後端的共用服務，不是 agy 等開發 task 執行者，也不自動代理 Codex 的模型請求。
- 新接入先讀[共用接入說明與固定版完整手冊索引](../docs/quota-project-integration.md)，再讀 Broker 同版 `README.md`、`docs/developer-api.md` 及必要範例／契約。完整 SDK／API／維運手冊只在 Broker 維護；Playbook 不配送 SDK、token、模型或服務，也不套用參考 repo 的角色規則到接入專案。
- 按 [工程指南](engineering.md) 定位已指定／登錄的 Broker repo 並確認來源為 `momonong/api-quota-broker`；可用 `git show` 讀固定版本，不採 dirty 工作樹。接入計畫已指定 commit 時沿用；新接入以共用說明記錄的已合併 SHA 為起點，更新時先核對可信遠端及差異，記錄完整 SHA、路徑與日期，同階段沿用。無本機副本就讀索引的固定 GitHub 版本；缺少必要全文只暫停相依操作，不自行 clone。Playbook 的 `guides-commit` 不會自動更新外部 Broker 版本。
- SDK 2.0.0 `ProjectClient` 是 project-scoped HTTPS／OHTTP，使用各專案自己的 token、可信公開 profile 與持久 trust state；新 token 由管理端登錄 project／policy／limits 後私人發放，沒有自助申領。一般 scope、申請資料、安裝材料、可信 profile 與狀態保護依共用說明及 Broker 主手冊核對；不把網站密碼、Owner／legacy token、provider key 或 worker key 當成專案憑證。秘密不進前端、Git、聊天或日誌。
- 敏感專案由伺服器鎖 `local_only` 並要求加密；離線、OOM、滿載、timeout／unknown 不改送雲端。`cloud_only` 須專案及資料獲准，SDK 加密到 HP 後，HP 仍會向 provider 提供必要明文；沒有 `auto`。HP／worker 是可信明文端點，Cloudflare 可見 metadata；應用 log／telemetry 也須符合資料界線。詳細政策與信任復原依同版手冊，不刪 trust state 或改 policy 當重試。
- 新版具專案／scope 隔離；`docs/developer-api-legacy.md` 保留舊 SDK／明文 JSON，`docs/client-integration.md` 保留直接 Gateway／legacy 共用 token。**沒有專案 ACL 的限制只適用舊共用憑證**，不得套到新版 project API，也不將舊明文範例用於敏感 token／內容；沒有自動 legacy fallback。
- Broker 有自己的契約，不能只改 OpenAI／Gemini／Node 或代理框架的 base URL。原應用需核對 adapter、輸入輸出／scope、結果期限與錯誤映射；支援平台及本地能力以固定手冊與驗收範圍為準，不因文件存在宣稱已部署、全部模型可用或應用已接入。endpoint／credential／現場狀態仍依契約及當次授權核對，localhost 按主機／容器解析。
- 提交前持久保存原 request key、政策與工作關聯；catalog／explain 不推論，run／submit 會執行。timeout／unknown／404 先沿 status／wait／result 查原工作，不換 key、endpoint、instance 或供應商重送，不自行開付費 fallback；cancel 不等於停止。區分執行成功、答案完整性與用量結算；配額及免費資格須核對現況，不把 catalog／usage 當即時官方餘額。
- 核對配額網站時，分別驗證入口與登入保護、內部 Broker 與帳本，以及已授權的供應商呼叫。遷移前依 Broker 契約對帳原帳本、佇列及未確認請求。原帳本無法取得時，保留歷史缺口及原工作狀態。由使用者決定是否另開新帳本，再依部署與派送各自的授權範圍處理。
- 原應用目標對話負責 adapter、fixture、有限 live 驗收及直接回報使用者，先完成離線契約驗證，再依已授權資料／資源範圍呼叫服務。接入不授權修改 Broker、帳號／模型配置、worker、網路、部署或重啟；涉及共用主機另讀本指南的伺服器章節。Broker 維運與應用整合分別驗收，未完成的應用（含 Calcifer、OrderFlow）不因文件發布視為已接入。

## 私人 HTML 預覽：html-preview

- 只處理本次已獲授權產生並作私人預覽交付的一個明確 HTML 成品；不掃描 repo、歷史文件或聊天，不批次上傳其他私人資料。原授權已涵蓋本次標準交付，且既有客戶端與通道已配置可用時直接完成，不逐份重問；普通生成 HTML 的要求不等於永久或無範圍的上傳授權。
- 先讀[固定接入契約](https://github.com/momonong/html-preview/blob/13d83daac04b7a47a6c2ed1046242f89d51373f9/docs/client-integration.md)全文；本次正式引用來源為 `momonong/html-preview` commit `13d83daac04b7a47a6c2ed1046242f89d51373f9`。有已指定／登錄的本機 repo 時，可用 `git show` 讀同一 SHA 的 `docs/client-integration.md`，不採工作樹草稿或 main 取代；缺少必要契約或執行端客戶端不相容時回報，不自行 clone、安裝或切換來源。後續更新契約須核對差異並記錄所用版本；playbook 的 `guides-commit` 不固定外部 repo。
- **瀏覽與交付**使用 [HTML Preview](https://html-preview.momonong.me/)。成功後以客戶端驗證過的有效收據中的 `document_id` 組成 `https://html-preview.momonong.me/p/<document_id>`，核對該連結與期限後交付。不要用 operation ID 代替文件 ID，也不改寫原收據。
- **上傳及查詢 operation** 沿用固定版客戶端要求的 `https://momonong.me/html-preview` 和私人設定。客戶端拒絕轉址，並用原 base URL 識別收據，不得換成瀏覽器入口。不需要 SSH、重新部署、改 Caddy 或 sudo。credential 依契約從私人設定檔安全讀取，不進參數、URL、前端、指示詞、聊天或日誌；uploader token 只可上傳及查原 operation，瀏覽器預覽／下載另用獨立密碼，不以 uploader 權限讀取或刪除內容。共用主機或部署變更仍依下方伺服器章節及當次授權。
- 保留本機原稿與 operation 收據；未知結果先查原 operation，只在契約明確確認未知 key 時用同一 key 重試。不能刪收據、改 UUID、換入口或掃檔重傳來規避未知結果；額外新文件不冒充重試。容量或上傳失敗時保留原稿及收據，回報實際狀態，不刪其他未到期文件騰額。
- 初始期限為成功上傳後七天；使用者按提前到期按鈕後為 `min(current_expiry, server_now + 300s)`，重按不延長。到期讀取立即拒絕、服務端持久化計時及清理只移除線上副本，不刪本機原稿，不依賴 Codex Goal 或排程。限制與錯誤語義由服務契約維護，不在本指南複製命令或部署設定。
- 先取得網址與到期時間，再按[工程指南](engineering.md#html-交付)核對瀏覽器渲染及必要互動，交付連結、期限與原稿位置；上傳成功不等於使用者裝置可達或人工接受。獨立 HTML 受 opaque sandbox 與 CSP 限制，不為外部資源、儲存或其他相容性放寬隔離；沿用舊同源入口時仍須信任同源的其他應用，Cookie Path 不是同源 XSS 邊界。完整限制與當次部署證據依固定契約的同版本 README／安全文件核對，歷史驗收不取代新版本或裝置的實測。

## 國網訓練：selfhost-models

涉及國網／NCHC／Nano5 訓練、研究 smoke 或其 Slurm 工作準備時，先讀研究 repo 自身的 `AGENTS.md`、README 與訓練入口，再按以下方式取得參考文件。一般本機訓練或其他 Slurm 叢集不自動套用 Nano5 規則。

- 優先使用已指定／登錄的 `selfhost-models` 位置，其次依 [工程指南](engineering.md) 查 `PROJECTS_ROOT`；未設定時只核對原生主目錄下的 `projects/selfhost-models` 候選。明確指定位置無效時回報，不另猜副本、不掃全磁碟、不自行 clone 或安裝。
- 核對來源為 `momonong/selfhost-models`，先讀 `docs/nchc-codex.md` 與其指定的 `examples/nchc-smoke/README.md`；個人歷史操作依該指南再讀 `docs/nchc-personal.md`。它們是國網入口，推論用的 `docs/client-integration.md` 不能替代訓練指南。不要將參考 repo 的 `AGENTS.md` 套用到研究 repo。
- 參考版以研究計畫已指定的 commit 為準；尚未指定時，核對本機 HEAD 並從該 commit 讀取文件，記錄完整 SHA、相對路徑與查閱日期。工作樹草稿不冒充已提交版本，不為讀指南切分支、pull 或覆寫修改。
- 沒有可用本機副本時，可用 GitHub 唯讀工具從 [國網指南入口](https://github.com/momonong/selfhost-models/blob/main/docs/nchc-codex.md) 定位，再解析所用 commit 並讀取該版本的完整文件及相關引用。不能確認版本或取得必要全文時，明說缺項，只暫停依賴它的操作；不憑搜尋摘要或聊天記憶補齊。
- 本 playbook 的 `guides-commit` 只固定本 repo 的指南，不固定外部服務 repo。國網參考 commit 由代理記入研究計畫／交接，同一 run 沿用；更新參考版時核對差異及其對既有計畫的影響，不悄悄改成 latest，也不要求使用者手改全域指示詞中的版本。
- `selfhost-models` 保存可重用操作方法與證據；研究程式、環境鎖檔、傳輸清單、Slurm 腳本、資源／費用上限、job ID 與結果紀錄留在原研究 repo 的既有結構。大型或受限資產依該專案政策保存，不因紀錄需求納入 Git。本 playbook 只維護入口與共通界線，不複製整份操作筆記或帳號設定。
- 先在已授權研究範圍內完成離線準備，再依來源指南及當次授權進行唯讀 preflight、短 GPU／研究 smoke 與完整訓練。讀文件不授權登入、傳輸、安裝遠端環境、提交 job 或使用額度；已有明確操作與資源範圍的授權就直接推進，不逐條重問。密碼／OTP 由使用者透過正式認證介面輸入，不交給代理保存。
- account、partition、配額、費用、環境與資料保留條件須在實際使用時依官方文件及已授權的現場核對確認；個人歷史值不是通用預設。區分 CPU 流程 smoke、實際 GPU 計算、完整訓練與研究品質證據，不把既有樣本成功視為新研究環境已驗收。
- 原研究目標對話負責執行與直接回報使用者；引用文件不把工作移交 selfhost-models 對話，也不自動授權修改該 repo、啟用 UI 或擴充共用平台。

## 首頁卡片

從應用 repo 開發 momonong.me 自用服務，或直接改首頁時，先核對服務識別碼、用途與入口是否受影響。新增服務先確認是否列入首頁，私用或尚未公開的服務不自行上架。新增、改名或更動卡片時，依[家用伺服器契約](#家用伺服器selfhost-servers)核對目錄與首頁來源。例行維護若不影響卡片，不順帶改首頁或其他服務。

- **標題全英文**。採已確認的英文名稱，保留品牌大小寫、數字與符號。保留繁中說明及站內語言。對照實際顯示標題，不把[服務一覽](../docs/selfhost-services.md)的中文別名直接當卡片標題。
- **圖示專屬且能辨識用途**。以核心功能或品牌意象設計，對齊相鄰卡片的構圖、線條、配色與視覺大小。核對服務識別碼對應的實際圖稿，避免通用預設圖、破圖或沿用其他服務圖示。分頁圖示（favicon）與卡片圖示分開驗證。
- **核對使用者看到的結果**。在桌機與手機寬度檢查首頁實際渲染，對照截圖確認標題、換行、圖示比例與清晰度，檢查卡片連結指向已核對的服務子網域。保留其他卡片與相容路徑。預覽與正式首頁分開記錄，獲准部署後再核對正式頁面及點擊結果，未驗證部分明列。

在 `selfhost-servers` 依 `docs/service-catalog.md` 用 `node scripts/check-home-cards.mjs` 檢查候選公開目錄，再驗實際畫面。各 repo 按[自用服務的 Git 交付](engineering.md#自用服務的-git-交付)收尾。修改正式目錄、上架與部署另需授權。

## 家用伺服器：selfhost-servers

查核或操作家用伺服器（含 HP、CJScope、4090、DGX Spark 與已退役的 ASUS）、momonong.me、Cloudflare Tunnel 或 Caddy 時，依[工程路徑規則](engineering.md#路徑與執行環境)定位 `selfhost-servers`，已指定／登錄位置優先。先核對來源為 `momonong/selfhost-servers`、HEAD／分支與 Git 狀態，必要時用 `git worktree list`。位置不等於文件版本；工作樹乾淨或名為 `main` 也不證明文件最新。

- 任務已指定固定契約／commit 時沿用；未指定時，向可信遠端核對預設分支及最新已合併的完整 SHA，不將本機追蹤 ref 當成最新證據。在當次權限內可讀遠端 ref、取得必要 Git 物件；缺少網路、物件或必要全文時，標明最後可查證版本與缺項，不宣稱最新，只暫停相依操作。
- 記錄所選完整 SHA、來源與查閱日期，同一階段固定使用；從該 SHA 先讀完整 `AGENTS.md`、`README.md`，再依任務讀 `docs/infrastructure.md`、`docs/operations.md`、`config/Caddyfile` 及相關日期化紀錄，相對引用也按同版解析。優先用 `git show`，不必切工作樹；確需另一工作樹時，只用 Git 列出的既有可用同 repo 工作樹讀同一 SHA，不自建副本或按資料夾名稱／時間挑選。無本機副本時，可用 GitHub 唯讀工具確認 repo／ref 後讀固定 SHA 的完整文件及引用。
- 這是外部共用文件查閱規則，不接管該 repo 的其他任務。不為讀文件切分支、pull、stash、reset、clean，或覆寫、合併、提交未提交草稿、移除 worktree；必要時另讀當前 checkout 的本地規則以辨識限制，不以草稿冒充已發布來源。
- 此 repo 是主機清單、SSH、資源、網路拓樸、服務設定及操作流程的共同來源；其他專案引用，不各自維護副本。最新文件不代表已部署；服務及共用設定變更仍須依下方現場核對與當次授權，不假設文件或部署存在。
- 遷移或退役時，從 `docs/operations.md` 找適用的現況紀錄，再核對實際在役主機、後端和公開目錄。舊主機角色、轉發、部署包及收據保留供追溯。使用者暫停的服務、排程或資料救援維持暫停，恢復須有後續授權。
- 部署／維運前，依上述固定版本讀 `docs/two-host-deployment.md` 的能力矩陣、唯讀 preflight 與操作界線。Doppler 憑證取得範圍、SSH／API 通道能力、當次使用者授權及 Codex 沙箱／正式批准分別核對，任一層不代表其他層已允許；具體 scope 與 root gate 由該契約維護。
- 已授權且既有受限通道涵蓋的日常操作，完成 preflight 後直接執行、驗證及回報，不例行要求使用者貼指令或輸入 sudo。失敗先核對實際執行端的 CLI／版本、憑證與金鑰位置、主機／路徑及通道，可修正同一授權範圍內的既有金鑰選擇；區分憑證取得、連線／認證、通道 scope、使用者授權與沙箱／正式批准，不籠統回報「沒權限」。Doppler／受限通道失敗不改用管理身分或快取 fallback，不繞過實際存取控制／正式批准拒絕；不輸出秘密。
- 2026-09-30 原始規則確認的入口約束是 Cloudflare Tunnel → HP Caddy → 應用；momonong.me 根路徑保留首頁。這是需保留／查證的架構約束，不是本指南對現場部署的健康證明。

## 責任與協調

- 各應用的原目標對話負責已授權部署，自行讀共用文件、連線目標、驗證與回報。selfhost-servers 對話不是固定部署窗口或常駐佇列，只接使用者直接指定或明確轉交的工作。
- 已授權部署範圍內，原目標對話可作必要 Caddy 路由及 selfhost-servers 設定／文件更新；不因跨 repo 另建任務。但共用入口、服務重啟等仍需確認是當次授權的一部分。
- 只有同時修改相同設定、占用資源或持有必要資訊時才跨對話協調；不因此移交整個部署責任。
- 只有核對出操作超出既有受限通道 scope，才依當次授權準備最小 root gate，列明固定動作、範圍、審查指令、預期結果、回復與驗證方式；不新增通用 sudo。必要人工認證／Cloudflare 操作由原目標對話備妥相同審查資訊，工具批准走正式機制並說明最少步驟，不要求換對話傳話。

## 現場核對與變更

- Ubuntu 4090 桌機、HP、ASUS 與其他主機是不同環境；操作前核對主機、使用者、cwd，SSH 用文件中已核對的別名。localhost、port 與路徑依執行環境解析。
- 新增服務前核對目標資源、程序、port、資料、啟動方式與可達性；沿用現有入口，不重建 Tunnel、加裝另一套代理或占用既有 port。
- 服務網站以[已核對的子網域](../docs/selfhost-services.md)為準，根網域保留共用首頁。新增網站優先規劃獨立子網域，先按 `selfhost-servers` 的 `docs/operations.md` 查現役映射，未授權不改公開 URL。
- 分別核對公開網址、內部掛載前綴、靜態資源、API、轉址、Origin、Cookie 及 WebSocket。瀏覽器導覽的轉址不保證適用於 SDK、webhook 或上傳器。保留契約要求的主機與路徑。
- 公開服務、應用登入與私人管理介面分別依需求設定；不為單一服務限制整個共用網域，或解除既有保護。
- 分別核對瀏覽器→Cloudflare、Tunnel→入口、入口→後端的連線與加密；外部 HTTPS 不證明跨主機內網已加密。
- 改共用設定前比對 repo 與現場，保留可回復版本，核對其他服務及同時編輯；只改本專案必要部分，保留首頁與其他路由，不覆寫別人的成果。
- Caddy 先驗證再載入，優先 reload；驗證失敗不切流量。常駐服務用 systemd 或專案既定方式，不能把前景測試當正式部署。
- 驗證包含後端健康、經 Caddy 路由、外部 HTTPS、存取控制及受影響既有服務。歷史設定／紀錄不能代替現在狀態。
- 完成後由原目標對話同步 selfhost-servers 的受影響設定及文件，記錄日期、環境、結果、待確認，區分預定、已部署與已驗證。
- Token、私鑰、密碼、認證 hash 不進 Git／聊天／日誌；避免輸出含憑證的完整啟動參數或設定。文件只存必要位置與安全取得方式。
- 兩個 repo 的 Git 交付按[工程指南](engineering.md#自用服務的-git-交付)逐庫核對。部署、DNS／Tunnel／Caddy、對外開放、重啟與清理另依當次授權。使用共用設施不取得其他主機／服務權限。超出範圍交原專案決策路徑，不自動轉交 selfhost-servers 對話。
- 分別報告應用 repo、selfhost-servers repo 與現場部署的提交／PR／合併／推送／清理及驗證狀態。
