# 自架服務一覽

[Momonong Home](https://momonong.me/) 是共用首頁。**開啟或分享網站請用下表的子網域**，點服務名稱即可前往。首頁與共用入口在 HP，表中列出實際執行應用或工作的主機。登入與權限依各站規則。

開發服務、改名或調整入口時，先讀[首頁卡片](../guides/service-integration.md#首頁卡片)與[自用服務的 Git 交付](../guides/engineering.md#自用服務的-git-交付)。

[公開目錄](https://momonong.me/services.json) 的 `url` 仍含供程式相容的舊路徑。不要直接複製為網站連結，也不要用服務代號猜網址。API 及上傳工具另查 [Selfhost](home-model-api-integration.md#選擇入口)、[Quota](quota-project-integration.md#交給新專案的材料) 和 [HTML Preview](../guides/service-integration.md#私人-html-預覽html-preview) 的接入說明。

## 寫作、學習與分享

| 服務 | 主機 | 可以做什麼 |
|---|---|---|
| [LaTeX Workspace](https://latex.momonong.me/) | CJScope | 用視覺化或原始碼協作編寫文件，編譯、預覽 PDF，留言及審閱修訂。沒有串接 AI。 |
| [Notes](https://notes.momonong.me/) | HP | 整理會議郵件、摘要、決議和待辦，接著寫筆記。筆記助理的文字推論由 4090 執行。 |
| [Knowledge Hub](https://knowledge-hub.momonong.me/) | HP | 閱讀論文與教材、保存進度和理解。文章追問由 4090 處理，可以回到引用段落。 |
| [Slides](https://slides.momonong.me/) | HP | 從索引找簡報、說明文件和教材，依權限開啟受保護的內容。 |
| [HTML Preview](https://html-preview.momonong.me/) | HP | 在手機或遠端瀏覽器開啟有密碼保護的互動報告，預覽預設保留七天。 |
| [Projects](https://projects.momonong.me/) | HP、CJScope | 從作品集搜尋專案並回查原文。HP 提供作品頁，CJScope 負責搜尋和文件庫。 |
| [Lately](https://lately.momonong.me/) | HP | 以閱讀密碼開啟分享的故事，可切換繁體中文與英文。 |

## 日常工具與開發服務

| 服務 | 主機 | 可以做什麼 |
|---|---|---|
| [Wisp](https://wisp.momonong.me/) | 4090 | 在個人助理對話中建立待辦、追蹤案件、確認進度和修訂文件。 |
| [Tsai-Iann IME](https://tsai-iann.momonong.me/) | 4090 | 查看知影注音的同音詞選用次數與排序，置頂常用詞或清除個別偏好。 |
| [Maker Studio](https://maker.momonong.me/) | HP | 調整零件尺寸、預覽 3D 模型，匯出 STEP 或 STL。 |
| [Receipts（PixelReceipt）](https://receipts.momonong.me/) | HP | 從收據照片辨識品項與金額，核對草稿後記錄消費。 |
| [KaChing](https://kaching.momonong.me/) | HP | 整理投資研究，回看當時的判斷和後續結果。 |
| [Quota](https://quota.momonong.me/) | HP | 查看 API 用量及剩餘配額。後端 API Quota Broker 依專案政策控管額度及派送。 |
| [Selfhost API](https://selfhost.momonong.me/) | HP、4090、DGX Spark | HP 提供試用介面、API 文件及工作查詢。4090 用 Qwen4 處理文字，DGX Spark 用 MiniMax H3 生成影片。 |

## 影音、遊戲與互動教學

| 服務 | 主機 | 可以做什麼 |
|---|---|---|
| [Practice Room](https://practice-room.momonong.me/) | HP | 在練習室分段練習唱歌、四弦 Bass 和 Breaking，回聽或慢放練習片段。 |
| [HighlightCraft](https://highlightcraft.momonong.me/) | 4090 | 上傳桌球比賽錄影，預覽和挑選好球，剪輯並下載精華影片。 |
| [ArchDuel](https://archduel.momonong.me/) | CJScope | 下載 Android 策略遊戲，核對版本及檔案指紋。遊戲在手機離線執行。 |
| [Pixel Arm Lab](https://pixel-arm.momonong.me/) | HP | 配對 Pixel 後用手機的移動與轉向操控虛擬手臂，也能用鍵盤練習夾取。 |
| [Repair Atlas](https://repair-atlas.momonong.me/) | HP | 旋轉、剖開及拆解家電的 3D 模型，查看零件與運作原理。 |
| [K.O.3an Guo Guide](https://ko3anguo.momonong.me/) | HP | 用繁中、越南語或英文查閱《終極三國》前作、時空關係與角色分身。 |

## 其他入口與狀態

- **Momonong Console** 在 HP 和 CJScope 的主機終端顯示資源使用與服務狀態。它沒有獨立的首頁服務卡。
- **OrderFlow** 維持暫停，府城已移出家用服務目錄。ASUS 主機與 DGX Spark 的舊文字推論路由都已退役。
- **LaTeX Workspace** 自 `e77ffa7` 版起可用使用者名稱登入，信箱選填。可限時邀請訪客閱讀或審閱指定的一版並隨時撤銷邀請，也可複製變更及比較相鄰版本的文字。

2026-12-29 核對 19 個子網域的匿名 HTTPS 回應。2026-12-30 依公開目錄補上第 20 項 Maker Studio，子網域要求登入。未驗證登入後功能。查即時可用性、接入、搬移或部署前，依[服務指南](../guides/service-integration.md)核對最新契約、現場與授權。
