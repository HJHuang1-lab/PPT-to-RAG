# 步驟 3：人機協同審查閘口 (`hitl.py`)

## 📌 步驟目標
步驟 3 的核心目標為**人機協同審查**（Human-in-the-Loop Verification）。在半導體或精密工程製造領域中，大語言模型 (LLM) 若產生幻覺或發生錯誤的語意映射，將會對企業的核心 RAG 知識庫造成嚴重的數據污染。本步驟在流水線中扮演了「安全把關閘口」的角色：任何置信度分數過低（$< 0.80$）或含有高度模糊推論的數據，**MUST** 被自動攔截，並路由至人機審查介面，由良率工程師進行審核、修改或丟棄。

---

## ⚖️ RFC 2119 符合性限制指引

### 1. 置信度閾值攔截閘口 (Confidence Threshold Gate)
*   流水線調度器在讀取到對齊資料後，**MUST** 評估每頁投影片的 `confidence_score` 分數。
*   凡是置信度分數小於 $0.80$ 的紀錄，**MUST NOT** 被直接寫入資料庫。系統 **MUST** 攔截該筆資料，並將其重定向路由至人機協同處理常式。
*   只有置信度分數 $\ge 0.80$ 且無關鍵欄位空缺的紀錄，系統 **MAY** 准予自動寫入資料庫 Staging 區。

### 2. Windows 桌面警報分發 (Windows Balloon Toast Notifications)
*   當資料被安全閘口攔截時，系統 **MUST** 向 Windows 作業系統發送本機的桌面系統列通知（NotifyIcon 氣泡警報）。
*   氣泡警報的標題 **MUST** 明確標註 `[Pipeline Review Needed]`，且內容 **MUST** 指明是哪一頁投影片被攔截、其置信度分數以及需要人工介入的提示。
*   為了避免警報觸發導致 Python 流水線主執行緒凍結或阻塞，氣泡警報的發送程序 **SHOULD** 採用非同步的子進程（Asynchronous Subprocess）方式進行分發。

### 3. 終端機交互命令編輯器 (Interactive Terminal CLI)
*   控制台 **MUST** 使用 ANSI 著色代碼，輸出 staging 區的對齊資料 JSON，並使用黃色高亮標記所有的 `(Inferred)` 推論文字，使用紅色高亮標記空缺的 `N/A` 欄位。
*   系統 **MUST** 阻塞並暫停流水線執行，進入等待使用者命令的迴圈。系統 **MUST** 支援以下三個控制指令：
    *   `A` (Approve)：直接批准目前顯示的資料，並將其標記為 `Approved` 狀態寫入資料庫編譯緩衝區。
    *   `R` (Reject)：完全丟棄這頁投影片的數據，該筆資料 **MUST NOT** 被寫入至資料庫中。
    *   `E` (Edit)：進入欄位修改模式。系統 **MUST** 提示工程師輸入修改鍵值對，格式固定為 `field_name = new_value`（例如：`root_cause = Spacing bridging due to polymer residue`）。
*   在使用者編輯完畢並輸入 `OK` 保存退出時，系統 **MUST** 重新列印更新後的資料結構，並返回至上述 Approve/Reject/Edit 命令判定迴圈，直到使用者明確輸入 `A` 或 `R`。

---

## 💻 Windows 氣泡通知底層 PowerShell 技術實作

為了避免引入龐大且容易在本機安裝失敗的第三方圖形包（如 `win10toast` 或 `plyer`），本模組直接呼叫 Windows 系統內建的 .NET Windows Forms API，透過無背景視窗的 PowerShell 背景執行緒發送警報：

```powershell
[void] [System.Reflection.Assembly]::LoadWithPartialName('System.Windows.Forms');
$notification = New-Object System.Windows.Forms.NotifyIcon;
$notification.Icon = [System.Drawing.SystemIcons]::Warning;
$notification.BalloonTipIcon = 'Warning';
$notification.BalloonTipTitle = 'Antigravity 審核提醒';
$notification.BalloonTipText = '簡報第 3 頁置信度過低 (0.65)，已被自動攔截，需要您進行人工審查判定！';
$notification.Visible = $true;
$notification.ShowBalloonTip(6000);
Start-Sleep -Seconds 2;
$notification.Dispose();
```

*開發規範*：Python 子進程在調用此通知時，**MUST** 配置 `creationflags=0x08000000` (CREATE_NO_WINDOW)，以確保發送警報時，桌面上 **MUST NOT** 閃爍出任何 PowerShell 黑色視窗，避免破壞工程師的開發專注力與產品質感。
