# Reading Parts 2-5: restore the approved February page structures.
# Executed in build_pdf.py globals. All coordinates use top-of-page points.
from reportlab.lib.utils import simpleSplit

def reading_page(title, section, instruction=None, instruction_top=58):
    global PAGE
    if PAGE:
        C.showPage()
    PAGE += 1
    INDEX.append({'page': PAGE, 'title': title or section, 'section': section})
    C.setFont('TNR', 9)
    C.setFillColor(colors.black)
    C.drawCentredString(W / 2, 20, str(PAGE))
    if title:
        paragraph(title, 42, 32, CW, 14, 18, 'TNR-B')
    if instruction:
        paragraph(instruction, 42, instruction_top, CW, 12, 17, 'TNR-B')

def reading_boxed_passage(part, data, instruction, top, bottom, para_gap, max_lead):
    reading_page(part, part, instruction)
    rect(42, top, CW, bottom - top, lw=.65)
    paragraph(data['title'], 55, top + 12, CW - 26, 13.5, 19, 'TNR-B')
    y = top + 36
    width = CW - 26
    nlines = sum(paragraph(p, 55, 0, width, 13, 19, draw=False) / 19 for p in data['paragraphs'])
    lead = min(max_lead, (bottom - 14 - y - para_gap * (len(data['paragraphs']) - 1)) / nlines)
    if lead < 19:
        raise ValueError(f'Boxed reading passage requires trimming: {data["title"]}, leading {lead}')
    for p in data['paragraphs']:
        y += paragraph(p, 55, y, width, 13, lead) + para_gap

def reading_inline_blank(number, prompt, top, blank_width):
    # A real 150-210 pt answer line is kept inside the sentence, never five tiny underscores.
    prefix, suffix = prompt.split('_____', 1)
    words = (str(number) + '. ' + prefix).split()
    tokens = [('word', w) for w in words] + [('blank', '')] + [('word', w) for w in suffix.split()]
    x, y = 44.0, float(top)
    right = 551.0
    space = pdfmetrics.stringWidth(' ', 'TNR', 13)
    C.setFont('TNR', 13)
    C.setFillColor(colors.black)
    for kind, word in tokens:
        width = blank_width if kind == 'blank' else pdfmetrics.stringWidth(word, 'TNR', 13)
        if x + width > right:
            x, y = 44.0, y + 19
        if kind == 'blank':
            line(x, y + 14, width, colors.HexColor('#666666'), .5)
        else:
            C.drawString(x, H - y - 13, word)
        x += width + space
    LOG.append({'page': PAGE, 'x': 44, 'top': top, 'w': 507, 'h': y - top + 19, 'text': str(number) + '. ' + prompt})
    return y - top + 19

# Page 7: a boxed correction passage and two numbered five-row answer tables.
reading_page('PART 2', 'Reading Part 2', 'Replace each numbered, underlined error with one correct word. Change only that word.')
paragraph('Example 0: She play every day.  Answer: plays', 42, 84, CW, 12, 17)
p2_top, p2_bottom = 115, 536
rect(42, p2_top, CW, p2_bottom - p2_top, lw=.65)
paragraph(R['part2']['title'], 55, 127, CW - 26, 13.5, 19, 'TNR-B')
y = 151
nlines = sum(paragraph(p, 55, 0, CW - 26, 13, 19, draw=False) / 19 for p in R['part2']['paragraphs'])
lead = min(25, (p2_bottom - 15 - y - 7 * (len(R['part2']['paragraphs']) - 1)) / nlines)
if lead < 19:
    raise ValueError('Part 2 text needs shortening to preserve the reference answer tables')
for p in R['part2']['paragraphs']:
    y += paragraph(p, 55, y, CW - 26, 13, lead) + 7
for col, numbers in enumerate([range(13, 18), range(18, 23)]):
    x = 42 + col * 263
    rect(x, 554, 248, 150, lw=.65)
    line_vertical(x + 29, 554, 150)
    for row, number in enumerate(numbers):
        if row:
            line(x, 554 + row * 30, 248, colors.black, .55)
        paragraph(str(number), x + 7, 562 + row * 30, 22, 12, 17)

# Pages 8-9: boxed source; article title in the fact-file header; numbers in answer cells.
reading_boxed_passage('PART 3', R['part3'], 'Read the text and complete the fact file.', 90, 768, 14, 28)
reading_page(None, 'Reading Part 3 - Fact file')
paragraph('Complete the fact file. Use no more than three words and/or a number from the text.', 43, 30, 509, 12, 17, 'TNR-B')
table(
    [R['part3']['title'], 'Answer'],
    [[q['prompt'], str(q['number']) + '.'] for q in R['part3']['questions']],
    43, 62, [279, 230], [60] * 10, size=12.5, pad=7, headerh=32, headerfill=GRAY,
)

# Pages 10-11: boxed article; mixed question forms; separate vocabulary table at the foot.
reading_boxed_passage('PART 4', R['part4'], 'Read the article and answer Questions 33-42.', 88, 786, 14, 25.4)
reading_page(None, 'Reading Part 4 - Questions')
paragraph('Complete the sentences or answer the questions.', 44, 29, 507, 12, 17, 'TNR-B')
paragraph('Use no more than five words and/or a number from the text.', 44, 46, 507, 12, 17, 'TNR-B')
question_tops = {33:82, 34:147, 35:212, 36:295, 37:342, 38:425, 39:472, 40:555}
answer_lines = {33:130, 34:195, 35:260, 37:390, 39:520}
blank_widths = {36:190, 38:150, 40:150}
for q in R['part4']['questions'][:8]:
    n = q['number']
    if q['kind'] == 'blank':
        reading_inline_blank(n, q['prompt'], question_tops[n], blank_widths[n])
    else:
        ph = paragraph(str(n) + '. ' + q['prompt'], 44, question_tops[n], 507, 13, 18)
        if question_tops[n] + ph > answer_lines[n] - 8:
            raise ValueError(f'Part 4 question {n} is crowding its answer line')
        line(61, answer_lines[n], 485, colors.HexColor('#666666'), .45)
paragraph('Find one word in the article for each meaning below.', 44, 635, 507, 12, 17, 'TNR-B')
vocab_rows = []
for q in R['part4']['questions'][8:]:
    match = re.match(r'Find a word in paragraph (\d+) that means (.+)\.', q['prompt'])
    meaning = (match.group(2) + ' (paragraph ' + match.group(1) + ')') if match else q['prompt']
    vocab_rows.append([str(q['number']) + '. ' + meaning, ''])
table(['Meaning', 'Word'], vocab_rows, 44, 665, [346, 161], [44, 44], size=12, pad=5, headerh=25, headerfill=colors.white)

# Pages 12-15: spacious unboxed gapped text, then one boxed A-H option list.
for data in R['part5']:
    nums = [a['number'] for a in data['answers']]
    reading_page('PART 5', 'Reading Part 5')
    paragraph(f'Choose from sentences A-H to fill gaps {min(nums)}-{max(nums)}. There are two extra sentences.', 44, 60, 507, 12, 17)
    paragraph(data['title'], 44, 96, 507, 15, 21, 'TNR-B')
    y = 130
    nlines = sum(paragraph(p, 44, 0, 507, 13, 19, draw=False) / 19 for p in data['paragraphs'])
    lead = min(25.4, (780 - y - 13 * (len(data['paragraphs']) - 1)) / nlines)
    if lead < 23:
        raise ValueError(f'Part 5 needs trimming to preserve approved spacing: {data["title"]}, {lead}')
    for p in data['paragraphs']:
        y += paragraph(p, 44, y, 507, 13, lead) + 13
    reading_page(None, 'Reading Part 5 - Sentences A-H')
    paragraph('Sentences A-H', 44, 30, 507, 12.5, 17, 'TNR-B')
    rect(44, 62, 507, 420, lw=.6)
    for i, option in enumerate(data['options']):
        top = 75 + i * 49
        paragraph(option['letter'], 58, top, 20, 13, 18, 'TNR-B')
        height = paragraph(option['text'], 81, top, 456, 13, 18)
        if height > 38:
            raise ValueError(f'Option {option["letter"]} needs shortening inside the reference box')
