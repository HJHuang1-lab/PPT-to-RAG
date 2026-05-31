# -*- coding: utf-8 -*-
"""
Downstream RAG Search & Validation Engine for PPT to RAG.
Queries memory JSON database using keyword indexing and prints aligned results.
Conforms strictly to RFC 2119 Step 4 Guidelines.
"""

import os
import sys
import json
import argparse

# Ensure UTF-8 console output
try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

COLOR_HEADER = '\033[95m'
COLOR_BLUE = '\033[94m'
COLOR_GREEN = '\033[92m'
COLOR_YELLOW = '\033[93m'
COLOR_RED = '\033[91m'
COLOR_BOLD = '\033[1m'
COLOR_RESET = '\033[0m'

class RAGQueryEngine:
    """Downstream search utility to query compiled RAG JSON nodes."""
    
    def __init__(self, db_path: str = "extracted_memory_db.json"):
        self.db_path = db_path
        self.db = self._load_db()
        
    def _load_db(self) -> list:
        if not os.path.exists(self.db_path):
            print(f"❌ Error: Database file not found at: {self.db_path}. Please execute pipeline main.py first.")
            sys.exit(1)
        try:
            with open(self.db_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ Error reading database file: {e}")
            sys.exit(1)
            
    def search(self, query: str) -> list[tuple[dict, float]]:
        """
        Executes basic keyword scoring across critical schema dimensions.
        """
        query_words = query.lower().split()
        results = []
        
        for record in self.db:
            score = 0.0
            # Accumulate scores on key fields
            text_areas = [
                (record.get("04_analysis_results", {}).get("root_cause", ""), 3.0),
                (record.get("03_issue_description", {}).get("symptom", ""), 2.0),
                (record.get("04_analysis_results", {}).get("action", ""), 1.5),
                (record.get("04_analysis_results", {}).get("conclusion", ""), 1.5),
                (record.get("02_engineering_category", {}).get("tech", ""), 1.0),
                (record.get("02_engineering_category", {}).get("step", ""), 1.0)
            ]
            
            for content, weight in text_areas:
                content_lower = str(content).lower()
                for word in query_words:
                    if word in content_lower:
                        score += weight
                        
            if score > 0.0:
                results.append((record, score))
                
        # Sort by match score in descending order
        results.sort(key=lambda x: x[1], reverse=True)
        return results

def main():
    parser = argparse.ArgumentParser(description="Query PPT-to-RAG compiled knowledge database.")
    parser.add_argument("--query", "-q", type=str, required=True, help="Keyword query string to search RAG memory elements.")
    args = parser.parse_args()
    
    engine = RAGQueryEngine()
    matches = engine.search(args.query)
    
    print("\n" + f"{COLOR_HEADER}{COLOR_BOLD}========================================================================{COLOR_RESET}")
    print(f"🔍 {COLOR_BOLD}[RAG SEMANTIC SEARCH ENGINE - QUERY: '{args.query}']{COLOR_RESET}")
    print(f"{COLOR_HEADER}{COLOR_BOLD}========================================================================{COLOR_RESET}")
    
    if not matches:
        print(f"⚠️  No matching entries found in RAG memory for: '{args.query}'")
        print(f"{COLOR_HEADER}========================================================================{COLOR_RESET}\n")
        return
        
    print(f"📈 Found {len(matches)} matching RAG records:\n")
    for idx, (rec, score) in enumerate(matches):
        basic = rec.get("01_basic_positioning", {})
        eng = rec.get("02_engineering_category", {})
        issue = rec.get("03_issue_description", {})
        results = rec.get("04_analysis_results", {})
        
        print(f"{COLOR_BOLD}[Match #{idx + 1}] - Score: {score:.1f} (Doc: {basic.get('doc_id')}) - Ver: {rec.get('verification_status', 'Unknown')}{COLOR_RESET}")
        print(f"  📁 Source PPTX : {COLOR_BLUE}{basic.get('source_file')}{COLOR_RESET}")
        print(f"  👤 Engineer   : {basic.get('owner')}")
        print(f"  ⚙️  Technology : {COLOR_GREEN}{eng.get('tech')}{COLOR_RESET} | Step: {COLOR_GREEN}{eng.get('step')}{COLOR_RESET}")
        print(f"  🔬 Symptom    : {issue.get('symptom')}")
        print(f"  🔥 Root Cause : {COLOR_YELLOW}{results.get('root_cause')}{COLOR_RESET}")
        print(f"  🛠️  Action     : {results.get('action')}")
        print(f"  🏁 Conclusion : {results.get('conclusion')}")
        print(f"  🖼️  Evidence   : {results.get('evidence')}")
        print("-" * 72)
        
    print(f"{COLOR_HEADER}{COLOR_BOLD}========================================================================{COLOR_RESET}\n")

if __name__ == "__main__":
    main()
