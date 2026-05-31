import os
import sys
import json
import re
from pptx import Presentation

# Configure console to use UTF-8 to prevent encoding errors on Windows
try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

# ──────────────────────────────────────────────────────────────────────
# 🚀 PPT 轉 RAG AI 記憶庫 Pipeline 核心自動化程式
# ──────────────────────────────────────────────────────────────────────

ONTOLOGY_PATH = "mapping_ontology.json"
OUTPUT_DB_PATH = "extracted_memory_db.json"

# Load Mapping Ontology Config
def load_ontology():
    if not os.path.exists(ONTOLOGY_PATH):
        print(f"❌ 錯誤：找不到映射配置文件 {ONTOLOGY_PATH}，將使用預設規則。")
        return {}
    with open(ONTOLOGY_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

# PowerPoint Slide Parser
def parse_pptx_slides(pptx_path):
    print(f"\n📖 正在解析簡報：{pptx_path} ...")
    if not os.path.exists(pptx_path):
        print(f"❌ 錯誤：找不到檔案 {pptx_path}")
        return None
        
    prs = Presentation(pptx_path)
    slides_content = []
    
    for idx, slide in enumerate(prs.slides):
        slide_text = []
        slide_tables = []
        
        # 1. Extract text from text frames / shapes
        for shape in slide.shapes:
            if shape.has_text_frame:
                for paragraph in shape.text_frame.paragraphs:
                    p_text = paragraph.text.strip()
                    if p_text:
                        slide_text.append(p_text)
                        
            # 2. Extract text from tables
            if shape.has_table:
                table_data = []
                for r_idx, row in enumerate(shape.table.rows):
                    row_cells = [cell.text.strip() for cell in row.cells]
                    if any(row_cells):
                        table_data.append(" | ".join(row_cells))
                if table_data:
                    slide_tables.append("\n".join(table_data))
                    
        # 3. Extract speaker notes
        speaker_notes = ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            speaker_notes = slide.notes_slide.notes_text_frame.text.strip()
            
        # Combine all slide components into structured Markdown
        raw_markdown = f"### [Slide {idx + 1}] Slide Title: {slide_text[0] if slide_text else 'Untitled'}\n"
        raw_markdown += "\n**[Slide Text Contents]**:\n"
        raw_markdown += "\n".join(slide_text[1:]) if len(slide_text) > 1 else (slide_text[0] if slide_text else "No text found")
        
        if slide_tables:
            raw_markdown += "\n\n**[Tables]**:\n" + "\n".join(slide_tables)
            
        if speaker_notes:
            raw_markdown += f"\n\n**[Speaker Notes / 講者備忘]**:\n{speaker_notes}"
            
        slides_content.append({
            "slide_idx": idx + 1,
            "title": slide_text[0] if slide_text else f"Slide {idx + 1}",
            "raw_markdown": raw_markdown
        })
        
    print(f"✅ 成功解析！共讀取到 {len(slides_content)} 頁簡報。")
    return slides_content

# Local Synonyms Rule-based Regex Extractor (Perfect Resilient Fallback)
def extract_fields_locally(slide_text, ontology, filename):
    print("🤖 啟用本地 rule-based 語意抽取引擎...")
    
    # Empty schema template
    schema = {
      "01_basic_positioning": {"doc_id": f"slide_{time_id()}", "source_file": filename, "source_link": "N/A", "owner": "Unknown"},
      "02_engineering_category": {"tech": "N/A", "product": "N/A", "step": "N/A", "tool": "N/A", "chamber": "N/A"},
      "03_issue_description": {"issue_type": "N/A", "fail_cat": "N/A", "symptom": "N/A", "keyword": "N/A"},
      "04_analysis_results": {"root_cause": "N/A", "action": "N/A", "conclusion": "N/A", "evidence": "N/A"}
    }
    
    text_lower = slide_text.lower()
    
    # Process each category in ontology
    for cat_name, fields in ontology.items():
        for field_name, aliases in fields.items():
            found_val = "N/A"
            for alias in aliases:
                # Compile regex to find alias followed by a colon or separator
                pattern = r"(?i)" + re.escape(alias) + r"\s*[:：\-=]\s*([^\n\r]+)"
                match = re.search(pattern, slide_text)
                if match:
                    found_val = match.group(1).strip()
                    break
            
            # Save mapping to target schema
            if found_val != "N/A":
                schema[cat_name][field_name] = found_val
                
    # --- Local Logical Inference Engine ---
    # 1. Infer tech / step if chamber is mentioned
    if schema["02_engineering_category"]["chamber"] != "N/A":
        chm = schema["02_engineering_category"]["chamber"].lower()
        if "etch" in chm or "蝕刻" in chm:
            if schema["02_engineering_category"]["step"] == "N/A":
                schema["02_engineering_category"]["step"] = "Etch (Inferred)"
        if "cvd" in chm or "pvd" in chm or "CVD" in chm or "PVD" in chm:
            if schema["02_engineering_category"]["step"] == "N/A":
                schema["02_engineering_category"]["step"] = "Thin Film (Inferred)"
                
    # 2. Extract tech node if exists in text
    tech_patterns = [r"(\d+nm)", r"(d\d+c)", r"(hbm)"]
    for pat in tech_patterns:
        match = re.search(pat, text_lower)
        if match and schema["02_engineering_category"]["tech"] == "N/A":
            schema["02_engineering_category"]["tech"] = match.group(1).upper() + " (Inferred)"
            
    # Calculate simple confidence score based on filled fields
    filled_count = 0
    total_fields = 17
    for cat in schema.values():
        for val in cat.values():
            if val != "N/A" and "Unknown" not in str(val):
                filled_count += 1
                
    confidence_score = round(filled_count / total_fields, 2)
    return schema, confidence_score

def time_id():
    import time
    return int(time.time())

# LLM Semantic Alignment Engine (Gemini)
def extract_fields_via_gemini(slide_text, ontology, filename):
    print("🚀 啟動 Gemini SOTA 語意分析與學科推理引擎...")
    
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("⚠️ 提示：未偵測到 GEMINI_API_KEY 環境變數。將自動降級至本地 rule-based 引擎。")
        return None, 0.0
        
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        prompt = f"""
你是一個頂尖的半導體良率分析工程師與數據編譯器。
你的任務是將以下的 PPT 單頁內容，依照給定的【映射對齊字典 (Ontology Synonyms)】進行高精度抽取與語法推理，對應到目標的 4 大類數據結構中。

【映射對齊字典 (Ontology Synonyms)】:
{json.dumps(ontology, ensure_ascii=False, indent=2)}

【原始 PPT 單頁 Markdown 內容】:
{slide_text}

【報告來源檔案】: {filename}

【強制執行規範 (MUST / SHOULD)】:
1. 輸出格式必須是純 JSON，不要任何 Markdown 程式碼區塊（如 ```json）。
2. 在尋找對應欄位時，必須依據 Ontology Synonyms 的別名。例如：若簡報中出現 "Fail Mode: crack on silicon"，"fail mode" 是 "root_cause" 的別名，因此應將 `root_cause` 設為 "crack on silicon"。
3. 【工程語意推理機制 (Inference Engine)】：如果 `step`（站點）缺失，但內容提到 `Chamber A` 且有 `plasma` 或 `poly-etch`，請推論其 `step` 為 "Etch"、`tool` 為 "Etcher"；如果提到 `conclusion` 缺失，但有 `Summary` 或結論性描述，請進行邏輯推理補齊。任何推論出的內容請在文字後標註 "(Inferred)"。
4. 計算本頁抽取的 `confidence_score` (0.0 到 1.0)。若 17 個欄位中，必填欄位 (doc_id, tech, product, issue_type, root_cause) 均被填寫且語法明確，信心度應在 0.8 以上。

【輸出 JSON Schema 結構格式】:
{{
  "01_basic_positioning": {{
    "doc_id": "請自動生成唯一的 Doc ID，或從內容提取",
    "source_file": "來源檔案名稱",
    "source_link": "N/A 或簡報中提及的路徑",
    "owner": "撰寫者/責任工程師名字，若無則填 Unknown"
  }},
  "02_engineering_category": {{
    "tech": "製程技術 (如 16nm, HBM)",
    "product": "產品型號",
    "step": "製程步驟 (如 Etch, Thin Film)",
    "tool": "機台名稱",
    "chamber": "腔體代碼"
  }},
  "03_issue_description": {{
    "issue_type": "異常類型 (如 Particle, Yield, WAT)",
    "fail_cat": "不良類別",
    "symptom": "異常症狀與電性描述",
    "keyword": "關鍵字/標籤"
  }},
  "04_analysis_results": {{
    "root_cause": "失效真因",
    "action": "改善對策",
    "conclusion": "結論/判定結果",
    "evidence": "證據數據 (如 PFA 報告、SEM 照)"
  }},
  "confidence_score": 0.95
}}
"""
        response = model.generate_content(prompt)
        # Clean response text to ensure parseable JSON
        clean_text = response.text.strip()
        if clean_text.startswith("```json"):
            clean_text = clean_text[7:]
        if clean_text.endswith("```"):
            clean_text = clean_text[:-3]
        clean_text = clean_text.strip()
        
        res_json = json.loads(clean_text)
        conf_score = res_json.pop("confidence_score", 0.5)
        return res_json, conf_score
        
    except Exception as e:
        print(f"❌ Gemini 調用異常：{e}。將降級至本地抽取引擎...")
        return None, 0.0

# Windows System Tray Notification Module
def trigger_windows_toast(title, text):
    try:
        import subprocess
        ps_title = title.replace("'", "''")
        ps_text = text.replace("'", "''")
        
        # Load Windows Forms System tray NotifyIcon API
        ps_command = f"""
        [void] [System.Reflection.Assembly]::LoadWithPartialName('System.Windows.Forms');
        $notification = New-Object System.Windows.Forms.NotifyIcon;
        $notification.Icon = [System.Drawing.SystemIcons]::Information;
        $notification.BalloonTipIcon = 'Info';
        $notification.BalloonTipTitle = '{ps_title}';
        $notification.BalloonTipText = '{ps_text}';
        $notification.Visible = $true;
        $notification.ShowBalloonTip(6000);
        Start-Sleep -Seconds 2;
        $notification.Dispose();
        """
        
        # Run windowless silent PowerShell process in background
        subprocess.Popen(
            ["powershell", "-NoProfile", "-Command", ps_command],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=0x08000000 # CREATE_NO_WINDOW
        )
        print("🔔 [Antigravity System Tray] 已成功向 Windows 右下角發送審核提醒通知！")
    except Exception as e:
        print(f"⚠️ 發送 Windows 通知失敗：{e}")

# Human-in-the-Loop Verification Console CLI
def human_in_the_loop_checkpoint(slide_idx, data, conf_score):
    # Trigger Windows native toast notification at the bottom-right corner
    trigger_windows_toast(
        "Antigravity Pipeline 審核提醒", 
        f"簡報第 {slide_idx} 頁信心度僅有 {conf_score}，已自動攔截，需要您進行人工審查判定！"
    )

    print("\n" + "═"*70)
    print(f"⚠️  [Human-in-the-Loop 審核攔截點] Slide {slide_idx} 信心度過低！")
    print(f"📊 當前信心度分數 (Confidence Score): {conf_score} (安全門檻: 0.80)")
    print("═"*70)
    print("🔍 當前 AI 抽取成果摘要：")
    print(json.dumps(data, ensure_ascii=False, indent=2))
    print("═"*70)
    
    while True:
        choice = input("\n👉 請輸入指令 [A: 批准寫入 (Approve) | R: 丟棄 (Reject) | E: 編輯欄位 (Edit)]: ").strip().upper()
        if choice == 'A':
            print("🟢 審核通過！已將此筆記錄標記為 Approved。")
            return data, True
        elif choice == 'R':
            print("🔴 審核拒絕！此 Slide 記錄將被捨棄。")
            return None, False
        elif choice == 'E':
            print("\n✏️  進入欄位編輯模式 (請輸入欲修改的欄位路徑與新值，例如: step=Etch 或 root_cause=Gate Oxide Breakdown)")
            while True:
                edit_input = input("   輸入編輯內容 [欄位名=新值] (或直接輸入 'OK' 退出編輯): ").strip()
                if edit_input.upper() == 'OK':
                    break
                if "=" in edit_input:
                    f_name, f_val = edit_input.split("=", 1)
                    f_name = f_name.strip()
                    f_val = f_val.strip()
                    
                    # Search and update in categories
                    found = False
                    for cat in data.values():
                        if f_name in cat:
                            cat[f_name] = f_val
                            found = True
                            print(f"   ✅ 已將 {f_name} 修改為: {f_val}")
                            break
                    if not found:
                        print(f"   ❌ 找不到欄位 {f_name}，請檢查拼字。")
            # Print updated result
            print("\n🔍 編輯後之資料：")
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            print("❌ 無效指令，請輸入 A、R 或 E。")

# Run Pipeline on PPTX File
def run_pptx_to_rag_pipeline(pptx_path):
    ontology = load_ontology()
    slides = parse_pptx_slides(pptx_path)
    if not slides:
        return
        
    filename = os.path.basename(pptx_path)
    database_records = []
    
    for slide in slides:
        print("\n" + "─"*60)
        print(f"📥 正在分析第 {slide['slide_idx']} 頁 Slide: {slide['title']}")
        print("─"*60)
        
        # Step 2: Decomposition Pipeline - Call extraction engines
        extracted_data, conf_score = extract_fields_via_gemini(slide["raw_markdown"], ontology, filename)
        
        if not extracted_data:
            extracted_data, conf_score = extract_fields_locally(slide["raw_markdown"], ontology, filename)
            
        # Step 4: Human-in-the-Loop Threshold Check
        if conf_score < 0.8:
            approved_data, keep = human_in_the_loop_checkpoint(slide["slide_idx"], extracted_data, conf_score)
            if keep and approved_data:
                database_records.append(approved_data)
        else:
            print(f"🟢 信心度達標！({conf_score} >= 0.8) 自動寫入臨時緩衝庫。")
            database_records.append(extracted_data)
            
    # Save structured records to RAG Database File
    if database_records:
        existing_records = []
        if os.path.exists(OUTPUT_DB_PATH):
            try:
                with open(OUTPUT_DB_PATH, "r", encoding="utf-8") as f:
                    existing_records = json.load(f)
            except:
                pass
                
        existing_records.extend(database_records)
        
        with open(OUTPUT_DB_PATH, "w", encoding="utf-8") as f:
            json.dump(existing_records, f, ensure_ascii=False, indent=2)
            
        print("\n" + "="*60)
        print("🎉 PPT-to-RAG Pipeline 順利完成！")
        print(f"💾 結構化 RAG 記憶庫已寫入儲存於：{OUTPUT_DB_PATH}")
        print(f"📈 新增記錄數：{len(database_records)} 筆 | 總記錄數：{len(existing_records)} 筆")
        print("="*60)
    else:
        print("\n⚠️ 此次 Pipeline 執行沒有產生任何有效記錄。")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("💡 使用方式：python synthesize_pptx_to_rag.py <PPTX_檔案路徑>")
        sys.exit(1)
    run_pptx_to_rag_pipeline(sys.argv[1])
