from pathlib import Path
import json, hashlib, re
import pymupdf as fitz

B = Path(__file__).parent
old = fitz.open(B / 'approved_before.pdf')
pdf = B / 'Form_3_English_March_2027_Units_5_6.pdf'
new = fitz.open(pdf)
previous = fitz.open(B / 'before_five_questions.pdf')
assert len(old) == 45 and len(previous) == len(new) == 47

def new_page_number(old_number):
    return old_number if old_number <= 21 else old_number + (1 if old_number == 22 else 2)

changed = []
page_mapping = []
for i in range(45):
    j = new_page_number(i + 1) - 1
    clip = fitz.Rect(0, 0, new[j].rect.width, 805)
    a = old[i].get_pixmap(matrix=fitz.Matrix(1, 1), clip=clip, alpha=False)
    b = new[j].get_pixmap(matrix=fitz.Matrix(1, 1), clip=clip, alpha=False)
    if hashlib.sha256(a.samples).digest() != hashlib.sha256(b.samples).digest():
        changed.append(i + 1)
    page_mapping.append([i+1,j+1])
assert changed == [11, 20, 21, 22], changed
latest_changed = []
for i in range(47):
    a = previous[i].get_pixmap(matrix=fitz.Matrix(1,1), alpha=False)
    b = new[i].get_pixmap(matrix=fitz.Matrix(1,1), alpha=False)
    if hashlib.sha256(a.samples).digest() != hashlib.sha256(b.samples).digest():
        latest_changed.append(i+1)
assert latest_changed == [20, 21, 23], latest_changed

def norm(s):
    return re.sub(r'\s+', ' ', s).strip()

assert 'paragraph' not in new[10].get_text().lower()
for p in ['unsure about taking action', 'changed something to suit new conditions']:
    assert p in norm(new[10].get_text())
g = json.loads((B / 'grammar_writing.json').read_text(encoding='utf-8'))
essay_checks = []
for i, e in zip([20, 22], g['essays']):
    page = new[i]
    text = norm(page.get_text())
    assert norm(e['title']) in text
    for note in e['notes']:
        assert norm(note) in text, note
    curves = [d for d in page.get_drawings() if sum(it[0] == 'c' for it in d['items']) == 4]
    assert len(curves) == 6, len(curves)
    assert len(e['notes']) == 5
    assert all(re.match(r'^(What|Where|Who|How|Why)\b.+\?$', q) for q in e['notes'])
    boxes = [d['rect'] for d in page.get_drawings() if any(it[0] == 're' for it in d['items']) and d['rect'].y0 > 380]
    assert len(boxes) == 1
    answer = boxes[0]
    lines = [d['rect'].y0 for d in page.get_drawings()
             if len(d['items']) == 1 and d['items'][0][0] == 'l'
             and abs(d['rect'].x0 - answer.x0) < .1
             and abs(d['rect'].x1 - answer.x1) < .1
             and answer.y0 < d['rect'].y0 < answer.y1]
    bounds = [answer.y0] + sorted(lines) + [answer.y1]
    spacing = [b - a for a, b in zip(bounds, bounds[1:])]
    assert min(spacing) >= 28, spacing
    essay_checks.append({'page':i+1, 'topic_and_prompt_ovals':len(curves),
                         'complete_wh_question_bubbles':len(e['notes']),
                         'answer_rows':len(spacing),
                         'minimum_row_spacing_pt':round(min(spacing),2)})
continuation_checks = []
for n in [22, 24]:
    page = new[n-1]
    assert page.get_text().strip() == str(n), page.get_text()
    drawings = page.get_drawings()
    boxes = [d['rect'] for d in drawings if any(it[0] == 're' for it in d['items'])]
    assert len(boxes) == 1
    box = boxes[0]
    assert abs(box.x0-44)<.1 and abs(box.width-507)<.1
    assert abs(box.y0-42)<.1 and abs(box.y1-782)<.1
    lines = [d['rect'].y0 for d in drawings if len(d['items'])==1 and d['items'][0][0]=='l']
    assert len(lines)==23
    ys = [box.y0]+sorted(lines)+[box.y1]
    spacing = [b-a for a,b in zip(ys,ys[1:])]
    assert min(spacing)>30
    assert len(drawings)==24
    continuation_checks.append({'page':n,'ruled_rows':24,'minimum_row_spacing_pt':round(min(spacing),2),'only_footer_text':True})
for n,page in enumerate(new,1):
    footer=page.get_text(clip=fitz.Rect(0,805,page.rect.width,page.rect.height)).strip()
    assert footer==str(n),(n,footer)
report = {
    'pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),
    'pages':len(new), 'changed_original_page_bodies_against_approved_pdf':changed,
    'new_plain_continuation_pages':[22,24],
    'unchanged_original_page_bodies_pixel_identical_at_72dpi':41,
    'changed_pages_from_intermediate_47_page_version':latest_changed,
    'other_44_pages_pixel_identical_at_72dpi':True,
    'page_mapping_from_original_45_page_pdf':page_mapping,
    'all_47_footer_page_numbers_verified':True,
    'q41_q42_paragraph_hints_removed':True,
    'essay_pages':essay_checks,
    'continuation_pages':continuation_checks,
    'visual_review':'Poppler renders of pages 20-24 and 38 inspected: both maps have five complete WH questions with readable type; the two plain ruled continuation pages and both model essays remain unchanged.',
    'master_checks':'See master_checks.json: zero text overlaps; all text within margins; actual Chinese glyph bounds on page 31 checked; all 15 illustrations recoverable.'
}
(B/'revision_checks.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report))
