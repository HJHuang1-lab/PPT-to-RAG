import sys
try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

from pptx import Presentation
from pptx.util import Inches, Pt

def generate_mock_pptx():
    prs = Presentation()
    # Use widescreen layout (16:9)
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    # Add a blank slide
    slide_layout = prs.slide_layouts[6] # blank layout
    slide = prs.slides.add_slide(slide_layout)

    # 1. Add Widescreen title box
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.4), Inches(12.33), Inches(1))
    tf_title = title_box.text_frame
    tf_title.word_wrap = True
    p_title = tf_title.paragraphs[0]
    p_title.text = "Yield Loss Failure Analysis Report: Product HBM-2E"
    p_title.font.name = "Arial"
    p_title.font.size = Pt(26)
    p_title.font.bold = True

    # 2. Add Content body box
    body_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(12.33), Inches(5.5))
    tf_body = body_box.text_frame
    tf_body.word_wrap = True

    def add_para(text, size=13, bold=False, space_after=6):
        p = tf_body.add_paragraph()
        p.text = text
        p.font.name = "Arial"
        p.font.size = Pt(size)
        p.font.bold = bold
        p.space_after = Pt(space_after)
        return p

    add_para("📊 Engineering Classification:", size=16, bold=True, space_after=8)
    add_para("- Tech Node: 16nm", size=13, bold=False)
    add_para("- Device ID: D1C", size=13, bold=False)
    add_para("- Station / Step: Metal Etch", size=13, bold=False)
    
    add_para("\n🔍 Symptom & Anomaly Description:", size=16, bold=True, space_after=8)
    add_para("Electrical test showed a severe WAT Vth drift on metal line. Defect inspection scanned a signature of polymer residue.", size=13, bold=False)

    add_para("\n🔬 Failure Analysis & Results:", size=16, bold=True, space_after=8)
    add_para("- Fail Mode: Gate oxide plasma damage and polymer bridging.", size=13, bold=False)
    add_para("- Evidence / PFA: SEM and TEM image analysis showed 20nm spacing bridge.", size=13, bold=False)
    add_para("- Corrective Action: Adjusted plasma power in reaction chamber A and performed wet clean.", size=13, bold=False)
    add_para("- Summary: Silicon gate breakdown was confirmed due to high charge buildup.", size=13, bold=False)

    # 3. Add Speaker Notes containing metadata (doc_id, owner, links)
    notes_slide = slide.notes_slide
    notes_tf = notes_slide.notes_text_frame
    notes_tf.text = (
        "Author: Daniel (Yield Enhancement Section)\n"
        "Document ID: YE-2026-HBM\n"
        "Source Link: http://internal-server/pfa/ye-2026-hbm.pdf"
    )

    prs.save("mock_test_slide.pptx")
    print("✅ 成功生成模擬簡報測試檔：mock_test_slide.pptx")

if __name__ == "__main__":
    generate_mock_pptx()
