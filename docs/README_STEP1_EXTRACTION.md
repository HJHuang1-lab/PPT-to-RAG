# 步驟 1：格式解析與多源提取 (`extractor.py`)

## 📌 步驟目標
步驟 1 的核心目標為**格式解析**（Format Parsing）。本步驟旨在讀取原始的、半結構化的簡報投影片檔案（`.pptx`），系統化地將形狀文字框（Shapes）、表格（Tables）以及講者備忘錄（Speaker Notes）提取出來，轉換為乾淨且結構化的 Markdown 程式碼區塊，並將其與唯一的投影片索引錨點（Slide Anchor）進行對齊繫結。

---

## ⚖️ RFC 2119 符合性限制指引

### 1. 投影片邊界完整性 (Slide Boundary Integrity)
*   投影片索引（Slide Index）**MUST** 作為資料提取與存放的獨立邏輯邊界。
*   在本步驟的提取階段中，**MUST NOT** 將來自不同投影片的資訊進行合併、交叉混雜或提前彙整，否則將會破壞後續大語言模型推理的上下文相關性。
*   每頁投影片的輸出結構中 **MUST** 包含一個唯一的順序索引欄位 (`slide_idx`)，由起始值 $1$ 開始遞增。

### 2. 多源元素全面提取 (Multi-Source Extraction)
*   元素提取器 **MUST** 掃描並解析每頁投影片中的三個核心區域：
    1.  **形狀文字框 (Shape Text Frames)**：包含投影片標題、標準本文文字框、註釋文字、對話框及矩形結構內所含的文字。
    2.  **結構化表格 (Structural Tables)**：表格內的所有列（Rows）、欄（Columns）及儲存格單元文字。
    3.  **講者備忘錄 (Speaker Notes)**：隱藏於投影片下方的簡報者備忘筆記以及其中所記錄的文件特徵元數據（Metadata）。
*   所有提取出的文字內容 **MUST** 進行前後空白字元的修剪（Trimming）。未包含任何文字內容的空字串 **MUST NOT** 被寫入至最終輸出結構中。

### 3. 原始結構順序維護 (Sequence Maintenance)
*   提取出的內容 **MUST** 嚴格維持其在簡報簡報中的原始物理排列順序。
*   表格資料 **MUST** 被轉換為易於閱讀的 Markdown 格式列，欄位之間使用豎線（` | `）字元作為分隔符號，以保證單元格之間的二維空間關聯性能夠被後續 LLM 完整理解。
*   講者備忘錄 **MUST** 與投影片本身的本文文字框內容進行物理區隔，並標註在一個明確的 Markdown 標題下方：`**[Speaker Notes / 講者備忘]**`。

---

## 🛠️ 模組設計上下文與 API 規範

`extractor.py` 模組向系統調度器（Orchestrator）提供了一個清晰且符合軟體工程實踐的 API 介面：

```python
class SlideElementExtractor:
    """負責低階 PPTX 壓縮包解析與結構化 Markdown 元素提取的工作。"""
    
    def __init__(self, pptx_path: str):
        # 實作初始化時，MUST 驗證目標檔案路徑是否存在。
        pass
        
    def extract(self) -> list[dict]:
        """
        解析所有投影片，並回傳包含結構化資料的投影片節點列表。
        
        Returns:
            list[dict]: [
                {
                    "slide_idx": 1,
                    "title": "投影片標題文字",
                    "raw_markdown": "### [Slide 1] ... \\n**[Slide Text Contents]**\\n..."
                }
            ]
        """
        pass
```

### 關鍵開發規格細節：
*   **寬螢幕座標讀取流 (Widescreen Coordinates)**：雖然在目前的 RAG schema 輸出中未硬性規定寫入形狀的絕對坐標，但解析器在讀取投影片形狀時，**SHOULD** 採用「由上至下、由左至右」的順序來遍歷 Shapes。這能確保多欄式（Multi-column）簡報排版在提取成純文字時，不會產生文字塊順序斷裂或支離破碎的問題。
*   **字型與樣式篩選**：富文字樣式（例如字型大小、顏色、粗體、斜體等）在提取時 **MAY** 被忽略，以保證字串結構的乾淨度；然而，縮排列表的層級關係（Bullet Levels）**SHOULD** 被保留，並透過在文字前方加上對應縮排空格的連字號（`- `）來代表其層級結構。
