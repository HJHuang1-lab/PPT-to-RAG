# -*- coding: utf-8 -*-
"""
Step 2 of PPT to RAG Pipeline: Semantic Aligner & Domain Inference Engine.
This module translates varying slide vocabulary into a unified 17-field target engineering schema.
Conforms strictly to RFC 2119 Step 2 Guidelines.
"""

import os
import sys
import json
import re
import time

# Ensure UTF-8 console output
try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

def load_env(env_path=".env"):
    """Loads environment variables from .env file manually without external dependencies."""
    if os.path.exists(env_path):
        try:
            with open(env_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        # Strip optional quotes
                        v = v.strip().strip('"').strip("'")
                        os.environ[k.strip()] = v
        except Exception as e:
            print(f"⚠️ [Loader] Failed to read .env file: {e}")

# Load environment variables on import
load_env()

ONTOLOGY_PATH = "mapping_ontology.json"

class SlideSemanticAligner:
    """Orchestrates ontology synonyms translation, LLM mapping, and domain-specific logical inferences."""
    
    def __init__(self, ontology_path: str = ONTOLOGY_PATH):
        self.ontology_path = ontology_path
        self.ontology = self._load_ontology()
        
    def _load_ontology(self) -> dict:
        if not os.path.exists(self.ontology_path):
            print(f"⚠️ [Step 2 Aligner] Warning: Ontology config file not found at: {self.ontology_path}. Falling back to default rules.")
            return self._get_default_ontology()
        try:
            with open(self.ontology_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ [Step 2 Aligner] Error loading ontology: {e}. Using default.")
            return self._get_default_ontology()
            
    def _get_default_ontology(self) -> dict:
        return {
          "01_basic_positioning": {
            "doc_id": ["doc id", "document id", "文件編號", "報告編號", "doc_id"],
            "source_file": ["source file", "source_file", "來源檔案", "檔案名稱", "file name"],
            "source_link": ["source link", "source_link", "來源連結", "文件路徑", "link"],
            "owner": ["owner", "author", "報告人", "撰寫者", "責任人", "engineer"]
          },
          "02_engineering_category": {
            "tech": ["technology", "tech", "node", "製程技術", "技術節點", "製程"],
            "product": ["product", "device", "part name", "產品名稱", "產品", "part_number"],
            "step": ["step", "station", "operation", "製程站點", "步驟", "製程步驟", "站點"],
            "tool": ["tool", "equipment", "eqp", "機台", "生產設備", "設備"],
            "chamber": ["chamber", "chm", "腔體", "反應腔", "腔"]
          },
          "03_issue_description": {
            "issue_type": ["issue type", "issue_type", "問題類型", "異常類型", "問題分類"],
            "fail_cat": ["failure category", "fail cat", "fail_cat", "不良類別", "失效類別", "缺陷類別"],
            "symptom": ["symptom", "defect signature", "signature", "異常特徵", "症狀", "異常症狀", "電性偏移"],
            "keyword": ["keyword", "keywords", "tag", "tags", "關鍵字", "標籤"]
          },
          "04_analysis_results": {
            "root_cause": ["root cause", "root_cause", "fail mode", "failure mode", "真因", "失效真因", "主因", "原因分析"],
            "action": ["action", "corrective action", "containment", "改善對策", "對策", "採取行動", "行動方案"],
            "conclusion": ["conclusion", "summary", "final decision", "結論", "總結", "判定結果", "核心摘要"],
            "evidence": ["evidence", "pfa", "tem", "sem", "eds", "fib", "證據數據", "影像分析", "驗證數據", "分析結果"]
          }
        }

    def align(self, slide_text: str, filename: str) -> tuple[dict, float]:
        """
        Main routing gateway. Prioritizes Gemini SOTA LLM Aligner, falls back to Local Regex engine.
        """
        api_key = os.environ.get("GEMINI_API_KEY")
        if api_key:
            data, score = self.align_via_gemini(slide_text, filename, api_key)
            if data:
                return data, score
        
        # Fallback to local regex rule-based engine
        return self.align_locally(slide_text, filename)

    def align_locally(self, slide_text: str, filename: str) -> tuple[dict, float]:
        """
        Step 2.2: Local Regex Aligner utilizing synonyms ontology mappings.
        """
        print("🤖 [Step 2 Aligner] Running local rule-based synonyms mapping engine...")
        
        schema = {
          "01_basic_positioning": {
              "doc_id": f"YE-GEN-{int(time.time())}", 
              "source_file": filename, 
              "source_link": "N/A", 
              "owner": "Unknown"
          },
          "02_engineering_category": {"tech": "N/A", "product": "N/A", "step": "N/A", "tool": "N/A", "chamber": "N/A"},
          "03_issue_description": {"issue_type": "N/A", "fail_cat": "N/A", "symptom": "N/A", "keyword": "N/A"},
          "04_analysis_results": {"root_cause": "N/A", "action": "N/A", "conclusion": "N/A", "evidence": "N/A"}
        }
        
        text_lower = slide_text.lower()
        
        # Exact/Alias scanning
        for cat_name, fields in self.ontology.items():
            for field_name, aliases in fields.items():
                # Avoid overwriting base fields that are pre-populated
                if cat_name == "01_basic_positioning" and field_name in ["source_file", "doc_id"]:
                    # Try to extract doc_id from slide notes if present
                    if field_name == "doc_id":
                        for alias in aliases:
                            pattern = r"(?i)" + re.escape(alias) + r"\s*[:：\-=]\s*([^\n\r]+)"
                            match = re.search(pattern, slide_text)
                            if match:
                                schema[cat_name]["doc_id"] = match.group(1).strip()
                                break
                    continue
                    
                found_val = "N/A"
                for alias in aliases:
                    pattern = r"(?i)" + re.escape(alias) + r"\s*[:：\-=]\s*([^\n\r]+)"
                    match = re.search(pattern, slide_text)
                    if match:
                        found_val = match.group(1).strip()
                        break
                        
                if found_val != "N/A":
                    schema[cat_name][field_name] = found_val

        # Execute dynamic logical inferences
        schema = self._run_logical_inferences(schema, slide_text)
        
        # Calculate local confidence score
        score = self.calculate_confidence(schema)
        return schema, score

    def align_via_gemini(self, slide_text: str, filename: str, api_key: str) -> tuple[dict, float]:
        """
        Step 2.1: LLM-based SOTA Translation & Inference Engine.
        """
        print("🚀 [Step 2 Aligner] Calling Gemini API for semantic alignment and inference...")
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            
            # Use gemini-1.5-flash for maximum balance of speed, cost, and JSON schema accuracy
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            prompt = f"""
你是一位半導體良率分析專家 (Semiconductor Yield Enhancement Specialist) 與高維度數據編譯器。
你的任務是將以下的 PPT 單頁提取內容，依照【映射對齊字典 (Ontology Synonyms)】進行高精度抽取與學科邏輯推理，對應到目標的 4 大類數據結構（共 17 個欄位）中。

【映射對齊字典 (Ontology Synonyms)】:
{json.dumps(self.ontology, ensure_ascii=False, indent=2)}

【原始 PPT 單頁 Markdown 內容】:
{slide_text}

【報告來源檔案】: {filename}

【強制執行規範 (MUST / SHOULD)】:
1. 輸出格式必須是純 JSON，不要任何 Markdown 程式碼區塊（如 ```json 等包裹符號）。
2. 在對齊欄位時，必須依據 Ontology Synonyms 的別名進行轉換。例如：若簡報中出現 "Fail Mode: crack on silicon"，"fail mode" 是 "root_cause" 的別名，因此應將 `root_cause` 設為 "crack on silicon"。
3. 【工程語意推理機制 (Domain Inference Engine)】：如果欄位缺失，請依據上下文進行半導體學科推理：
   - [步驟推理]：若 step (站點) 缺失，但內容提到 "Chamber A" 且有 "plasma power" 或 "gas flow"，請推論其 step 為 "Etch (Inferred)"。
   - [節點推理]：若 tech (製程技術) 缺失，但內容提到 "16nm" 或 "D1C"，請推論其 tech 為對應的節點如 "16nm (Inferred)"。
   - [結論推理]：若 conclusion 缺失，但有 "summary" 或 final 判定等結論性文字，請整合填入並標記 "(Inferred)"。
   - 任何推論出的內容，後面必須加上 "(Inferred)" 標記以利追溯。
4. 計算本頁抽取的 `confidence_score` (0.0 到 1.0)。若必填欄位 (doc_id, tech, product, issue_type, root_cause, action, conclusion) 均被填寫且文字語意明確，信心度應在 0.85 以上。

【輸出 JSON Schema 結構格式】:
{{
  "01_basic_positioning": {{
    "doc_id": "請自動生成唯一的 Doc ID (若內容中有 doc id/文件編號則用內容的，若無則生成如 YE-2026-XXXX)",
    "source_file": "來源檔案名稱",
    "source_link": "N/A 或簡報中提及的路徑",
    "owner": "撰寫者/責任工程師名字，若無則填 Unknown"
  }},
  "02_engineering_category": {{
    "tech": "製程技術 (如 16nm, HBM)",
    "product": "產品型號",
    "step": "製程步驟 (如 Etch, Thin Film)",
    "tool": "機台名稱",
    "chamber": "反應腔體代碼"
  }},
  "03_issue_description": {{
    "issue_type": "異常類型 (如 Particle, Yield Loss, WAT, Defect)",
    "fail_cat": "不良類別",
    "symptom": "異常症狀與電性描述",
    "keyword": "關鍵字/標籤"
  }},
  "04_analysis_results": {{
    "root_cause": "失效真因",
    "action": "改善對策/採取行動",
    "conclusion": "結論/判定結果",
    "evidence": "證據數據 (如 PFA 報告、SEM 照)"
  }},
  "confidence_score": 0.95
}}
"""
            response = model.generate_content(prompt)
            clean_text = response.text.strip()
            
            # Strip potential markdown fences
            if clean_text.startswith("```json"):
                clean_text = clean_text[7:]
            if clean_text.startswith("```"):
                clean_text = clean_text[3:]
            if clean_text.endswith("```"):
                clean_text = clean_text[:-3]
            clean_text = clean_text.strip()
            
            res_json = json.loads(clean_text)
            conf_score = res_json.pop("confidence_score", 0.5)
            
            # Double check that basic file coordinates are correctly set
            if "01_basic_positioning" in res_json:
                res_json["01_basic_positioning"]["source_file"] = filename
                
            return res_json, conf_score
            
        except Exception as e:
            print(f"❌ [Step 2 Aligner] Gemini API exception occurred: {e}. Downgrading to local engine...")
            return None, 0.0

    def _run_logical_inferences(self, schema: dict, raw_text: str) -> dict:
        """
        Step 2.3: Implements explicit engineering heuristics for field completions.
        """
        text_lower = raw_text.lower()
        
        # 1. Infer Process step (step) from chamber or keywords
        chm = schema["02_engineering_category"]["chamber"].lower()
        step = schema["02_engineering_category"]["step"]
        
        if step == "N/A":
            if "etch" in chm or "蝕刻" in chm or "plasma" in text_lower or "reacting gas" in text_lower:
                schema["02_engineering_category"]["step"] = "Etch (Inferred)"
            elif "cvd" in chm or "pvd" in chm or "thin film" in text_lower or "sputter" in text_lower:
                schema["02_engineering_category"]["step"] = "Thin Film (Inferred)"
            elif "photo" in text_lower or "litho" in text_lower or "track" in text_lower or "exposure" in text_lower:
                schema["02_engineering_category"]["step"] = "Lithography (Inferred)"
            elif "cmp" in text_lower or "polishing" in text_lower:
                schema["02_engineering_category"]["step"] = "CMP (Inferred)"

        # 2. Tech node inference
        tech = schema["02_engineering_category"]["tech"]
        if tech == "N/A":
            tech_patterns = [r"(\d+nm)", r"(d\d+c)", r"(hbm)"]
            for pat in tech_patterns:
                match = re.search(pat, text_lower)
                if match:
                    schema["02_engineering_category"]["tech"] = match.group(1).upper() + " (Inferred)"
                    break

        # 3. Issue type inference
        issue = schema["03_issue_description"]["issue_type"]
        if issue == "N/A":
            if "wat" in text_lower or "vth" in text_lower or "leakage" in text_lower:
                schema["03_issue_description"]["issue_type"] = "WAT Anomaly (Inferred)"
            elif "particle" in text_lower or "residue" in text_lower or "defect" in text_lower:
                schema["03_issue_description"]["issue_type"] = "Defect/Particle (Inferred)"
            elif "yield" in text_lower or "loss" in text_lower:
                schema["03_issue_description"]["issue_type"] = "Yield Loss (Inferred)"
                
        # 4. Conclusion inference
        conclusion = schema["04_analysis_results"]["conclusion"]
        if conclusion == "N/A":
            # Search for concluding sentences
            concl_pat = r"(?i)(?:summary|conclusion|final decision)\s*[:：\-=]\s*([^\n\r]+)"
            match = re.search(concl_pat, raw_text)
            if match:
                schema["04_analysis_results"]["conclusion"] = match.group(1).strip() + " (Inferred)"
                
        return schema

    def calculate_confidence(self, schema: dict) -> float:
        """
        Computes score based on filled elements and required engineering fields.
        """
        filled_count = 0
        total_fields = 17
        
        # Define high-importance required fields
        required_fields = [
            ("01_basic_positioning", "doc_id"),
            ("02_engineering_category", "tech"),
            ("02_engineering_category", "product"),
            ("03_issue_description", "issue_type"),
            ("04_analysis_results", "root_cause"),
            ("04_analysis_results", "action"),
            ("04_analysis_results", "conclusion")
        ]
        
        required_filled = 0
        for cat_name, fields in schema.items():
            for field_name, val in fields.items():
                # Filter N/A or default markers
                if val != "N/A" and "Unknown" not in str(val):
                    filled_count += 1
                    if (cat_name, field_name) in required_fields:
                        required_filled += 1
                        
        # Required fields weights represent 60% of confidence, standard filling density represents 40%
        base_density = filled_count / total_fields
        required_density = required_filled / len(required_fields)
        
        score = (required_density * 0.65) + (base_density * 0.35)
        # Deduct score slightly if elements are heavily inferred
        inferred_count = str(schema).count("(Inferred)")
        score -= (inferred_count * 0.05)
        
        return max(0.1, min(1.0, round(score, 2)))

if __name__ == "__main__":
    # Self-test block
    aligner = SlideSemanticAligner()
    test_text = """
    Tech Node: 16nm
    Station: Metal Etch
    Fail Mode: Gate oxide damage.
    Corrective Action: Wet clean reaction chamber A.
    """
    res, score = aligner.align(test_text, "test.pptx")
    print("Test Alignment Output:")
    print(json.dumps(res, ensure_ascii=False, indent=2))
    print(f"Confidence Score: {score}")
