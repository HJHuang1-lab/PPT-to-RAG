# -*- coding: utf-8 -*-
"""
Step 3 of PPT to RAG Pipeline: Human-in-the-Loop Verification Gateway.
This module intercepts low-confidence data and fires Windows alerts and terminal CLI checkpoints.
Conforms strictly to RFC 2119 Step 3 Guidelines.
"""

import sys
import json
import subprocess

# Ensure UTF-8 console output
try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

# Standard ANSI escape codes for beautiful styling
COLOR_HEADER = '\033[95m'
COLOR_BLUE = '\033[94m'
COLOR_GREEN = '\033[92m'
COLOR_YELLOW = '\033[93m'
COLOR_RED = '\033[91m'
COLOR_BOLD = '\033[1m'
COLOR_RESET = '\033[0m'

def trigger_windows_toast(title: str, text: str):
    """
    Step 3.2: Dispatches native Windows Balloon NotifyIcon alerts asynchronously
    using a silent non-blocking background PowerShell thread.
    """
    try:
        ps_title = title.replace("'", "''")
        ps_text = text.replace("'", "''")
        
        # Load Windows Forms System tray NotifyIcon API in PowerShell script block
        ps_command = f"""
        [void] [System.Reflection.Assembly]::LoadWithPartialName('System.Windows.Forms');
        $notification = New-Object System.Windows.Forms.NotifyIcon;
        $notification.Icon = [System.Drawing.SystemIcons]::Warning;
        $notification.BalloonTipIcon = 'Warning';
        $notification.BalloonTipTitle = '{ps_title}';
        $notification.BalloonTipText = '{ps_text}';
        $notification.Visible = $true;
        $notification.ShowBalloonTip(6000);
        Start-Sleep -Seconds 2;
        $notification.Dispose();
        """
        
        # Run windowless powershell process asynchronously
        subprocess.Popen(
            ["powershell", "-NoProfile", "-Command", ps_command],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=0x08000000 # CREATE_NO_WINDOW
        )
        print(f"🔔 {COLOR_GREEN}[HITL Notification] Fired Windows tray alert successfully.{COLOR_RESET}")
    except Exception as e:
        print(f"⚠️ [HITL Notification] Failed to trigger Windows Balloon NotifyIcon: {e}")

def human_in_the_loop_checkpoint(slide_idx: int, data: dict, conf_score: float) -> tuple[dict, bool]:
    """
    Step 3.3: Interactive Terminal Control Interface. Intercepts low-confidence extractions.
    """
    # Trigger native tray alert asynchronously
    trigger_windows_toast(
        "[Pipeline Verification Required]", 
        f"Slide {slide_idx} parsed with low confidence ({conf_score}). Manual approval intercepted!"
    )
    
    # ANSI format helper for JSON rendering
    raw_json_str = json.dumps(data, ensure_ascii=False, indent=2)
    # Color-code Inferred and N/A markers to stand out
    formatted_json = raw_json_str.replace("(Inferred)", f"{COLOR_YELLOW}(Inferred){COLOR_BLUE}")
    formatted_json = formatted_json.replace('"N/A"', f'"{COLOR_RED}N/A{COLOR_BLUE}"')
    
    while True:
        print("\n" + f"{COLOR_RED}{COLOR_BOLD}═" * 72 + COLOR_RESET)
        print(f"⚠️  {COLOR_RED}{COLOR_BOLD}[HUMAN-IN-THE-LOOP SAFETY CHECKPOINT]{COLOR_RESET}")
        print(f"📊 Slide: {COLOR_BLUE}{slide_idx}{COLOR_RESET} | Confidence Score: {COLOR_RED}{COLOR_BOLD}{conf_score:.2f}{COLOR_RESET} (Safety Threshold: 0.80)")
        print(f"{COLOR_RED}{COLOR_BOLD}═" * 72 + COLOR_RESET)
        print(f"🔍 Current Staging Extracted Fields:")
        print(f"{COLOR_BLUE}{formatted_json}{COLOR_RESET}")
        print(f"{COLOR_RED}{COLOR_BOLD}═" * 72 + COLOR_RESET)
        
        choice = input(
            f"\n👉 Enter Action [{COLOR_GREEN}A: Approve{COLOR_RESET} | {COLOR_RED}R: Reject{COLOR_RESET} | {COLOR_YELLOW}E: Edit fields{COLOR_RESET}]: "
        ).strip().upper()
        
        if choice == 'A':
            print(f"🟢 {COLOR_GREEN}Success: Approved! Marking this slide node as Approved.{COLOR_RESET}")
            # Add verification timestamp
            data["verification_status"] = "Approved"
            return data, True
            
        elif choice == 'R':
            print(f"🔴 {COLOR_RED}Warning: Rejected! This slide record will be completely discarded.{COLOR_RESET}")
            return {}, False
            
        elif choice == 'E':
            print(f"\n✏️  {COLOR_YELLOW}{COLOR_BOLD}[Field Editor Mode]{COLOR_RESET}")
            print(f"   Format: {COLOR_BLUE}field_name = new_value{COLOR_RESET} (e.g. {COLOR_BLUE}root_cause = Spacing gap leakage{COLOR_RESET})")
            print(f"   Enter '{COLOR_GREEN}OK{COLOR_RESET}' to finish editing and return to command gate.")
            
            while True:
                edit_input = input(f"   {COLOR_BOLD}Edit line >{COLOR_RESET} ").strip()
                if edit_input.upper() == 'OK':
                    # Recalculate confidence score after edit
                    # Simulating a higher score since human edited it
                    conf_score = 1.0
                    break
                if "=" in edit_input:
                    f_name, f_val = edit_input.split("=", 1)
                    f_name = f_name.strip()
                    f_val = f_val.strip()
                    
                    found = False
                    # Search and update inside categorised dict
                    for cat_name, fields in data.items():
                        if isinstance(fields, dict) and f_name in fields:
                            # Strip inferred markers if user supplies exact value
                            fields[f_name] = f_val
                            found = True
                            print(f"   ✅ Changed field {COLOR_GREEN}{f_name}{COLOR_RESET} to: {COLOR_BLUE}{f_val}{COLOR_RESET}")
                            break
                    if not found:
                        print(f"   ❌ Error: Field name '{f_name}' not found in engineering schema. Please check spelling.")
                else:
                    print("   ❌ Error format! MUST be: field_name = value. Or type 'OK' to save.")
            
            # Recalculate colorized display
            raw_json_str = json.dumps(data, ensure_ascii=False, indent=2)
            formatted_json = raw_json_str.replace("(Inferred)", f"{COLOR_YELLOW}(Inferred){COLOR_BLUE}")
            formatted_json = formatted_json.replace('"N/A"', f'"{COLOR_RED}N/A{COLOR_BLUE}"')
            
        else:
            print("❌ Invalid command! Please enter A, R, or E.")
            
if __name__ == "__main__":
    # Diagnostics hitl interface run
    sample = {
      "01_basic_positioning": {"doc_id": "TEST-123", "owner": "Daniel"},
      "02_engineering_category": {"tech": "N/A", "step": "Metal Etch (Inferred)"},
      "03_issue_description": {"issue_type": "N/A", "symptom": "Gate oxide drift"},
      "04_analysis_results": {"root_cause": "N/A", "action": "Wet clean done"}
    }
    human_in_the_loop_checkpoint(1, sample, 0.45)
