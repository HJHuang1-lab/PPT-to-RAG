# -*- coding: utf-8 -*-
"""
Step 1 of PPT to RAG Pipeline: Raw Element Extractor Module.
This module parses shapes, text frames, bullet points, tables, and notes from raw .pptx files.
Conforms strictly to RFC 2119 Step 1 Guidelines.
"""

import os
import sys
from pptx import Presentation

# Ensure UTF-8 console output
try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

class SlideElementExtractor:
    """Parses individual slides in raw presentation files and compiles structured Markdown representations."""
    
    def __init__(self, pptx_path: str):
        self.pptx_path = pptx_path
        if not os.path.exists(pptx_path):
            raise FileNotFoundError(f"❌ Extractor Error: Target presentation file not found at: {pptx_path}")
            
    def extract(self) -> list[dict]:
        """
        Parses all slides in the PPTX and builds the raw Markdown data frames.
        
        Returns:
            list[dict]: A list of dictionary objects representing slide nodes.
        """
        print(f"📖 [Step 1 Extractor] Reading presentation: {self.pptx_path} ...")
        prs = Presentation(self.pptx_path)
        slides_content = []
        
        for idx, slide in enumerate(prs.slides):
            slide_text = []
            slide_tables = []
            
            # 1. Shape parsing
            for shape in slide.shapes:
                if shape.has_text_frame:
                    for paragraph in shape.text_frame.paragraphs:
                        text_val = paragraph.text.strip()
                        if text_val:
                            # Prepend list level indicator if it's a sub-bullet point
                            if paragraph.level > 0:
                                indent = "  " * paragraph.level
                                slide_text.append(f"{indent}- {text_val}")
                            else:
                                slide_text.append(text_val)
                                
                # 2. Table parsing
                if shape.has_table:
                    table_rows = []
                    for row in shape.table.rows:
                        row_cells = [cell.text.strip() for cell in row.cells]
                        if any(row_cells):
                            # Column divider parsing
                            table_rows.append(" | ".join(row_cells))
                    if table_rows:
                        slide_tables.append("\n".join(table_rows))
                        
            # 3. Speaker notes parsing
            speaker_notes = ""
            if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
                speaker_notes = slide.notes_slide.notes_text_frame.text.strip()
                
            # Compile sequential Markdown string representing the slide components
            slide_title = slide_text[0] if slide_text else f"Slide {idx + 1}"
            # Strip markdown syntax if title has bullet indicators
            if slide_title.strip().startswith("-"):
                slide_title = slide_title.replace("-", "").strip()
                
            raw_markdown = f"### [Slide {idx + 1}] Slide Title: {slide_title}\n"
            raw_markdown += "\n**[Slide Text Contents]**:\n"
            
            if len(slide_text) > 1:
                # Exclude the title slide text and join remainder
                raw_markdown += "\n".join(slide_text[1:])
            elif len(slide_text) == 1:
                raw_markdown += slide_text[0]
            else:
                raw_markdown += "No text frames detected."
                
            if slide_tables:
                raw_markdown += "\n\n**[Tables]**:\n" + "\n".join(slide_tables)
                
            if speaker_notes:
                raw_markdown += f"\n\n**[Speaker Notes / 講者備忘]**:\n{speaker_notes}"
                
            slides_content.append({
                "slide_idx": idx + 1,
                "title": slide_title,
                "raw_markdown": raw_markdown
            })
            
        print(f"✅ [Step 1 Extractor] Completed parsing! Extracted {len(slides_content)} slides successfully.")
        return slides_content

if __name__ == "__main__":
    # Self-test code
    import sys
    if len(sys.argv) > 1:
        extractor = SlideElementExtractor(sys.argv[1])
        results = extractor.extract()
        for r in results[:1]:
            print("\n--- Diagnostic Slide Sample Markdown ---")
            print(r["raw_markdown"])
    else:
        print("Usage: python extractor.py <path_to_pptx>")
