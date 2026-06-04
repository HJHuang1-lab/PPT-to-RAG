# PowerPoint 轉 RAG 知識編譯引擎 (PPT-to-RAG)

本專案實作了**「四步方法論：從格式到整合」**（Four-Step Methodology: From Format to Integration），系統化地解析原始、半結構化的 PowerPoint (.pptx) 工程簡報，並將其編譯為高保真度、機器可讀且符合 Schema 架構對齊的 RAG 知識庫。

---

## 📊 系統架構與流程圖

以下是本專案的四步方法論執行與人機協同 (HITL) 審查流程：

```mermaid
graph TD
    A[原始 .pptx 簡報檔案] --> B[步驟 1: extractor.py<br>格式解析與多源提取]
    B --> C[Markdown 格式投影片節點<br>文字/表格/備忘錄]
    C --> D[步驟 2: aligner.py<br>語意翻譯與對齊]
    D --> E{偵測到 GEMINI_API_KEY?}
    E -- 有 (預設) --> F[Gemini 1.5 Flash 語意對齊與推理]
    E -- 無 --> G[本地正則表達式 Regex 對齊與推理]
    F --> H[對齊結果與信心度分數]
    G --> H
    H --> I{信心度 >= 0.80?}
    I -- 是 (自動核准) --> K[步驟 4: db_compiler.py<br>資料庫編譯與寫入]
    I -- 否 (攔截審查) --> J[步驟 3: hitl.py<br>人機協同審查閘口]
    J --> L{工程師人工決策}
    L -- A: 批准 (Approve) --> K
    L -- E: 編輯 (Edit) --> K
    L -- R: 拒絕 (Reject) --> M[捨棄該頁資料]
    K --> N[寫入並更新 extracted_memory_db.json]
    N --> O[步驟 4: render_dashboard.py<br>生成 HTML 投影看板]
    O --> P[dashboard.html<br>互動式視覺化看板]
    N --> Q[下游 RAG 檢索應用 query_rag.py]
```

---

## 🛠️ 資料夾佈局

```
E:\Python檔案\PPT to RAG\
├── docs/                               # 📚 步驟詳細說明文件 (繁體中文版)
│   ├── README.md                       # 📄 系統步驟詳細說明文件
│   ├── README_STEP1_EXTRACTION.md      # 📄 步驟 1：原始元素解析提取指南
│   ├── README_STEP2_SEMANTIC_MAPPING.md# 📄 步驟 2：語意對齊與學科推理指南
│   ├── README_STEP3_HUMAN_IN_THE_LOOP.md# 📄 步驟 3：人機協同審查閘口指南
│   └── README_STEP4_RAG_INTEGRATION.md # 📄 步驟 4：RAG 記憶庫編譯與投影指南
├── .env                                # ⚙️ 環境變數設定檔 (API 金鑰)
├── extractor.py                        # 🚀 步驟 1：原始元素提取器模組
├── aligner.py                          # 🚀 步驟 2：語意對齊器模組
├── hitl.py                             # 🚀 步驟 3：人機協同互動閘口模組
├── db_compiler.py                      # 🚀 步驟 4：RAG 資料庫編譯器模組
├── main.py                             # 🚦 系統進入點調度器 (Orchestrator)
├── query_rag.py                        # 🔍 下游 RAG 語意與關鍵字檢索引擎
├── render_dashboard.py                 # 📊 互動式 HTML 投影看板編譯器
├── mapping_ontology.json               # ⚙️ 本體同義詞 Schema 映射對齊規則
├── create_mock_pptx.py                 # 🧪 模擬簡報編譯器 (用於診斷測試)
└── extracted_memory_db.json            # 💾 最終編譯完成的結構化 RAG 資料庫
```

---

## 🚀 快速開始與執行步驟

### 1. 環境準備
請確保您的 Windows 環境中已安裝必要的 Python 套件：
```powershell
pip install python-pptx google-generativeai
```

### 2. 配置 Gemini API 金鑰
為了啟用 AI 語意對齊與半導體學科推理引擎，請在專案根目錄的 `.env` 檔案中填入您的 API 金鑰：
```env
GEMINI_API_KEY=您的_Gemini_API_Key_在此
```
*備註：若未填寫或未偵測到金鑰，系統會自動下降為本地正則表達式 (Regex) 關鍵字對齊系統。*

### 3. 生成測試簡報 (可選)
編譯一個包含典型工程良率分析內容的模擬 PowerPoint 簡報，以驗證本機環境是否正常運作：
```powershell
python create_mock_pptx.py
```

### 4. 執行流水線調度器
處理簡報並將其編譯寫入 RAG 系統：
```powershell
python main.py mock_test_slide.pptx
```
*在執行過程中，如果信心度分數低於 0.80，會觸發 Windows 氣泡通知並在終端機開啟人機協同 (HITL) 審查閘口，您可以輸入 `A` (批准)、`R` (拒絕) 或 `E` (編輯欄位)。*

### 5. 檢索 RAG 知識庫 (可選)
對已編譯的 RAG 知識庫進行快速關鍵字與語意查詢：
```powershell
python query_rag.py --query "plasma damage"
```

### 6. 生成與渲染投影看板 (可選)
生成互動式的 HTML 投影看板：
```powershell
python render_dashboard.py
```
*開啟產生的 `dashboard.html` 即可直觀檢視簡報文字如何精準對齊至目標 17 個欄位中。*
