# Ensure UTF-8 Console Output for PowerShell
$OutputEncoding = [System.Text.Encoding]::UTF8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

# Title
Write-Host "🚦 [PowerPoint to RAG 啟動器] 正在初始化工作流環境..." -ForegroundColor Cyan

# Check if Python is installed
$pythonPath = Get-Command python -ErrorAction SilentlyContinue
if ($null -eq $pythonPath) {
    Write-Host "❌ 錯誤: 找不到 Python 執行檔！請確保系統已安裝 Python 且已加入 PATH 環境變數。" -ForegroundColor Red
    Read-Host "按 Enter 鍵結束..."
    exit 1
}

# Execute main workflow script
python run_workflow.py
