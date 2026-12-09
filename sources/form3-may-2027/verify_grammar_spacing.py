"""Check the final PDF's five grammar worksheets against measured baselines."""
from pathlib import Path
import json,re

def visible_grammar_rectangles(page, page_number):
    """Ignore only the exact opaque white redraw backing, never a student box."""
    top={22:111,23:25,24:95,25:95,26:95}.get(page_number)
    expected=(35,top,560,805)
    result=[]
    for path in page.get_drawings():
        rectangles=[i[1] for i in path['items'] if i[0]=='re']
        white=lambda color: color is not None and len(color)==3 and all(abs(v-1)<.001 for v in color)
        is_backing=(top is not None and len(rectangles)==1 and len(path['items'])==1
                    and all(abs(a-b)<.1 for a,b in zip(rectangles[0],expected))
                    and white(path.get('fill')) and path.get('fill_opacity',0)>=.999
                    and (path.get('color') is None or white(path.get('color'))))
        if not is_backing:result.extend(rectangles)
    return result

def check_grammar_spacing(document, contract_path):
    contract=json.loads(Path(contract_path).read_text(encoding='utf-8'))
    checks=[]
    def add(ok,label,detail=None):checks.append({'pass':bool(ok),'check':label,'detail':detail})
    for spec in contract['pages']:
        pn=spec['page'];p=document[pn-1]
        spans=[s for b in p.get_text('dict')['blocks'] if b['type']==0 for ln in b['lines'] for s in ln['spans'] if abs(s['size']-12.8)<.12]
        starts={}
        for s in spans:
            match=re.match(r'^(\d+)\.\s',s['text'])
            if match:starts[int(match[1])]=s
        add(sorted(starts)==spec['numbers'],'grammar page retains original question chunk',{'page':pn,'numbers':sorted(starts)})
        add(not visible_grammar_rectangles(p,pn),'grammar remains open-page layout',pn)
        for row in spec['records']:
            qn=row['number'];s=starts.get(qn)
            add(s is not None,'grammar question present',[pn,qn])
            if s is None:continue
            add(abs(s['origin'][1]-row['baseline'])<.25,'grammar first-line baseline',[pn,qn,s['origin'][1],row['baseline']])
            inside=[v for v in spans if row['baseline']-.3<=v['origin'][1]<=row['last_prompt_baseline']+.3]
            actual=sorted({round(v['origin'][1],2) for v in inside})
            expected=[row['baseline']+i*row['leading'] for i in range(row['wrapped_lines'])]
            add(len(actual)==len(expected) and all(abs(a-b)<.25 for a,b in zip(actual,expected)),'grammar wrapped-line leading',[pn,qn,actual,expected])
            add(all(abs(v['size']-12.8)<.12 and v['bbox'][0]>=43.7 and v['bbox'][2]<=p.rect.width-42+.1 for v in inside),'grammar font size and original 42-point page margin',[pn,qn])
        actual_rules=[]
        for path in p.get_drawings():
            for item in path['items']:
                if item[0]!='l':continue
                a,b=item[1],item[2]
                if abs(a.y-b.y)<.1 and abs(min(a.x,b.x)-64)<.2 and abs(abs(a.x-b.x)-487)<.2:actual_rules.append(a.y)
        expected_rules=sorted(row['baseline'] for row in spec['answer_rules'])
        actual_rules.sort()
        add(len(actual_rules)==len(expected_rules) and all(abs(a-b)<.25 for a,b in zip(actual_rules,expected_rules)),'grammar response rules retained and spaced',[pn,actual_rules,expected_rules])
        add(spec['minimum_gap']>=24 and spec['last_content']<=778.001,'grammar question separation and bottom limit',pn)
    instruction='Complete the sentences with the correct forms of the words in brackets, or follow the instruction.'
    add(instruction.lower() in re.sub(r'\s+',' ',document[21].get_text()).lower(),'complete two-line first-page grammar instruction retained')
    return checks
