# 步驟 2：語意對齊與學科推理 (`aligner.py`)

## 📌 步驟目標
步驟 2 的核心目標為**語意對齊**（Semantic Alignment）。由於每位工程師在撰寫投影片時使用的詞彙並不統一（例如在描述同一個失效點時，可能混用 *symptom*, *WAT drift*, *fail mode*, *crack* 等字眼），本步驟的任務是建立一個多樣化的映射規則引擎，使用結構化本體同義詞字典 (`mapping_ontology.json`) 以及大語言模型 (LLM) 的半導體學科推理能力，將簡報內容精準映射至統一的 17 個標準資料庫欄位中。

---

## ⚖️ RFC 2119 符合性限制指引

### 1. 術語同義詞對齊與解析 (Vocabulary Alignment)
*   對齊引擎 **MUST** 根據 `mapping_ontology.json` 中配置的同義詞別名，自動解析並對應相異的字詞。
*   若投影片內容出現 "Fail Mode"（失效模式）字眼，系統 **MUST** 將其內容對齊映射至標準架構中的 `root_cause`（失效真因）欄位。
*   若簡報投影片中記錄了 "Summary"（摘要）或 "Final Status"（最終狀態），引擎 **MUST** 將其對齊至標準架構中的 `conclusion`（判定結論）欄位。

### 2. 半導體學科邏輯推理 (Domain Inference Engine)
*   若投影片中未顯式寫出某個特定的目標表單欄位，語意對齊引擎 **SHOULD** 結合半導體學科知識，從上下文線索中進行邏輯推論：
    *   *步驟推理*：若 `step`（製程步驟/站點）欄位缺失，但投影片中提到 "Chamber A" 並有 "plasma power"（電漿功率）或特定的化學反應氣體流量時，系統 **SHOULD** 推論其 `step` 為 "Etch (Inferred)"。
    *   *技術節點推理*：若 `tech`（技術節點）缺失，但文字提到 "16nm"、"D1C" 或 "HBM-2E"，系統 **SHOULD** 將其推論填入 `tech` 中，如 "16nm (Inferred)"。
*   凡是經過對齊引擎推理補齊的欄位內容，其字串尾端 **MUST** 一律附加 `(Inferred)` 後綴字樣，以確保數據血緣（Data Lineage）與可追溯性。

### 3. 流水線雙引擎執行與安全降級 (Fallback Mechanism)
*   當作業系統環境變數中偵測到有效的 `GEMINI_API_KEY` 時，系統 **MUST** 優先調用 SOTA 大語言模型語意對齊引擎。
*   注入給 LLM 的 Prompt **MUST** 包含嚴格定義的 JSON 本體同義詞架構，並規定 LLM 僅能輸出純淨、可解析的 JSON 結構字串。
*   若 LLM 服務連線失敗、額度超限或環境中未配置 API 金鑰，對齊引擎 **MUST** 自動無縫降級至 `Local Regex Mapping Aligner`（本地正則對齊器）。
*   本地正則對齊器 **MUST** 讀取 `mapping_ontology.json` 內定義的所有別名，動態編譯出不區分大小寫的正則表達式，進行嚴格的比對與資料提取。

---

## ⚙️ 目標資料表架構規範 (17 個標準欄位)

對齊目標代表了工業級良率分析資料庫所採用的四層架構，用於模擬目標圖片/表單所需要填入的欄位項目：

1.  **01_basic_positioning (文件定位基礎)**：
    *   `doc_id` [MUST]：文件唯一編號（優先從內容/講者備忘提取，無則自動生成）。
    *   `source_file` [MUST]：來源簡報 `.pptx` 檔名。
    *   `source_link` [MAY]：文件於伺服器中的儲存連結或參考路徑。
    *   `owner` [SHOULD]：報告人/撰寫工程師姓名。
2.  **02_engineering_category (工程類別屬性)**：
    *   `tech` [SHOULD]：技術節點 (如 16nm, HBM)。
    *   `product` [SHOULD]：產品代號名稱 (如 HBM-2E)。
    *   `step` [SHOULD]：製程步驟/站點 (如 Metal Etch, Thin Film)。
    *   `tool` [MAY]：生產設備機台型號。
    *   `chamber` [MAY]：反應腔體代碼。
3.  **03_issue_description (異常特徵描述)**：
    *   `issue_type` [MUST]：異常問題類型分類 (如 Yield Loss, WAT, Defect)。
    *   `fail_cat` [SHOULD]：失效大類別。
    *   `symptom` [MUST]：異常症狀與詳細電性參數偏移描述。
    *   `keyword` [MAY]：關鍵字索引標籤。
4.  **04_analysis_results (失效判定與改善)**：
    *   `root_cause` [MUST]：失效真因/失效機制。
    *   `action` [MUST]：改善對策與緊急處置行動。
    *   `conclusion` [MUST]：最終判定結論。
    *   `evidence` [SHOULD]：分析影像證據（如 PFA, TEM, SEM, EDS 分析數據路徑或描述）。

---

## 🧠 置信度評估與流程路由指引

語意對齊器在處理完每頁投影片後，**MUST** 計算一個置信度分數（`confidence_score`），範圍在 $0.0 \sim 1.0$ 之間：
*   分數會根據欄位的填寫完整度進行評估。
*   若所有核心必填欄位（`doc_id`, `issue_type`, `root_cause`, `action`, `conclusion`）均提取成功且無歧義，置信度分數 **MUST** 設定在 $\ge 0.85$ 的水準。
*   若投影片內容過於破碎，導致大部分核心欄位空缺（N/A）或高度依賴學科推理，分數 **MUST** 被降低至 $0.80$ 以下，這會自動啟動步驟 3 的人機審查攔截流程。
