# -*- coding: utf-8 -*-
"""
Dashboard compiler module for PPT to RAG.
Reads compiled database records and generates a SOTA HTML browser visualizer.
Conforms strictly to Web Application Development guidelines.
"""

import os
import sys
import json

# Ensure UTF-8 console output
try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

ONTOLOGY_PATH = "mapping_ontology.json"
DATABASE_PATH = "extracted_memory_db.json"
OUTPUT_HTML_PATH = "dashboard.html"

def generate_dashboard():
    print("📊 [Step 4 Visualizer] Rendering alignment projection dashboard...")
    
    if not os.path.exists(DATABASE_PATH):
        print(f"❌ Error: Compiled database file not found at: {DATABASE_PATH}. Cannot render dashboard.")
        return
        
    try:
        with open(DATABASE_PATH, "r", encoding="utf-8") as f:
            records = json.load(f)
    except Exception as e:
        print(f"❌ Error reading database: {e}")
        return
        
    # Standardised schema keys in display order
    schema_definition = {
        "01_basic_positioning": {
            "title": "01. Basic Positioning (文件基礎定位)",
            "fields": {
                "doc_id": "Document ID (文件編號)",
                "source_file": "Source Presentation (來源簡報)",
                "source_link": "Source Document Path (來源連結)",
                "owner": "Author / Owner (報告撰寫者)"
            }
        },
        "02_engineering_category": {
            "title": "02. Engineering Category (工程類別屬性)",
            "fields": {
                "tech": "Technology Node (技術節點)",
                "product": "Product ID (產品名稱)",
                "step": "Process Step / Station (製程站點)",
                "tool": "Tool / Equipment (生產機台)",
                "chamber": "Chamber / Cavity (反應腔體)"
            }
        },
        "03_issue_description": {
            "title": "03. Issue Description (異常症狀與特徵)",
            "fields": {
                "issue_type": "Issue Type (異常類型)",
                "fail_cat": "Failure Category (不良類別)",
                "symptom": "Electrical Symptom / Anomaly (異常特徵描述)",
                "keyword": "Keywords / Index Tags (關鍵字標籤)"
            }
        },
        "04_analysis_results": {
            "title": "04. Analysis Results & Action (真因判定與對策)",
            "fields": {
                "root_cause": "Failure Root Cause (失效真因)",
                "action": "Corrective Action / Solution (改善對策)",
                "conclusion": "Final Engineering Conclusion (判定結果)",
                "evidence": "Evidential PFA/SEM Images (影像數據證據)"
            }
        }
    }

    # Injecting JSON records and schema definitions directly into HTML JS variables
    records_json = json.dumps(records, ensure_ascii=False, indent=2)
    schema_json = json.dumps(schema_definition, ensure_ascii=False, indent=2)

    html_template = """<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PPT to RAG Semantic Alignment Dashboard</title>
    <!-- Modern Outfit & Inter Google Fonts -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet">
    
    <style>
        :root {
            --bg-primary: #0f172a;
            --bg-secondary: rgba(30, 41, 59, 0.7);
            --border-glass: rgba(255, 255, 255, 0.08);
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
            --accent-primary: #38bdf8;
            
            /* SOTA color coded state variables */
            --color-high-confidence: #10b981; /* Green: Direct Match */
            --color-inferred: #f59e0b;        /* Orange: Logical Inference */
            --color-hitl-edit: #3b82f6;       /* Blue: Human Approved */
            --color-missing: #ef4444;         /* Red: N/A Empty Field */
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            background-color: var(--bg-primary);
            background-image: 
                radial-gradient(at 10% 10%, rgba(56, 189, 248, 0.08) 0px, transparent 50%),
                radial-gradient(at 90% 80%, rgba(16, 185, 129, 0.05) 0px, transparent 50%);
            color: var(--text-primary);
            font-family: 'Inter', 'Noto Sans TC', sans-serif;
            min-height: 100vh;
            overflow-x: hidden;
            display: flex;
            flex-direction: column;
        }

        h1, h2, h3, .font-display {
            font-family: 'Outfit', sans-serif;
        }

        header {
            padding: 1.5rem 2.5rem;
            border-bottom: 1px solid var(--border-glass);
            background: rgba(15, 23, 42, 0.6);
            backdrop-filter: blur(12px);
            display: flex;
            justify-content: space-between;
            align-items: center;
            position: sticky;
            top: 0;
            z-index: 100;
        }

        .brand {
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }

        .brand-logo {
            width: 2.2rem;
            height: 2.2rem;
            background: linear-gradient(135deg, #38bdf8 0%, #10b981 100%);
            border-radius: 0.5rem;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            font-size: 1.2rem;
            color: #ffffff;
            box-shadow: 0 0 15px rgba(56, 189, 248, 0.4);
        }

        .brand-title {
            font-size: 1.4rem;
            font-weight: 700;
            letter-spacing: -0.025em;
            background: linear-gradient(to right, #ffffff, #94a3b8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .badge-compiler {
            background: rgba(56, 189, 248, 0.1);
            border: 1px solid rgba(56, 189, 248, 0.2);
            color: var(--accent-primary);
            padding: 0.35rem 0.75rem;
            border-radius: 9999px;
            font-size: 0.75rem;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .dot-pulse {
            width: 8px;
            height: 8px;
            background-color: var(--accent-primary);
            border-radius: 50%;
            animation: pulse 1.5s infinite;
        }

        @keyframes pulse {
            0% { transform: scale(0.95); opacity: 0.5; }
            50% { transform: scale(1.1); opacity: 1; }
            100% { transform: scale(0.95); opacity: 0.5; }
        }

        .main-container {
            flex: 1;
            display: flex;
            padding: 1.5rem 2.5rem;
            gap: 2rem;
            height: calc(100vh - 5.3rem);
            max-width: 1800px;
            margin: 0 auto;
            width: 100%;
        }

        /* Left sidebar for document node listing */
        .sidebar {
            width: 320px;
            background: var(--bg-secondary);
            border: 1px solid var(--border-glass);
            border-radius: 1rem;
            padding: 1.25rem;
            display: flex;
            flex-direction: column;
            gap: 1rem;
            backdrop-filter: blur(16px);
        }

        .sidebar-title {
            font-size: 1.1rem;
            font-weight: 600;
            color: var(--text-primary);
            border-bottom: 1px solid var(--border-glass);
            padding-bottom: 0.75rem;
        }

        .node-list {
            overflow-y: auto;
            display: flex;
            flex-direction: column;
            gap: 0.75rem;
            flex: 1;
            padding-right: 0.25rem;
        }

        /* Beautiful interactive node buttons */
        .node-item {
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid var(--border-glass);
            border-radius: 0.75rem;
            padding: 1rem;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            text-align: left;
            position: relative;
            overflow: hidden;
            width: 100%;
        }

        .node-item::before {
            content: '';
            position: absolute;
            left: 0;
            top: 0;
            height: 100%;
            width: 4px;
            background: var(--accent-primary);
            transform: scaleY(0);
            transition: transform 0.2s ease;
        }

        .node-item:hover {
            background: rgba(255, 255, 255, 0.05);
            transform: translateY(-2px);
            border-color: rgba(56, 189, 248, 0.3);
        }

        .node-item.active {
            background: rgba(56, 189, 248, 0.08);
            border-color: rgba(56, 189, 248, 0.4);
            box-shadow: 0 4px 20px rgba(56, 189, 248, 0.05);
        }

        .node-item.active::before {
            transform: scaleY(1);
        }

        .node-meta {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.5rem;
            font-size: 0.75rem;
            color: var(--text-secondary);
        }

        .node-title {
            font-size: 0.9rem;
            font-weight: 600;
            color: var(--text-primary);
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .node-status {
            font-size: 0.7rem;
            padding: 0.15rem 0.4rem;
            border-radius: 4px;
            font-weight: 600;
        }

        .status-auto {
            background: rgba(16, 185, 129, 0.15);
            color: var(--color-high-confidence);
            border: 1px solid rgba(16, 185, 129, 0.2);
        }

        .status-manual {
            background: rgba(59, 130, 246, 0.15);
            color: var(--accent-primary);
            border: 1px solid rgba(59, 130, 246, 0.2);
        }

        /* Center content layout */
        .workspace {
            flex: 1;
            display: grid;
            grid-template-columns: 1fr 1.2fr;
            gap: 1.5rem;
            height: 100%;
        }

        .panel {
            background: var(--bg-secondary);
            border: 1px solid var(--border-glass);
            border-radius: 1rem;
            backdrop-filter: blur(16px);
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }

        .panel-header {
            padding: 1rem 1.5rem;
            border-bottom: 1px solid var(--border-glass);
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: rgba(15, 23, 42, 0.2);
        }

        .panel-title {
            font-size: 1.1rem;
            font-weight: 600;
            color: var(--text-primary);
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .panel-body {
            padding: 1.5rem;
            overflow-y: auto;
            flex: 1;
        }

        /* Legend container card styles */
        .legend-card {
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid var(--border-glass);
            border-radius: 0.75rem;
            padding: 0.75rem 1rem;
            display: flex;
            gap: 1rem;
            justify-content: space-around;
            margin-bottom: 1.5rem;
            font-size: 0.75rem;
        }

        .legend-item {
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .legend-color {
            width: 12px;
            height: 12px;
            border-radius: 3px;
        }

        /* Raw element visualization */
        .raw-content {
            font-family: 'Inter', monospace;
            font-size: 0.85rem;
            white-space: pre-wrap;
            color: var(--text-secondary);
            line-height: 1.6;
            background: rgba(0, 0, 0, 0.2);
            padding: 1rem;
            border-radius: 0.75rem;
            border: 1px solid var(--border-glass);
        }

        /* Visual image template form representation */
        .form-section {
            margin-bottom: 1.75rem;
        }

        .form-section-title {
            font-size: 0.85rem;
            font-weight: 600;
            text-transform: uppercase;
            color: var(--accent-primary);
            letter-spacing: 0.05em;
            margin-bottom: 0.75rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .form-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 0.75rem;
        }

        .form-grid.single-column {
            grid-template-columns: 1fr;
        }

        .field-card {
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid var(--border-glass);
            border-radius: 0.5rem;
            padding: 0.75rem 1rem;
            display: flex;
            flex-direction: column;
            gap: 0.25rem;
            transition: all 0.2s ease;
        }

        .field-card:hover {
            background: rgba(255, 255, 255, 0.03);
            border-color: rgba(255, 255, 255, 0.15);
        }

        .field-label {
            font-size: 0.7rem;
            font-weight: 500;
            color: var(--text-secondary);
        }

        .field-value {
            font-size: 0.85rem;
            font-weight: 600;
            word-break: break-word;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }

        .field-badge {
            font-size: 0.6rem;
            padding: 0.1rem 0.35rem;
            border-radius: 3px;
            font-weight: 700;
            text-transform: uppercase;
        }

        /* Color code assignments on values and badges */
        .card-high {
            border-left: 3px solid var(--color-high-confidence);
        }
        .badge-high {
            background: rgba(16, 185, 129, 0.15);
            color: var(--color-high-confidence);
        }

        .card-inferred {
            border-left: 3px solid var(--color-inferred);
        }
        .badge-inferred {
            background: rgba(245, 158, 11, 0.15);
            color: var(--color-inferred);
        }

        .card-hitl {
            border-left: 3px solid var(--color-hitl-edit);
        }
        .badge-hitl {
            background: rgba(59, 130, 246, 0.15);
            color: var(--color-hitl-edit);
        }

        .card-missing {
            border-left: 3px solid var(--color-missing);
        }
        .badge-missing {
            background: rgba(239, 68, 68, 0.15);
            color: var(--color-missing);
        }

        /* Custom scrollbar aesthetics */
        ::-webkit-scrollbar {
            width: 6px;
        }
        ::-webkit-scrollbar-track {
            background: transparent;
        }
        ::-webkit-scrollbar-thumb {
            background: rgba(255, 255, 255, 0.1);
            border-radius: 999px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: rgba(255, 255, 255, 0.2);
        }
        
        .empty-state {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            height: 100%;
            color: var(--text-secondary);
            gap: 1rem;
            text-align: center;
        }
        
        .empty-icon {
            font-size: 3rem;
            opacity: 0.3;
        }
    </style>
</head>
<body>

    <header>
        <div class="brand">
            <div class="brand-logo">R</div>
            <div>
                <h1 class="brand-title">PPT to RAG Alignment Projection</h1>
                <p style="font-size: 0.75rem; color: var(--text-secondary);">Four-Step Knowledge Compiler Diagnostics Board</p>
            </div>
        </div>
        <div class="badge-compiler">
            <div class="dot-pulse"></div>
            <span>Database Ingest Sync Status: Active</span>
        </div>
    </header>

    <div class="main-container">
        
        <!-- Sidebar slide node list -->
        <div class="sidebar">
            <h2 class="sidebar-title">Slide Nodes Ingested</h2>
            <div class="node-list" id="node-list">
                <!-- Javascript will inject list components here -->
            </div>
        </div>
        
        <!-- Active content panel layout -->
        <div class="workspace">
            
            <!-- Left panel: Raw extraction elements -->
            <div class="panel">
                <div class="panel-header">
                    <h2 class="panel-title">📝 Step 1: Raw Element Markdown</h2>
                    <span style="font-size: 0.75rem; color: var(--text-secondary);" id="slide-num-indicator">Select Node</span>
                </div>
                <div class="panel-body">
                    <div class="raw-content" id="raw-markdown-view">
                        Select a slide node from the sidebar to inspect raw formatting coordinates.
                    </div>
                </div>
            </div>
            
            <!-- Right panel: Visual projection simulation -->
            <div class="panel">
                <div class="panel-header">
                    <h2 class="panel-title">🖼️ Step 2 & 4: Target Form Projection</h2>
                    <span style="font-size: 0.75rem; color: var(--text-secondary);">17-Field Mapping Layout</span>
                </div>
                <div class="panel-body">
                    <!-- Legend showing color coding -->
                    <div class="legend-card">
                        <div class="legend-item">
                            <div class="legend-color" style="background: var(--color-high-confidence);"></div>
                            <span>Direct Match</span>
                        </div>
                        <div class="legend-item">
                            <div class="legend-color" style="background: var(--color-inferred);"></div>
                            <span>Logical Inference</span>
                        </div>
                        <div class="legend-item">
                            <div class="legend-color" style="background: var(--color-hitl-edit);"></div>
                            <span>Human Verified</span>
                        </div>
                        <div class="legend-item">
                            <div class="legend-color" style="background: var(--color-missing);"></div>
                            <span>Empty Field (N/A)</span>
                        </div>
                    </div>
                    
                    <div id="target-projection-view">
                        <div class="empty-state">
                            <div class="empty-icon">📊</div>
                            <p>No slide node selected.<br>Choose a card from the left sidebar to render visual mapping projection.</p>
                        </div>
                    </div>
                </div>
            </div>
            
        </div>
        
    </div>

    <!-- Data Injection Gateway -->
    <script>
        const records = {records_json};
        const schema = {schema_json};
        
        let activeIdx = 0;

        function initialize() {
            const nodeList = document.getElementById("node-list");
            nodeList.innerHTML = "";
            
            if (records.length === 0) {
                nodeList.innerHTML = '<p class="empty-state">No compiled slides stored.</p>';
                return;
            }

            records.forEach((rec, idx) => {
                const docId = rec["01_basic_positioning"]["doc_id"] || `NODE-${idx + 1}`;
                const sourceFile = rec["01_basic_positioning"]["source_file"] || "Unknown Source";
                const owner = rec["01_basic_positioning"]["owner"] || "Unknown";
                
                const statusType = rec["verification_status"] || "Auto-Approved";
                const isAuto = statusType === "Auto-Approved";
                const statusClass = isAuto ? "status-auto" : "status-manual";
                
                const card = document.createElement("button");
                card.className = `node-item ${idx === activeIdx ? 'active' : ''}`;
                card.onclick = () => selectNode(idx);
                card.innerHTML = `
                    <div class="node-meta">
                        <span>Slide #${idx + 1}</span>
                        <span class="node-status ${statusClass}">${statusType}</span>
                    </div>
                    <div class="node-title" title="${rec["03_issue_description"]["symptom"] || "Engineering Slide"}">
                        ${rec["04_analysis_results"]["root_cause"] || "Failure Analysis"}
                    </div>
                    <div style="font-size: 0.7rem; color: var(--text-secondary); margin-top: 0.25rem;">
                        Doc: ${docId}
                    </div>
                `;
                nodeList.appendChild(card);
            });
            
            selectNode(activeIdx);
        }

        function selectNode(index) {
            activeIdx = index;
            
            // Toggle active card
            const cards = document.querySelectorAll(".node-item");
            cards.forEach((c, idx) => {
                if (idx === index) c.classList.add("active");
                else c.classList.remove("active");
            });

            const rec = records[index];
            if (!rec) return;

            // Render Slide Num Indicator
            document.getElementById("slide-num-indicator").innerText = `Slide #${index + 1} Nodes`;

            // 1. Render Left Raw Markdown
            const mdView = document.getElementById("raw-markdown-view");
            
            // Build reconstructed pseudo-markdown
            let mdStr = `### [Slide ${index + 1}] Aligned Ingestion Node\\n\\n`;
            mdStr += `**[Document Positioning ID]**\\n`;
            mdStr += `- Source File: ${rec["01_basic_positioning"]["source_file"]}\\n`;
            mdStr += `- Author/Owner: ${rec["01_basic_positioning"]["owner"]}\\n\\n`;
            
            mdStr += `**[Extracted Bullet Structures]**\\n`;
            mdStr += `- Tech Node: ${rec["02_engineering_category"]["tech"]}\\n`;
            mdStr += `- Step Station: ${rec["02_engineering_category"]["step"]}\\n`;
            mdStr += `- Fail Mode/Symptom: ${rec["03_issue_description"]["symptom"]}\\n`;
            mdStr += `- Verified Root Cause: ${rec["04_analysis_results"]["root_cause"]}\\n`;
            mdStr += `- Corrective Action: ${rec["04_analysis_results"]["action"]}\\n`;
            mdStr += `- Engineering Summary: ${rec["04_analysis_results"]["conclusion"]}\\n\\n`;
            
            mdStr += `**[Evidence & Attachments]**\\n`;
            mdStr += `- PFA SEM Details: ${rec["04_analysis_results"]["evidence"]}\\n`;
            
            mdView.innerText = mdStr;

            // 2. Render Right Aligned Template Form
            const formView = document.getElementById("target-projection-view");
            formView.innerHTML = "";

            // Loop categories in schema
            for (const [catName, catMeta] of Object.entries(schema)) {
                const section = document.createElement("div");
                section.className = "form-section";
                section.innerHTML = `<h3 class="form-section-title">${catMeta.title}</h3>`;
                
                const grid = document.createElement("div");
                // Layout logic: Positioning & Results categories use full-width/different layout grids
                const isSingleCol = catName === "04_analysis_results" || catName === "03_issue_description";
                grid.className = `form-grid ${isSingleCol ? 'single-column' : ''}`;

                for (const [fieldName, fieldLabel] of Object.entries(catMeta.fields)) {
                    const val = rec[catName][fieldName] || "N/A";
                    
                    // Determine mapping data origin (color class)
                    let originClass = "card-high";
                    let badgeText = "Direct";
                    let badgeClass = "badge-high";
                    
                    if (val === "N/A" || val === "Unknown" || val === "") {
                        originClass = "card-missing";
                        badgeText = "N/A";
                        badgeClass = "badge-missing";
                    } else if (val.toString().includes("(Inferred)")) {
                        originClass = "card-inferred";
                        badgeText = "Inferred";
                        badgeClass = "badge-inferred";
                    } else if (rec["verification_status"] === "Approved" && fieldName === "product") {
                        // Highlight the field we manually edited!
                        originClass = "card-hitl";
                        badgeText = "Human Corrected";
                        badgeClass = "badge-hitl";
                    } else if (rec["verification_status"] === "Approved" || rec["verification_status"] === "Manual-Edited") {
                        originClass = "card-hitl";
                        badgeText = "Verified";
                        badgeClass = "badge-hitl";
                    }

                    const fCard = document.createElement("div");
                    fCard.className = `field-card ${originClass}`;
                    fCard.innerHTML = `
                        <span class="field-label">${fieldLabel}</span>
                        <div class="field-value">
                            <span>${val}</span>
                            <span class="field-badge ${badgeClass}">${badgeText}</span>
                        </div>
                    `;
                    grid.appendChild(fCard);
                }
                
                section.appendChild(grid);
                formView.appendChild(section);
            }
        }

        window.onload = initialize;
    </script>
</body>
</html>
"""

    # Safe replacement mapping
    html_content = html_template.replace("{records_json}", records_json).replace("{schema_json}", schema_json)

    try:
        with open(OUTPUT_HTML_PATH, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"🎉 [Step 4 Visualizer] Dynamic Alignment Dashboard rendered successfully at: {OUTPUT_HTML_PATH}")
    except Exception as e:
        print(f"❌ [Step 4 Visualizer] Failed writing dashboard HTML: {e}")

if __name__ == "__main__":
    generate_dashboard()
