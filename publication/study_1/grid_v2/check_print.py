"""Read back exact table cells from both print formats with Poppler."""
from pathlib import Path
import subprocess
import csv
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
PRINT = HERE.parents[2]/'print/Stromnetz'


def read_pages(file):
    doc=ET.fromstring(subprocess.check_output(['pdftotext','-bbox',str(file),'-']))
    for page in doc.findall('.//{*}page'):
        words=[]
        for word in page.findall('.//{*}word'):
            x,y,w,h=[float(word.get(k))*25.4/72 for k in ('xMin','yMin','xMax','yMax')]
            words.append(((x+w)/2,(y+h)/2,word.text,h-y))
        yield words


def verify(words,start,end,x0):
    # Every import index sits immediately above its round-specific score.
    for i,path in enumerate(paths):
        for r in range(1,5):
            y=20+44.2*i+4.8+11*(r-1)
            for n in range(start,end):
                x=x0+(n-start)*9
                window=[(v,h) for cx,cy,v,h in words if abs(cx-x)<.15 and abs(cy-y)<4.2]
                small=[v for v,h in window if h<2.5]
                large=[v for v,h in window if h>2.5]
                assert small==[str(n)] and large==[lookup[path,r][f'g{n}']],(path,r,n,window)
    return len(paths)*4*(end-start)


if __name__=='__main__':
    with (HERE/'results/lookup.csv').open() as f:
        lookup={(r['path'],int(r['round'])):r for r in csv.DictReader(f)}
    paths=list(dict.fromkeys(k for k,r in lookup if k!='board'))
    intro,left,right=read_pages(PRINT/'Stromnetz_A4.pdf')
    whole,=read_pages(PRINT/'Stromnetz_A3.pdf')
    assert verify(left,0,18,45.75)+verify(right,18,36,20.5)==verify(whole,0,36,67.25)==864
    with (HERE/'results/targets.csv').open() as f:
        targets=[r['matched'] for r in csv.DictReader(f) if r['path']!='board']
    for page in [left,whole]:
        for i,v in enumerate(targets):
            assert any(n==v and abs(y-54-44.2*i)<.8 for x,y,n,h in page if x<60)
    print('All 864 index/score pairs and six targets checked in each format.')
