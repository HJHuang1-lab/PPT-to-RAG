# PowerPoint 轉 RAG 知識編譯引擎 (主說明文件)

歡迎使用 **PowerPoint 轉 RAG 知識編譯引擎** (PPT-to-RAG)。本專案實作了**「四步方法論：從格式到整合」**（Four-Step Methodology: From Format to Integration），系統化地解析原始、半結構化的 PowerPoint (.pptx) 工程簡報，並將其編譯為高保真度、機器可讀且符合 Schema 架構對齊的 RAG 知識庫。

---

## 🛠️ 系統架構與資料夾佈局

本專案依照四個步驟的模組化邊界進行建構，以確保職責分離、易於測試以及高效率的流水線吞吐量。

```
E:\Python檔案\PPT to RAG\
├── docs/                               # 📚 RFC 2119 步驟詳細說明文件 (繁體中文版)
│   ├── README.md                       # 📄 [本檔案] 系統主說明文件
│   ├── README_STEP1_EXTRACTION.md      # 📄 步驟 1：原始元素解析提取指南
│   ├── README_STEP2_SEMANTIC_MAPPING.md# 📄 步驟 2：語意對齊與學科推理指南
│   ├── README_STEP3_HUMAN_IN_THE_LOOP.md# 📄 步驟 3：人機協同審查閘口指南
│   └── README_STEP4_RAG_INTEGRATION.md # 📄 步驟 4：RAG 記憶庫編譯與投影指南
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

## 📖 四步方法論 (The Four-Step Methodology)

本流水線旨在填補版面密集的簡報投影片與大語言模型 (LLM) 及下游 RAG 應用所需語意上下文之間的鴻溝：

1.  **步驟 1：格式解析與多源提取 (`extractor.py`)** [MUST]
    *   *核心概念*：自原始簡報檔案中提取非結構化資訊（形狀文字、項目符號列表、結構化表格、講者備忘錄），並維持投影片索引編號與結構化錨點。
    *   *規範指引*：投影片邊界 **MUST** 作為獨立的資料區隔，以維持上下文完整性。
2.  **步驟 2：語意翻譯與對齊 (`aligner.py`)** [MUST]
    *   *核心概念*：使用可自訂的同義詞字典 (`mapping_ontology.json`) 與深度的半導體領域推理（透過 Gemini Pro/Flash），消除簡報撰寫人員的術語差異（例如將投影片中的 *fail mode* 或 *symptom* 對齊至標準目標表單的 *root_cause* 或 *defect_signature*）。
    *   *規範指引*：系統 **MUST** 動態解析同義詞，且 **SHOULD** 根據上下文線索，利用邏輯工程規則推論缺失的欄位（例如：若提及反應腔體名稱，則自動推論其製程步驟）。
3.  **步驟 3：人機協同審查閘口 (`hitl.py`)** [MUST]
    *   *核心概念*：攔截低置信度（Confidence Score）或含有大量推論資訊的紀錄。發送 Windows 系統層級的警告通知（NotifyIcon 氣泡通知），並引導工程師進入命令列互動決策介面。
    *   *規範指引*：凡是置信度分數低於 $0.80$ 的提取紀錄 **MUST** 被攔截。在寫入資料庫前，工程師 **MUST** 被提示進行 *Approve (批准)*、*Edit (編輯)* 或 *Reject (拒絕)* 決策。
4.  **步驟 4：RAG 編譯與投影 (`db_compiler.py`, `render_dashboard.py`)** [MUST]
    *   *核心概念*：將經審核批准的物件寫入整合至 `extracted_memory_db.json`，並將其投影至一個模擬目標表單欄位的**互動式 HTML 投影看板**。
    *   *規範指引*：編譯輸出 **MUST** 符合嚴格且乾淨的 JSON 結構規範，且 **SHOULD** 提供下游高效檢索的能力。

---

## 🚦 快速開始與系統診斷

### 環境準備
請確保您的環境中已安裝必要的 Python 套件：
```powershell
pip install python-pptx google-generativeai
```

### 1. 配置 API 金鑰 [MUST]
若要啟用 AI 語意對齊與推理引擎，您 **MUST** 將您的 Gemini API 金鑰導出至環境變數中：
```powershell
$env:GEMINI_API_KEY="您的_API_金鑰_在此"
```
*備註：若未偵測到 API 金鑰，引擎 **SHOULD** 自動無縫降級至本地正則表達式 (Regex) 關鍵字對齊系統。*

### 2. 生成診斷測試投影片 [MAY]
您 **MAY** 編譯一個包含典型工程良率分析內容的模擬 PowerPoint 簡報，以驗證本機環境是否正常運作：
```powershell
python create_mock_pptx.py
```

### 3. 執行流水線調度器 [MUST]
處理投影片簡報並將其編譯寫入 RAG 系統：
```powershell
python main.py mock_test_slide.pptx
```

### 4. 檢索 RAG 知識庫 [MAY]
您 **MAY** 透過關鍵字或語意，直接對已編譯的 RAG 知識庫進行快速查詢：
```powershell
python query_rag.py --query "plasma damage"
```

### 5. 渲染投影看板 [MAY]
在瀏覽器中生成互動式的可視化對齊投影看板：
```powershell
python render_dashboard.py
```
*在任何瀏覽器中開啟產生的 `dashboard.html` 即可直觀地檢視簡報文字如何精準對齊至目標欄位中。*

---

## ⚖️ 符合性動詞說明 (RFC 2119)
本專案文件中的指令使用以下嚴格定義的術語：
*   **MUST / REQUIRED (必須)**：此關鍵字代表該項目為軟體規格的絕對硬性要求。
*   **MUST NOT (絕不允許)**：此關鍵字代表軟體規格的絕對禁止事項。
*   **SHOULD / RECOMMENDED (應當/建議)**：代表在特定情況下可能會有忽視此項目的合理原因，但忽視前必須完全理解其所帶來的潛在影響。
*   **MAY / OPTIONAL (可以/選用)**：代表該項目完全屬於選用性質，允許實作上的靈活性。
