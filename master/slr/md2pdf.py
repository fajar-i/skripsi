import re,sys
from reportlab.lib.pagesizes import A4,landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
F='C:/Windows/Fonts/'
for n,f in [('AN','arial.ttf'),('AN-B','arialbd.ttf'),('AN-I','ariali.ttf'),('AN-BI','arialbi.ttf')]:
    pdfmetrics.registerFont(TTFont(n,F+f))
addMapping('AN',0,0,'AN');addMapping('AN',1,0,'AN-B');addMapping('AN',0,1,'AN-I');addMapping('AN',1,1,'AN-BI')
base=ParagraphStyle('b',fontName='AN',fontSize=9.5,leading=12.5,spaceAfter=5)
H1=ParagraphStyle('h1',parent=base,fontName='AN-B',fontSize=14,leading=17,spaceAfter=8)
H2=ParagraphStyle('h2',parent=base,fontName='AN-B',fontSize=11.5,leading=14,spaceBefore=8,spaceAfter=5)
cell=ParagraphStyle('c',parent=base,fontSize=8,leading=10,spaceAfter=0)
cellh=ParagraphStyle('ch',parent=cell,fontName='AN-B')
def inline(s):
    s=s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
    s=re.sub(r'\*\*\*(.+?)\*\*\*',r'<b><i>\1</i></b>',s)
    s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s)
    s=re.sub(r'\*(.+?)\*',r'<i>\1</i>',s)
    s=re.sub(r'`(.+?)`',r'\1',s)
    return s
def build(md_lines,out,title,land=True):
    ps=landscape(A4) if land else A4
    doc=SimpleDocTemplate(out,pagesize=ps,leftMargin=1.6*cm,rightMargin=1.6*cm,topMargin=1.6*cm,bottomMargin=1.6*cm,title=title,author='')
    W=ps[0]-3.2*cm; story=[]; i=0
    while i<len(md_lines):
        l=md_lines[i].rstrip()
        if not l.strip() or l.strip()=='---': i+=1; continue
        if l.startswith('|'):
            rows=[]
            while i<len(md_lines) and md_lines[i].startswith('|'):
                if not re.match(r'^\|[\s:|-]+\|$',md_lines[i].strip()):
                    rows.append([c.strip() for c in md_lines[i].strip().strip('|').split('|')])
                i+=1
            n=len(rows[0]); 
            data=[[Paragraph(inline(c),cellh if r==0 else cell) for c in row]+[Paragraph('',cell)]*(n-len(row)) for r,row in enumerate(rows)]
            lens=[max(len(re.sub(r'\*','',row[j])) if j<len(row) else 0 for row in rows) for j in range(n)]
            tot=sum(min(max(x,7),60) for x in lens); cw=[W*min(max(x,7),60)/tot for x in lens]
            t=Table(data,colWidths=cw,repeatRows=1)
            t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),0.4,colors.grey),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E8E8E8')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),3),('RIGHTPADDING',(0,0),(-1,-1),3)]))
            story+= [t,Spacer(1,6)]; continue
        if l.startswith('# '): story.append(Paragraph(inline(l[2:]),H1))
        elif l.startswith('## '): story.append(Paragraph(inline(l[3:]),H2))
        elif re.match(r'^\d+\. ',l): story.append(Paragraph(inline(l),ParagraphStyle('n',parent=base,leftIndent=14)))
        else: story.append(Paragraph(inline(l),base))
        i+=1
    doc.build(story)
# 1 checklist
ck=open('checklist_prisma_scr_J-KIP.md',encoding='utf-8').read().split('\n')
build(ck,'Suplemen_1_Daftar_Periksa_PRISMA-ScR.pdf','Daftar Periksa PRISMA-ScR')
# 2 lampiran
nk=open('lampiran_AB_J-KIP.md',encoding='utf-8').read()
i=0
build(nk[i:].split('\n'),'Suplemen_2_Lampiran_A_B.pdf','Lampiran A dan B')
print('done')
