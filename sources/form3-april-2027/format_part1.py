# Part 1: two complete illustrated prompts per page, matching January/February.
for pair in range(6):
    if PAGE: C.showPage()
    PAGE += 1
    INDEX.append({'page':PAGE,'title':'PART 1','section':'Reading Part 1'})
    C.setFont('TNR',9);C.setFillColor(colors.black);C.drawCentredString(W/2,20,str(PAGE))
    if pair==0:
        paragraph('PART 1',M,28,CW,14,18,'TNR-B')
        paragraph('Read each text. Choose the best answer A, B or C.',M,55,CW,12.5,17,'TNR-B')
    for k in range(2):
        q=R['part1'][pair*2+k]
        # Keep both image prompts large; continuation pages use the same quiet margins.
        top=(94 if pair==0 else 50)+k*365
        path=BASE/'assets'/('prompt_%02d.png'%q['number'])
        iw,ih=Image.open(path).size
        dw=min(CW,208*iw/ih);dh=dw*ih/iw
        x=M+(CW-dw)/2
        C.drawImage(str(path),x,H-top-dh,width=dw,height=dh,mask='auto')
        qt=top+dh+20
        qt+=paragraph(str(q['number'])+'. '+q['question'],M,qt,CW,12.5,17)+9
        for letter,opt in zip('ABC',q['options']):
            h=paragraph(letter+'  '+opt,M+15,qt,CW-15,12,16)
            qt+=h+4
        if qt>top+351: raise ValueError(f'Part1 item {q["number"]} exceeds its block: {qt-top:.1f}')


