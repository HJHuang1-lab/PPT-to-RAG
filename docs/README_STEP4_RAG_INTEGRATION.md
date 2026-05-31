# 步驟 4：RAG 記憶庫整合與投影視覺化 (`db_compiler.py`, `query_rag.py`, `render_dashboard.py`)

## 📌 步驟目標
步驟 4 的核心目標為**知識整合**（Knowledge Integration）。當簡報數據經過步驟 1 格式提取、步驟 2 語意對齊，並通過步驟 3 人機審查閘口後，本步驟將其事務性地寫入至集中的、可供檢索的 RAG JSON 知識庫中 (`extracted_memory_db.json`)。為了提供即時的數據檢索與對齊狀態查驗，本步驟亦包含了下游檢索 API 以及一個互動式網頁端 HTML 投影看板，供使用者以高度視覺化的方式檢視 PPT 數據對齊成果。

---

## ⚖️ RFC 2119 符合性限制指引

### 1. 知識編譯與原子寫入 (Compilation & Duplication Checks)
*   資料庫編譯器 **MUST** 以 UTF-8 編碼格式將資料庫寫入硬碟中，格式限定為乾淨且標準的 JSON 陣列。
*   編譯器在寫入前 **MUST** 進行排重（Deduplication）檢查，檢查鍵值為 `doc_id` 與 `source_file`：
    *   若資料庫中已存在相同簡報來源且 `doc_id` 相同的舊紀錄，編譯器 **SHOULD** 將其判定為重複資料，並使用新批准的數據進行覆寫，避免資料庫臃腫。
    *   若不重複，則將紀錄追加（Append）至 JSON 陣列末端。
*   向 `extracted_memory_db.json` 寫入數據時，**MUST** 使用覆寫安全鎖（Atomic Write Locks）或順序寫入機制，以防多條流水線同時執行時造成資料庫損毀。

### 2. 下游 RAG 檢索輔助器 (Downstream Querying Engine)
*   下游查詢工具 `query_rag.py` **MUST** 支援使用者輸入關鍵字，且 **SHOULD** 針對資料庫中的核心欄位（`root_cause`, `symptom`, `action`, `conclusion`）設計加權計分算法，以對結果進行相關度排序。
*   檢索結果 **MUST** 依照一致的結構化格式輸出至終端機中，清楚呈現匹配之投影片編號、技術節點、失效真因、採取對策與結論。

### 3. 目標圖片表單投影看板 (Template Projection Visualizer)
*   為解決簡報術語與目標圖片表單欄位名不一致的檢視痛點，看板編譯器 `render_dashboard.py` **MUST** 提取資料庫數據，並將其投影至模擬 17 個標準欄位佈局的 `dashboard.html` 中。
*   產生的網頁端看板介面中，各個被填入的欄位值 **MUST** 根據資料的來源與置信度，套用明確的顏色編碼（Color-Coded Status）：
    *   **綠色 (Direct Match)**：代表資料為直接提取、完全無歧義，或經過嚴格的本體規則直接映射對齊。
    *   **橘色 (Logical Inference)**：代表資料在簡報中缺失，係由 aligner.py 良率學科推理引擎自動補齊。
    *   **藍色 (Human Verified)**：代表置信度較低，但經過工程師在步驟 3 的人機審查介面中進行了編輯修改與批准。
    *   **紅色 (Empty Field - N/A)**：代表簡報並未記錄此欄位，且 AI 無法推論，這能提醒工程師該簡報存在數據漏洞。

---

## 📊 網頁看板視覺與體驗標準 (Premium Visual Standards)

輸出的 `dashboard.html` 看板 **MUST** 遵循高品質的現代網頁設計美學，避免陽春、粗糙的佈局：
*   **優雅字型**：字型 **MUST** 捨棄瀏覽器預設字型，改為導入現代且具科技感的 Google Fonts 字體（如 *Inter* 與 *Outfit*），並在中文上使用高品質的微軟正黑體或 Noto Sans TC。
*   **視覺風格**：採用高端的**深色極簡主題** (`background: #0f172a`)，並在主容器上套用**毛玻璃效果** (`backdrop-filter: blur(16px)`) 與極薄的透明白邊框，呈現極具現代感的 Glassmorphism 設計。
*   **微動畫與互動 (Micro-Animations)**：所有的欄位卡片與投影片選擇按鈕，在 Hover 狀態下 **MUST** 具有平滑的位移懸浮動畫 (`transform: translateY(-2px)`) 與柔和的外發光陰影 (Box-glow)，提升人機介面的互動回饋。
*   **佈局對應**：網頁應採左右分欄（Split Column Layout）或網格佈局：
    *   *左分欄*：顯示本步驟提取的原始投影片 Markdown 文字與備忘錄結構。
    *   *右分欄*：顯示編譯後的 **17 個目標圖片表單投影欄位**，並搭配對應的彩色標籤，讓工程師能瞬間洞察 PPT 至目標表單的投影對應地圖。
*   **響應式響應 (Responsive Grid)**：看板 CSS **MUST** 基於 Flexbox 或 CSS Grid 進行響應式設計，確保在寬螢幕顯示器、筆記型電腦或行動裝置上皆能獲得完美的渲染佈局。
