# -*- coding: utf-8 -*-
"""
Orchestrator Pipeline of the PPT to RAG Knowledge Compilation Engine.
Links the 4 steps: Extraction -> Translation & Inference -> HITL Gate -> Database Compiler.
Conforms strictly to RFC 2119 Directives.
"""

import sys
import os

# Ensure UTF-8 console output
try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

# Import workflow modules
from extractor import SlideElementExtractor
from aligner import SlideSemanticAligner
from hitl import human_in_the_loop_checkpoint
from db_compiler import RAGDatabaseCompiler

# Terminal color styling
COLOR_HEADER = '\033[95m'
COLOR_BLUE = '\033[94m'
COLOR_GREEN = '\033[92m'
COLOR_YELLOW = '\033[93m'
COLOR_RED = '\033[91m'
COLOR_BOLD = '\033[1m'
COLOR_RESET = '\033[0m'

def convert_ppt_to_pptx(ppt_path: str) -> str:
    """
    Attempts to convert a .ppt file to .pptx using PowerPoint COM interface on Windows.
    """
    abs_ppt_path = os.path.abspath(ppt_path)
    abs_pptx_path = abs_ppt_path + "x"
    
    print(f"💡 偵測到舊版 .ppt 格式：'{os.path.basename(ppt_path)}'")
    print(f"🔄 正在嘗試啟動 PowerPoint 進行自動轉換為 .pptx...")
    
    try:
        import win32com.client
        import pythoncom
        
        pythoncom.CoInitialize()
        powerpoint = win32com.client.DispatchEx("PowerPoint.Application")
        # Open PPT file windowless in read-only mode
        pres = powerpoint.Presentations.Open(abs_ppt_path, WithWindow=False)
        pres.SaveAs(abs_pptx_path, 24)  # 24 is ppSaveAsDefault (.pptx)
        pres.Close()
        powerpoint.Quit()
        
        print(f"🟢 自動轉換成功！新檔案已儲存於：'{abs_pptx_path}'")
        return abs_pptx_path
    except Exception as e:
        print(f"\n❌ 自動轉換失敗: {e}")
        print(f"📢 說明: 系統底層的 python-pptx 解析庫「僅支援」Office 2007 之後的 .pptx 格式，不支援舊版 .ppt 格式。")
        print(f"💡 解決方案: 請開啟您的 PowerPoint 軟體，手動將該檔案開啟並「另存新檔」為 .pptx 格式，再使用新檔案進行編譯。")
        raise ValueError(f"不支援的舊型 .ppt 格式且自動轉換失敗。請手動另存為 .pptx 後再執行。")

def run_pipeline(pptx_path: str):
    """
    Executes the PPT to RAG four-step compilation workflow.
    """
    print(f"\n{COLOR_HEADER}{COLOR_BOLD}========================================================================{COLOR_RESET}")
    print(f"🚦 {COLOR_BOLD}[PPT-TO-RAG pipeline orchestrator starting...]{COLOR_RESET}")
    print(f"{COLOR_HEADER}{COLOR_BOLD}========================================================================{COLOR_RESET}")
    
    # Verify input path argument exists [MUST]
    if not os.path.exists(pptx_path):
        print(f"❌ {COLOR_RED}Error: Presentation file not found at '{pptx_path}'{COLOR_RESET}")
        sys.exit(1)
        
    # Automatically convert .ppt to .pptx if needed
    if pptx_path.lower().endswith(".ppt"):
        try:
            pptx_path = convert_ppt_to_pptx(pptx_path)
        except Exception as e:
            print(f"❌ {COLOR_RED}Step 1 Conversion failed: {e}{COLOR_RESET}")
            sys.exit(1)
            
    filename = os.path.basename(pptx_path)
    
    # ─── STEP 1: Format Extraction ───
    try:
        extractor = SlideElementExtractor(pptx_path)
        slides_markdown = extractor.extract()
    except Exception as e:
        print(f"❌ {COLOR_RED}Step 1 Extraction failed: {e}{COLOR_RESET}")
        sys.exit(1)
        
    if not slides_markdown:
        print(f"⚠️ {COLOR_YELLOW}No text elements or structures extracted from slides. Exiting...{COLOR_RESET}")
        sys.exit(0)
        
    # Initialize alignment engines
    aligner = SlideSemanticAligner()
    compiler = RAGDatabaseCompiler()
    
    ingested_buffer = []
    
    # Iterate through each slide node
    for slide in slides_markdown:
        slide_idx = slide["slide_idx"]
        title = slide["title"]
        raw_markdown = slide["raw_markdown"]
        
        print("\n" + f"{COLOR_BLUE}─" * 72 + COLOR_RESET)
        print(f"📥 Processing slide node {COLOR_BLUE}{slide_idx}/{len(slides_markdown)}{COLOR_RESET}: {COLOR_BOLD}{title}{COLOR_RESET}")
        print(f"{COLOR_BLUE}─" * 72 + COLOR_RESET)
        
        # ─── STEP 2: Semantic Mapping & Inference ───
        extracted_data, conf_score = aligner.align(raw_markdown, filename)
        
        # ─── STEP 3: Human-in-the-Loop Gateway Check ───
        if conf_score < 0.80:
            print(f"⚠️  {COLOR_YELLOW}Confidence rating low ({conf_score:.2f} < 0.80). Intercepting for human verification...{COLOR_RESET}")
            approved_data, keep = human_in_the_loop_checkpoint(slide_idx, extracted_data, conf_score)
            if keep and approved_data:
                ingested_buffer.append(approved_data)
            else:
                print(f"🔴 {COLOR_RED}Slide {slide_idx} was discarded by human command.{COLOR_RESET}")
        else:
            print(f"🟢 {COLOR_GREEN}Success: Confidence rating high ({conf_score:.2f} >= 0.80). Auto-approving...{COLOR_RESET}")
            extracted_data["verification_status"] = "Auto-Approved"
            ingested_buffer.append(extracted_data)
            
    # ─── STEP 4: Database Compilation ───
    if ingested_buffer:
        print("\n" + f"{COLOR_GREEN}{COLOR_BOLD}═" * 72 + COLOR_RESET)
        print(f"🏁 {COLOR_GREEN}{COLOR_BOLD}[ORCHESTRATOR COMPILATION GATEWAY]{COLOR_RESET}")
        print(f"{COLOR_GREEN}{COLOR_BOLD}═" * 72 + COLOR_RESET)
        total_db_records = compiler.compile(ingested_buffer)
        
        print(f"\n{COLOR_GREEN}{COLOR_BOLD}🎉 Pipeline compilation successfully completed!{COLOR_RESET}")
        print(f"📈 Total Active Stored Records in RAG: {COLOR_GREEN}{total_db_records}{COLOR_RESET}")
        print(f"{COLOR_GREEN}{COLOR_BOLD}========================================================================{COLOR_RESET}\n")
    else:
        print(f"\n⚠️  {COLOR_YELLOW}Pipeline did not ingest any slide records in this run.{COLOR_RESET}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("💡 Usage: python main.py <PowerPoint_File_Path>")
        sys.exit(1)
    run_pipeline(sys.argv[1])
