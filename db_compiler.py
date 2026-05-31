# -*- coding: utf-8 -*-
"""
Step 4 of PPT to RAG Pipeline: Database Compiler Module.
This module compiles approved JSON objects and updates the RAG database file safely.
Conforms strictly to RFC 2119 Step 4 Guidelines.
"""

import os
import sys
import json

# Ensure UTF-8 console output
try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

class RAGDatabaseCompiler:
    """Manages transactional write updates and deduplication tasks on the database file."""
    
    def __init__(self, db_path: str = "extracted_memory_db.json"):
        self.db_path = db_path
        
    def _read_db(self) -> list:
        if not os.path.exists(self.db_path):
            return []
        try:
            with open(self.db_path, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    return []
                return json.loads(content)
        except Exception as e:
            print(f"⚠️ [Step 4 Compiler] Error reading database file: {e}. Starting with empty array.")
            return []
            
    def _write_db(self, records: list) -> bool:
        try:
            with open(self.db_path, "w", encoding="utf-8") as f:
                json.dump(records, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"❌ [Step 4 Compiler] Atomic write exception on database: {e}")
            return False

    def compile(self, new_records: list[dict]) -> int:
        """
        Ingests a list of new records, merges them into the existing database, and removes duplicates.
        
        Returns:
            int: The total count of active records stored.
        """
        if not new_records:
            print("⚠️ [Step 4 Compiler] Ingestion buffer empty. No records processed.")
            return len(self._read_db())
            
        existing_records = self._read_db()
        print(f"📥 [Step 4 Compiler] Ingesting {len(new_records)} slide records into RAG base (Existing size: {len(existing_records)})...")
        
        merged_count = 0
        for nr in new_records:
            # Duplicate checks: identical doc_id and source_file slide references
            doc_id = nr.get("01_basic_positioning", {}).get("doc_id")
            source_file = nr.get("01_basic_positioning", {}).get("source_file")
            
            # Find and remove previous duplicate versions to overwrite
            is_dup = False
            for idx, er in enumerate(existing_records):
                er_doc_id = er.get("01_basic_positioning", {}).get("doc_id")
                er_source_file = er.get("01_basic_positioning", {}).get("source_file")
                
                if er_doc_id == doc_id and er_source_file == source_file:
                    existing_records[idx] = nr # Overwrite duplicate
                    is_dup = True
                    merged_count += 1
                    break
                    
            if not is_dup:
                existing_records.append(nr)
                
        # Write back to physical storage file
        if self._write_db(existing_records):
            print(f"💾 [Step 4 Compiler] Database saved successfully!")
            print(f"📈 Summary: Overwrote {merged_count} duplicates | Ingested total records: {len(existing_records)}")
        else:
            print("❌ [Step 4 Compiler] Error writing database flushes.")
            
        return len(existing_records)

if __name__ == "__main__":
    # Diagnostics test run
    compiler = RAGDatabaseCompiler("test_memory_db.json")
    sample = [{
      "01_basic_positioning": {"doc_id": "TEST-123", "source_file": "sample.pptx"},
      "02_engineering_category": {"tech": "16nm"}
    }]
    compiler.compile(sample)
    if os.path.exists("test_memory_db.json"):
        os.remove("test_memory_db.json")
