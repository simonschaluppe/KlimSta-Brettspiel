"""Render manuscript.md in the repository IJSG template. Run in study_1."""
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from pathlib import Path
import pandas as pd
import re
def tag(name,**attrs):
    x=OxmlElement(name)
    for k,v in attrs.items():x.set(qn('w:'+k),str(v))
    return x
def reset(p):
    z=p._p.get_or_add_pPr().get_or_add_numPr()
    z.get_or_add_numId().val=0
    p.paragraph_format.first_line_indent=Cm(0)
    p.paragraph_format.left_indent=Cm(0)
def delete(p):
    p._p.getparent().remove(p._p)
def link(p,url,label):
    el=tag('w:hyperlink')
    el.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
    r=p.add_run(label)
    r.font.color.rgb=RGBColor.from_string('155980')
    el.append(r._r)
    p._p.append(el)
d=Document('../IJSGtemplate.docx')
ps=d.paragraphs
parts=Path('manuscript.md').read_text().strip().split('\n\n')
title=parts[0][2:]
d.core_properties.title=title
d.core_properties.author="Simon Schneider and Thomas Verweyen"
d.core_properties.last_modified_by=''
d.core_properties.comments=''
d.core_properties.subject='Computational study of a cooperative renovation game'
ps[9].text=title
ps[10].text='Simon Schneider and Thomas Verweyen'
ps[19].text='Serious games'
ps[20].text='Building renovation'
ps[21].text='Energy education'
ps[22].text='Automated playtesting'
ps[23].text='Cooperative games'
ps[30].text=parts[1]
ps[30].paragraph_format.right_indent=Cm(0)
for i in [11,12,13,14,24,25,26,27,28,31]:delete(ps[i])
for p in ps[34:]:delete(p)
for t in d.tables:t._tbl.getparent().remove(t._tbl)
for s in d.sections:
    for x in s._sectPr.xpath('w:pgNumType'):s._sectPr.remove(x)
    for h in (s.header,s.first_page_header,s.even_page_header):
        for p in h.paragraphs:p.clear()
    for f in (s.footer,s.first_page_footer,s.even_page_footer):
        for p in f.paragraphs[1:]:delete(p)
        p=f.paragraphs[0];p.clear();p.style='Normal'
        p.paragraph_format.tab_stops.add_tab_stop(Cm(15.1),WD_TAB_ALIGNMENT.RIGHT)
        p.paragraph_format.space_before=Pt(0)
        r=p.add_run('International Journal of Serious Games     /     The Renovation Game\t')
        r.font.size=Pt(9);r.font.color.rgb=RGBColor.from_string('315670')
        p._p.append(tag('w:fldSimple',instr='PAGE'))
for st in ['Heading 1','Heading 2']:
    d.styles[st].paragraph_format.keep_with_next=True
    d.styles[st].paragraph_format.space_before=Pt(13 if st=='Heading 1' else 10)
for st in ['Article normal text first paragraph','Article normal text']:
    d.styles[st].paragraph_format.widow_control=True
    d.styles[st].paragraph_format.space_after=Pt(2)
def caption(i,txt,fig=False):
    p=d.add_paragraph(style='Figure caption' if fig else 'Table caption')
    reset(p)
    p.alignment=0
    p.paragraph_format.space_before=Pt(5 if fig else 7)
    p.paragraph_format.space_after=Pt(8 if fig else 5)
    p.paragraph_format.keep_together=True
    p.paragraph_format.keep_with_next=not fig
    p.add_run(('Figure ' if fig else 'Table ')+str(i)+'.  ').bold=True
    p.add_run(txt)
def table(rows,widths):
    t=d.add_table(rows=0,cols=len(widths))
    t.autofit=False
    for c,w in zip(t.columns,widths):c.width=Cm(w)
    for i,vals in enumerate(rows):
        row=t.add_row()
        row._tr.get_or_add_trPr().append(tag('w:cantSplit'))
        if not i:row._tr.get_or_add_trPr().append(tag('w:tblHeader'))
        for j,(c,w,v) in enumerate(zip(row.cells,widths,vals)):
            c.width=Cm(w)
            c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            c._tc.get_or_add_tcPr().append(tag('w:shd',fill='214866' if i==0 else ('EAF1F5' if i%2 else 'F8FAFC')))
            p=c.paragraphs[0];p.style='Table Text';p.alignment=2 if j and rows[0][0]!="Mechanic" else 0
            f=p.paragraph_format
            f.keep_with_next=i<len(rows)-1;f.keep_together=True
            f.space_before=f.space_after=Pt(3)
            f.left_indent=f.right_indent=f.first_line_indent=Pt(0)
            r=p.add_run(v);r.font.size=Pt(9);r.font.name='Arial'
            r.bold=not i
            r.font.color.rgb=RGBColor.from_string('FFFFFF' if not i else '142E46')
t=pd.read_csv('results/timing.csv')
g=t[t['round']==4].set_index(['pair','case'])
tab1=[['A and B','Neither','A only','B only','Both','A → B','B → A']]
for key,label in [('heat','Insulation and biomass'),('pv','PV and battery'),('pump','Pump and radiator')]:
    tab1.append([label]+[str(g.loc[(key,k),'cumulative']) for k in ('none','A','B','both','AB','BA')])
s=pd.read_csv('results/summary.csv')
pairs=pd.read_csv('results/paired.csv')
shared=pairs.query("mode=='cooperative' and p==0.05 and base=='random' and metric=='score'").set_index('policy')
tab2=[['Decision rule','Finished','Target','Buys','Mean','Paired n','Δ vs Random']]
for (_,r),name in zip(s.iloc[:6].iloc[[5,1,0,2,3,4]].iterrows(),['Screened carbon','Carbon','Random','Protection','Grid','Satisfaction']):
    comparison=['—','—']
    if r.policy!='random':
        c=shared.loc[r.policy]
        comparison=[f'{int(c.n):,}',f'{c.difference:+.2f}'.replace('-','−')]
    tab2.append([name,f'{r.completed:,}',f'{r.target:,}',f'{r.purchases:.2f}',f'{r["mean"]:.2f}',*comparison])
tab3=[['Condition','Carbon','Screened','Difference','95% interval']]
for m,p,label in [('cooperative',0,'No random pass'),('cooperative',.05,'5% pass'),('cooperative',.25,'25% pass'),('cap',.05,'5% pass, one purchase max.')]:
    a=s[(s['mode']==m)&(s.p==p)].set_index('policy')
    r=pairs[(pairs['mode']==m)&(pairs.p==p)&(pairs.base=='decarbonizer')&(pairs.metric=='target')].iloc[0]
    tab3.append([label]+[f'{a.loc[k,"target"]/100:.2f}%' for k in ('decarbonizer','budget_check')]+[f'{r.difference:.2f}',f'{r.lo:.2f} to {r.hi:.2f}'])
tabs=[(tab1,[4.9,1.8,1.7,1.7,1.4,1.8,1.8]),(tab2,[3.36,1.93,1.7,1.42,1.74,2.13,2.82]),(tab3,[5.15,2,2.18,2.33,3.44])]
tab4=[
    ['Mechanic','Ask the player','What to look for'],
    ['Budget settlement','Can we buy green gas? Can we pay the next bill?', 'Separates the card price from the running charge and computes the balance.'],
    ['Cumulative points','If we finish with the same building, why does order matter?', 'Identifies which heating system runs in the first interval.'],
    ['Heat pump timing','When would you insulate first? What changes if the grid is cleaner?', 'Compares the extra electricity points with the gas points left after insulation.'],
    ['Installation points','How much does insulation save this round and next round?', 'Subtracts the one-off cost only once and holds the fuel fixed.'],
    ['Linked measures','What can the battery shift if there is no PV?', 'Identifies the electricity source and checks how much remains after direct use.'],
    ['Limited offers','What if we defer the only heating card on the table?', 'Explains why the discarded card cannot be assumed to return.']]
tabs.append((tab4,[3.2,5.55,6.35]))
first=True
refs=False
for line in parts[2:]:
    if line.startswith('#'):
        lev=2 if line.startswith('##') else 1
        txt=line.lstrip('# ')
        p=d.add_paragraph(txt,style='Heading '+str(lev))
        if txt in ('Acknowledgments','Data and computational tools','References'):reset(p)
        refs=txt=='References'
        first=True
    elif line.startswith('@'):
        i=int(line[1]);p=d.add_paragraph()
        p.paragraph_format.keep_with_next=True
        p.paragraph_format.space_before=Pt(6);p.paragraph_format.space_after=Pt(0)
        p.alignment=1
        sh=p.add_run().add_picture(f'figures/fig{i}.png',width=Cm(15))
        sh._inline.docPr.set('descr',line[3:])
        caption(i,line[3:],True)
        first=True
    elif line.startswith('!'):
        i=int(line[1]);caption(i,line[3:]);table(*tabs[i-1])
        first=True
    elif line.startswith('$ '):
        p=d.add_paragraph();p.alignment=1
        p.paragraph_format.keep_together=True
        p.paragraph_format.space_before=p.paragraph_format.space_after=Pt(5)
        math=tag('m:oMath')
        for seg in re.split(' {2,}',line[2:]):
            if len(math):
                p._p.append(math)
                p.add_run('     ')
                math=tag('m:oMath')
            r=tag('m:r');t=tag('m:t');t.text=seg;r.append(t);math.append(r)
        p._p.append(math)
        first=True
    elif refs:
        p=d.add_paragraph(style='References');p.paragraph_format.keep_together=True
        p.paragraph_format.left_indent=Cm(.76);p.paragraph_format.first_line_indent=Cm(-.76)
        p.paragraph_format.space_after=Pt(4)
        line=line.replace('] ',']\t',1)
        if 'doi: ' in line:
            a,b=line[:-1].split('doi: ');p.add_run(a);link(p,'https://doi.org/'+b,'doi: '+b);p.add_run('.')
        elif 'https://' in line:
            a,b=line.split('https://');p.add_run(a);link(p,'https://'+b,'KlimSta rulebook' if 'pdf' in b else 'Version 1.1.0 and source manifest');p.add_run('.')
        else:p.add_run(line)
    else:
        p=d.add_paragraph(line,style='Article normal text'+(' first paragraph' if first else ''))
        if parts[parts.index(line)-1].startswith('!'):p.paragraph_format.space_before=Pt(5)
        if line.endswith('are') or line.endswith(' is'):p.paragraph_format.keep_with_next=True
        first=False
for key,r in list(d.part.rels.items()):
    if r.reltype in [RT.IMAGE,RT.HYPERLINK] and key not in d._element.xml:d.part.drop_rel(key)
d.save('Renovation_Game_IJSG_Heat_Pump.docx')
print('abstract',len(parts[1].split()),'body',sum(len(p.split()) for p in parts[2:parts.index('# Acknowledgments')] if p[0].isalpha()))
