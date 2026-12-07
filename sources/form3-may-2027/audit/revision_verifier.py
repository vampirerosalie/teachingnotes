"""Independent preservation/extension audit. No semantic or visual-pass claim.

snapshot binds the original published May PDF and source content; check compares
all original page bodies, ignoring only the changed page-number footer.
"""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import argparse, hashlib, json, re
import pymupdf as fitz

BASE = Path(__file__).resolve().parents[1]
AUDIT = BASE / 'audit'
ORIGINAL_SHA = '7510f032aef489873feb557c18a9628913a34b646ae296e5bc8c68a805d1f214'
SNAPSHOT = AUDIT / 'revision_baseline.json'

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def normal(text):
    return re.sub(r'\s+', ' ', str(text).replace('’', "'").replace('‘', "'").replace('–', '-').replace('—', ' - ').replace('\u2011','-')).strip().lower()

def page_signature(page):
    # All page bodies end at/before y805. Footer glyphs start below y810.
    clip = fitz.Rect(0, 0, page.rect.width, 807)
    pix = page.get_pixmap(matrix=fitz.Matrix(1.25, 1.25), clip=clip, alpha=False)
    return {'pixel_sha256': sha(pix.samples), 'pixel_size': [pix.width, pix.height],
            'text': normal(page.get_text(clip=clip)), 'size': list(page.rect)}

def snapshot(args):
    original = BASE / 'revision_baseline' / 'May_original.pdf'
    raw = original.read_bytes()
    if sha(raw) != ORIGINAL_SHA:
        raise ValueError('Original published May PDF hash does not match')
    if SNAPSHOT.exists():
        raise FileExistsError('Refusing to overwrite immutable baseline: '+str(SNAPSHOT))
    doc = fitz.open(stream=raw, filetype='pdf')
    sources = {name: read(BASE / name) for name in ('reading.json', 'listening.json')}
    sources['grammar_writing.json'] = read(BASE / 'revision_baseline' / 'grammar_writing.json')
    data = {'created_at_utc': datetime.now(timezone.utc).isoformat(),
            'original_pdf_sha256': sha(raw), 'original_pdf_bytes': len(raw),
            'original_pages': len(doc), 'sources': sources,
            'page_index': read(BASE / 'revision_baseline' / 'page_index.json'),
            'page_signatures': [page_signature(p) for p in doc],
            'scope': 'Exact content/body-pixel preservation baseline; footer excluded at y807.'}
    SNAPSHOT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'snapshot': str(SNAPSHOT), 'original_pages': len(doc),
                      'sha256': data['original_pdf_sha256']}))

def check_revision(args):
    baseline = read(SNAPSHOT)
    pdf = BASE / 'Form_3_English_May_2027_Unit_9.pdf'
    raw = pdf.read_bytes(); doc = fitz.open(stream=raw, filetype='pdf')
    index = read(BASE / 'page_index.json'); log = read(BASE / 'layout_log.json')
    grammar = read(BASE / 'grammar_writing.json')
    errors = []; checks = 0
    def check(ok, label, detail=None):
        nonlocal checks
        checks += 1
        if not ok: errors.append({'check': label, 'detail': detail})
    check(len(doc) == 53 + args.added_answer_pages, 'expected extended page count', len(doc))
    check(len(index) == len(doc), 'index length')
    check([p['page'] for p in index] == list(range(1,len(doc)+1)), 'sequential page index')
    for name in ('reading.json','listening.json'):
        check(read(BASE/name) == baseline['sources'][name], 'unchanged source: '+name)
    oldg = baseline['sources']['grammar_writing.json']
    for key,value in oldg.items():
        if key not in ('grammar_notes','grammar_practice'):
            check(grammar.get(key) == value, 'unchanged grammar/writing source field: '+key)
    check(grammar['grammar_notes'][:2] == oldg['grammar_notes'], 'original two grammar note records retained')
    check(grammar['grammar_practice'][:20] == oldg['grammar_practice'], 'original 20 grammar questions/keys retained')
    check(len(grammar['grammar_notes']) == 6, 'six grammar lessons')
    check(len({n['asset_key'] for n in grammar['grammar_notes']}) == 6, 'unique lesson assets')
    check([q['number'] for q in grammar['grammar_practice']] == list(range(1,45)), 'grammar questions 1-44')
    oldsig = baseline['page_signatures']; newsig = [page_signature(p) for p in doc]
    reverse = {}
    for n,s in enumerate(newsig,1): reverse.setdefault(s['pixel_sha256'],[]).append(n)
    mappings = []
    for oldn,s in enumerate(oldsig,1):
        candidates = reverse.get(s['pixel_sha256'],[])
        check(len(candidates)==1, 'unchanged page body pixel identity', {'original_page':oldn,'matching_pages':candidates})
        newn = candidates[0] if len(candidates)==1 else None
        mappings.append({'original_page':oldn,'revised_page':newn})
        if newn:
            check(newsig[newn-1]['text']==s['text'], 'unchanged original page body text', oldn)
            if oldn<=15: check(newn==oldn,'reading pages retain original position',oldn)
    matched = [x['revised_page'] for x in mappings if x['revised_page']]
    check(matched == sorted(matched), 'original page bodies retain their relative order')
    added = [p for p in index if p['page'] not in matched]
    added_notes = [p['page'] for p in added if p['section']=='Grammar notes']
    added_practice = [p['page'] for p in added if p['section'].startswith('Grammar practice')]
    added_keys = [p['page'] for p in added if p['title']=='Grammar practice - Answers']
    check(len(added_notes)==4,'four added illustrated notes',added_notes)
    check(len(added_practice)==3,'three added practice pages',added_practice)
    check(len(added_keys)==args.added_answer_pages,'added answer page count',added_keys)
    check(len(added)==len(added_notes)+len(added_practice)+len(added_keys),'only grammar pages added',added)
    text_by_page = {i+1:normal(p.get_text()) for i,p in enumerate(doc)}
    practice_pages = [p['page'] for p in index if p['section'].startswith('Grammar practice')]
    answer_pages = [p['page'] for p in index if p['title']=='Grammar practice - Answers']
    practice_text = ' '.join(text_by_page[n] for n in practice_pages)
    answer_text = ' '.join(text_by_page[n] for n in answer_pages)
    for q in grammar['grammar_practice']:
        check(normal(str(q['number'])+'. '+q['prompt']) in practice_text,'grammar prompt printed',q['number'])
        check(normal(str(q['number'])+'. '+q['answer']) in answer_text,'grammar key printed',q['number'])
        check(normal(q['reason']) in answer_text,'grammar explanation printed',q['number'])
        for alternate in q.get('alternatives',[]):
            check(normal(alternate) in answer_text,'accepted alternative printed',[q['number'],alternate])
    for note in grammar['grammar_notes'][2:]:
        # Unit and month metadata may be retained internally. Only inspect visible fields.
        visible = {k:v for k,v in note.items() if k not in ('unit','asset_key','source','source_links','coverage')}
        check(not re.search(r'\b(?:march|unit\s*[56]|catch[- ]up)\b',json.dumps(visible),re.I),'no old month/unit label in added lesson text',note['asset_key'])
        check(len(note['sections'])==4,'four panels in added lesson',note['asset_key'])
    newprompt_text = ' '.join(q['prompt'] for q in grammar['grammar_practice'][20:])
    check(not re.search(r'\b(?:march|unit\s*[56]|catch[- ]up)\b',newprompt_text,re.I),'no old month/unit label in new prompts')
    for pn in added_practice:
        entries = [a for a in log if a['page']==pn and re.match(r'^\d+\. ',a['text'])]
        check(len(entries)==8,'eight new questions per practice page',[pn,len(entries)])
        entries.sort(key=lambda a:a['top'])
        gaps = [b['top']-(a['top']+a['h']) for a,b in zip(entries,entries[1:])]
        check(bool(gaps) and min(gaps)>=14,'new practice item clear spacing',[pn,gaps])
        # The mother instruction is12.5pt; question prompts are12.8pt. Test
        # actual glyph baselines inside the eight measured prompt paragraphs,
        # not the instruction/title. No relaxation of the question body size.
        spans = [s for b in doc[pn-1].get_text('dict')['blocks'] if b['type']==0 for line in b['lines'] for s in line['spans']
                 if any(a['top']-1 <= s['origin'][1] <= a['top']+a['h']+2 and a['x']-1 <= s['origin'][0] <= a['x']+a['w']+1 for a in entries)]
        check(bool(spans) and all(s['size']>=12.7 for s in spans),'new practice question body text not shrunk',[pn,sorted({round(s['size'],2) for s in spans})])
    report = {'status':'passed' if not errors else 'failed','checked_at_utc':datetime.now(timezone.utc).isoformat(),
              'pdf_sha256':sha(raw),'baseline_pdf_sha256':baseline['original_pdf_sha256'],'pages':len(doc),
              'checks':checks,'errors':errors,'original_page_map':mappings,
              'added_grammar_notes':added_notes,'added_practice':added_practice,'added_answers':added_keys,
              'scope':'Source preservation, exact 90dpi body-pixel equality excluding only footer, printed prompt/key/explanation checks and added-page geometry. Semantic grammar correctness and raster-note proofreading require separate human review.'}
    (AUDIT/'revision_preservation_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False))
    if errors: raise SystemExit(1)

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('mode',choices=['snapshot','check']); parser.add_argument('--added-answer-pages',type=int,default=3)
    args=parser.parse_args()
    snapshot(args) if args.mode=='snapshot' else check_revision(args)
