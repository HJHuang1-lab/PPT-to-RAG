# -*- coding: utf-8 -*-
"""
PPT-to-RAG Unified Interactive Workflow Runner.
Provides a SOTA command-line interface to manage environmental setup, 
run compilation, perform interactive queries, and launch the HTML dashboard.
"""

import os
import sys
import subprocess
import webbrowser

# Ensure UTF-8 console output for Traditional Chinese characters
try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

# Try to load env manually in runner
def load_env(env_path=".env"):
    if os.path.exists(env_path):
        try:
            with open(env_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        v = v.strip().strip('"').strip("'")
                        os.environ[k.strip()] = v
        except Exception as e:
            print(f"⚠️ 讀取 .env 檔案失敗: {e}")

load_env()

# Color Codes
C_HEADER = '\033[95m'
C_BLUE = '\033[94m'
C_GREEN = '\033[92m'
C_YELLOW = '\033[93m'
C_RED = '\033[91m'
C_BOLD = '\033[1m'
C_RESET = '\033[0m'

def print_banner():
    print(f"\n{C_HEADER}{C_BOLD}========================================================================{C_RESET}")
    print(f"🎨 {C_HEADER}{C_BOLD}PowerPoint 轉 RAG 知識編譯引擎工作流運行器 (PPT-to-RAG){C_RESET}")
    print(f"{C_HEADER}{C_BOLD}========================================================================{C_RESET}")
    
    # Show GEMINI_API_KEY status
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key:
        print(f"🔑 Gemini API 金鑰: {C_GREEN}🟢 已設定 (啟用 Gemini Pro/Flash 語意翻譯與對齊模式){C_RESET}")
    else:
        print(f"🔑 Gemini API 金鑰: {C_YELLOW}⚠️  未設定 (系統將自動降級至本地 Regex 關鍵字對齊){C_RESET}")
        print(f"   {C_YELLOW}(提示: 可在專案根目錄的 .env 檔案中設定 GEMINI_API_KEY){C_RESET}")
    
    db_status = f"{C_GREEN}🟢 正常{C_RESET}" if os.path.exists("extracted_memory_db.json") else f"{C_RED}🔴 未生成{C_RESET}"
    print(f"💾 RAG 記憶庫狀態: {db_status}")
    print(f"{C_HEADER}------------------------------------------------------------------------{C_RESET}")

def run_diagnostics():
    """Option 1: Diagnostics"""
    print(f"\n{C_BLUE}{C_BOLD}[步驟 1/6] 📋 系統環境自我檢測與套件驗證...{C_RESET}")
    missing_libs = []
    
    # Check python-pptx
    try:
        import pptx
        print(f"  {C_GREEN}✓{C_RESET} python-pptx 已安裝")
    except ImportError:
        print(f"  {C_RED}✗{C_RESET} python-pptx 未安裝")
        missing_libs.append("python-pptx")
        
    # Check google-generativeai
    try:
        import google.generativeai
        print(f"  {C_GREEN}✓{C_RESET} google-generativeai 已安裝")
    except ImportError:
        print(f"  {C_RED}✗{C_RESET} google-generativeai 未安裝")
        missing_libs.append("google-generativeai")
        
    if missing_libs:
        print(f"\n⚠️  {C_YELLOW}檢測到缺失套件，請在 PowerShell 執行以下指令進行安裝：{C_RESET}")
        print(f"   {C_BOLD}pip install {' '.join(missing_libs)}{C_RESET}")
    else:
        print(f"\n🎉 {C_GREEN}所有必要 Python 套件皆已正常安裝！{C_RESET}")
        
    input(f"\n按 {C_BOLD}[Enter]{C_RESET} 鍵返回主選單...")

def generate_mock_pptx():
    """Option 2: Generate mock pptx"""
    print(f"\n{C_BLUE}{C_BOLD}[步驟 2/6] 🧪 重新生成測試簡報 (create_mock_pptx.py)...{C_RESET}")
    try:
        import create_mock_pptx
        create_mock_pptx.generate_mock_pptx()
    except Exception as e:
        print(f"❌ 生成測試簡報失敗: {e}")
    input(f"\n按 {C_BOLD}[Enter]{C_RESET} 鍵返回主選單...")

def execute_pipeline():
    """Option 3: Execute full pipeline on user selected PPTX"""
    print(f"\n{C_BLUE}{C_BOLD}[步驟 3/6] 🚀 執行 PowerPoint 轉 RAG 編譯流水線...{C_RESET}")
    
    # Search for all pptx files in the current workspace
    pptx_files = [f for f in os.listdir(".") if f.endswith(".pptx")]
    selected_pptx = None
    
    if pptx_files:
        print(f"\n🔍 偵測到以下簡報檔案：")
        for idx, file in enumerate(pptx_files):
            print(f"   [{idx + 1}] {file}")
        print(f"   [C] 自訂其他路徑/檔案名稱")
        
        choice = input(f"\n👉 請選擇要處理的檔案 (預設為 1, 或輸入 C): ").strip()
        if choice.upper() == 'C':
            selected_pptx = input(f"📝 請輸入 PPTX 檔案路徑: ").strip()
        else:
            try:
                idx = int(choice) - 1 if choice else 0
                if 0 <= idx < len(pptx_files):
                    selected_pptx = pptx_files[idx]
                else:
                    print(f"⚠️  無效的選項，預設選擇第一項。")
                    selected_pptx = pptx_files[0]
            except ValueError:
                selected_pptx = pptx_files[0]
    else:
        selected_pptx = input(f"📝 未偵測到 PPTX 檔案。請輸入您的 PPTX 檔案路徑: ").strip()
        
    if not selected_pptx:
        print(f"❌ 錯誤: 未指定檔案路徑，回到主選單。")
        input(f"\n按 {C_BOLD}[Enter]{C_RESET} 鍵返回主選單...")
        return False
        
    if not os.path.exists(selected_pptx):
        print(f"❌ 錯誤: 找不到簡報檔案 '{selected_pptx}'，請確認路徑是否正確。")
        input(f"\n按 {C_BOLD}[Enter]{C_RESET} 鍵返回主選單...")
        return False

    print(f"🔄 正在調度執行: {C_BOLD}python main.py {selected_pptx}{C_RESET}")
    print(f"{C_YELLOW}⚠️ 注意: 如果有低信心度的投影片，將會跳出 Windows 通知並在此視窗開啟人機審查界面。{C_RESET}\n")
    
    try:
        # We run this in a subprocess to maintain standard sys.stdin/stdout interaction clean
        result = subprocess.run([sys.executable, "main.py", selected_pptx])
        if result.returncode == 0:
            print(f"\n🎉 {C_GREEN}流水線編譯完成！記憶庫數據已寫入。{C_RESET}")
            # Automatically render dashboard after compilation
            print(f"🔄 自動更新網頁投影看板中...")
            try:
                import render_dashboard
                render_dashboard.generate_dashboard()
            except Exception as e:
                print(f"⚠️ 投影看板自動更新失敗: {e}")
            return True
        else:
            print(f"\n❌ {C_RED}流水線執行中斷，錯誤代碼: {result.returncode}{C_RESET}")
    except Exception as e:
        print(f"\n❌ {C_RED}啟動流水線調度器失敗: {e}{C_RESET}")
        
    input(f"\n按 {C_BOLD}[Enter]{C_RESET} 鍵返回主選單...")
    return False

def query_rag_console():
    """Option 4: Interactive RAG query console"""
    print(f"\n{C_BLUE}{C_BOLD}[步驟 4/6] 🔍 檢索已編譯之 RAG 知識庫 (query_rag.py)...{C_RESET}")
    
    if not os.path.exists("extracted_memory_db.json"):
        print(f"❌ {C_RED}錯誤: RAG 知識庫資料庫 (extracted_memory_db.json) 還沒有生成，請先執行流水線編譯！{C_RESET}")
        input(f"\n按 {C_BOLD}[Enter]{C_RESET} 鍵返回主選單...")
        return
        
    try:
        from query_rag import RAGQueryEngine
        engine = RAGQueryEngine()
    except Exception as e:
        print(f"❌ 初始化 RAG 檢索引擎失敗: {e}")
        input(f"\n按 {C_BOLD}[Enter]{C_RESET} 鍵返回主選單...")
        return
        
    print(f"\n{C_GREEN}RAG 檢索系統已就緒。您可以連續輸入關鍵字進行查詢。{C_RESET}")
    print(f"(例如輸入 'plasma'、'16nm'、'etch'。輸入 {C_BOLD}Q{C_RESET} 退出回到主選單)\n")
    
    while True:
        query = input(f"🔍 {C_BOLD}請輸入檢索關鍵字 >{C_RESET} ").strip()
        if not query:
            continue
        if query.upper() == 'Q':
            break
            
        matches = engine.search(query)
        print(f"\n" + f"{C_HEADER}{C_BOLD}========================================================================{C_RESET}")
        print(f"🔎 搜尋關鍵字: '{query}' | 找到 {len(matches)} 筆相符的 RAG 紀錄")
        print(f"{C_HEADER}{C_BOLD}========================================================================{C_RESET}")
        
        if not matches:
            print(f"⚠️  在 RAG 記憶庫中找不到與 '{query}' 相關的內容。")
            print(f"{C_HEADER}========================================================================{C_RESET}\n")
            continue
            
        for idx, (rec, score) in enumerate(matches):
            basic = rec.get("01_basic_positioning", {})
            eng = rec.get("02_engineering_category", {})
            issue = rec.get("03_issue_description", {})
            results = rec.get("04_analysis_results", {})
            
            print(f"{C_BOLD}[結果 #{idx + 1}] - 匹配權重: {score:.1f} (文件ID: {basic.get('doc_id')}) - 審核狀態: {rec.get('verification_status', 'Unknown')}{C_RESET}")
            print(f"  📁 來源簡報 : {C_BLUE}{basic.get('source_file')}{C_RESET}")
            print(f"  👤 負責人   : {basic.get('owner')}")
            print(f"  ⚙️  技術站點 : {C_GREEN}{eng.get('tech')}{C_RESET} | 製程站點: {C_GREEN}{eng.get('step')}{C_RESET}")
            print(f"  🔬 異常症狀 : {issue.get('symptom')}")
            print(f"  🔥 異常真因 : {C_YELLOW}{results.get('root_cause')}{C_RESET}")
            print(f"  🛠️  改善對策 : {results.get('action')}")
            print(f"  🏁 工程結論 : {results.get('conclusion')}")
            print(f"  🖼️  證據數據 : {results.get('evidence')}")
            print("-" * 72)
        print(f"{C_HEADER}{C_BOLD}========================================================================{C_RESET}\n")

def open_dashboard():
    """Option 5: Render and launch HTML dashboard"""
    print(f"\n{C_BLUE}{C_BOLD}[步驟 5/6] 📊 生成並自動開啟網頁投影看板...{C_RESET}")
    
    if not os.path.exists("extracted_memory_db.json"):
        print(f"❌ {C_RED}錯誤: RAG 知識庫資料庫 (extracted_memory_db.json) 還沒有生成，無法渲染看板！{C_RESET}")
        input(f"\n按 {C_BOLD}[Enter]{C_RESET} 鍵返回主選單...")
        return
        
    try:
        import render_dashboard
        render_dashboard.generate_dashboard()
        
        dashboard_path = os.path.abspath("dashboard.html")
        if os.path.exists(dashboard_path):
            print(f"🌐 正在瀏覽器中為您開啟投影看板: {dashboard_path}")
            webbrowser.open(f"file:///{dashboard_path.replace(os.sep, '/')}")
        else:
            print(f"❌ 未成功找到生成的 dashboard.html 檔案！")
    except Exception as e:
        print(f"❌ 渲染或開啟看板失敗: {e}")
        
    input(f"\n按 {C_BOLD}[Enter]{C_RESET} 鍵返回主選單...")

def run_one_click_workflow():
    """Option 6: One-click automation flow"""
    print(f"\n{C_BLUE}{C_BOLD}[步驟 6/6] ⚡ 一鍵執行完整工作流...{C_RESET}")
    print("這將自動依序執行：")
    print("1. 🧪 重新生成測試簡報 (mock_test_slide.pptx)")
    print("2. 🚀 執行編譯流水線將其寫入 RAG 記憶庫")
    print("3. 📊 更新並開啟網頁投影看板 (dashboard.html)")
    print(f"{C_HEADER}------------------------------------------------------------------------{C_RESET}")
    
    confirm = input("❓ 是否開始執行一鍵工作流？ [Y/N] (預設 Y): ").strip().upper()
    if confirm and confirm != 'Y':
        print("已取消一鍵工作流。")
        input(f"\n按 {C_BOLD}[Enter]{C_RESET} 鍵返回主選單...")
        return
        
    # Step 1: Mock PowerPoint
    print(f"\n{C_BOLD}== 1. 產生測試簡報 =={C_RESET}")
    try:
        import create_mock_pptx
        create_mock_pptx.generate_mock_pptx()
    except Exception as e:
        print(f"❌ 產生測試簡報失敗: {e}")
        input(f"\n按 {C_BOLD}[Enter]{C_RESET} 鍵返回主選單...")
        return
        
    # Step 2: Main Pipeline
    print(f"\n{C_BOLD}== 2. 執行 RAG 流水線編譯 =={C_RESET}")
    slide_file = "mock_test_slide.pptx"
    print(f"🔄 正在處理: {slide_file}")
    
    try:
        result = subprocess.run([sys.executable, "main.py", slide_file])
        if result.returncode != 0:
            print(f"❌ 流水線編譯執行失敗，一鍵工作流中斷。")
            input(f"\n按 {C_BOLD}[Enter]{C_RESET} 鍵返回主選單...")
            return
    except Exception as e:
        print(f"❌ 執行流水線調度器出錯: {e}")
        input(f"\n按 {C_BOLD}[Enter]{C_RESET} 鍵返回主選單...")
        return
        
    # Step 3: Dashboard
    print(f"\n{C_BOLD}== 3. 渲染並開啟投影看板 =={C_RESET}")
    try:
        import render_dashboard
        render_dashboard.generate_dashboard()
        
        dashboard_path = os.path.abspath("dashboard.html")
        if os.path.exists(dashboard_path):
            print(f"🌐 正在自動開啟瀏覽器看板...")
            webbrowser.open(f"file:///{dashboard_path.replace(os.sep, '/')}")
    except Exception as e:
        print(f"⚠️ 渲染或開啟看板失敗: {e}")
        
    print(f"\n🎉 {C_GREEN}一鍵自動化工作流全部執行完成！{C_RESET}")
    input(f"\n按 {C_BOLD}[Enter]{C_RESET} 鍵返回主選單...")

def main():
    # Make sure terminal ANSI styling is enabled on Windows cmd/powershell
    if sys.platform == 'win32':
        os.system('color')
        
    while True:
        # Clear screen on Windows
        os.system('cls')
        
        print_banner()
        print(f"  {C_BOLD}[1]{C_RESET} 📋 系統環境自我檢測與套件驗證")
        print(f"  {C_BOLD}[2]{C_RESET} 🧪 重新生成測試簡報 (create_mock_pptx.py)")
        print(f"  {C_BOLD}[3]{C_RESET} 🚀 執行 PowerPoint 轉 RAG 編譯流水線")
        print(f"  {C_BOLD}[4]{C_RESET} 🔍 檢索已編譯之 RAG 知識庫 (query_rag.py)")
        print(f"  {C_BOLD}[5]{C_RESET} 📊 生成並自動開啟網頁投影看板 (render_dashboard.py)")
        print(f"  {C_BOLD}[6]{C_RESET} ⚡ 一鍵執行完整工作流 (測試簡報 -> 執行流水線 -> 投影看板)")
        print(f"  {C_BOLD}[0]{C_RESET} 🚪 離開系統")
        print(f"{C_HEADER}========================================================================{C_RESET}")
        
        choice = input(f"👉 請選擇功能編號 (0-6): ").strip()
        
        if choice == '1':
            run_diagnostics()
        elif choice == '2':
            generate_mock_pptx()
        elif choice == '3':
            execute_pipeline()
        elif choice == '4':
            query_rag_console()
        elif choice == '5':
            open_dashboard()
        elif choice == '6':
            run_one_click_workflow()
        elif choice == '0':
            print(f"\n👋 感謝使用本編譯系統，祝您工作順利！\n")
            break
        else:
            print(f"⚠️  無效的輸入，請重新選擇！")
            import time
            time.sleep(1)

if __name__ == "__main__":
    main()
