"""Run on macOS with Python 3, reportlab, pypdf and Poppler (pdftoppm)."""
from pathlib import Path
import csv,datetime,re,subprocess
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4,landscape
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader
root=Path(__file__).resolve().parents[1]
(root/'PNG').mkdir(exist_ok=True)
with open(root/'readings-2027.csv',encoding='utf-8-sig') as f:
 data=list(csv.DictReader(f))
W,H=landscape(A4)
for tag,name,index in [('body','Supplemental/Arial Narrow.ttf',0),('mid','Avenir Next.ttc',5),('bold','Avenir Next.ttc',2),('thin','HelveticaNeue.ttc',7)]:
 fm.registerFont(TTFont(tag,'/System/Library/Fonts/'+name,subfontIndex=index))
months='Січень Лютий Березень Квітень Травень Червень Липень Серпень Вересень Жовтень Листопад Грудень'.split()
ink='#212925';olive='#405D4D';muted='#52655B'
rows=[]
for j,d in enumerate(data):
 dt=datetime.date.fromisoformat(d['Дата'])
 assert dt==datetime.date(2027,1,4)+datetime.timedelta(days=j//5*7+j%5)
 assert d['День тижня']=='ПН ВТ СР ЧТ ПТ'.split()[dt.weekday()] and int(d['Тиждень'])==j//5+1
 rows.append((dt,d['День тижня'],re.sub(r'\s*\n\s*',' ',d['Читання'])))
assert len(rows)==len(set(r[2] for r in rows))==260
def write(x,y,s,font,size,color=ink,right=False,track=0,limit=None):
 width=fm.stringWidth(s,font,size)+track*(len(s)-1)
 scale=min(1,limit/width) if limit else 1
 if right:x-=width*scale
 assert x>=34 and x+width*scale<=W-34 and y-size>=33 and y+size*.25<=H-33,(s,x,y)
 ob=c.beginText(x,H-y);ob.setFont(font,size);ob.setCharSpace(track);ob.setHorizScale(100*scale);ob.setFillColor(HexColor(color));ob.textOut(s);c.drawText(ob)
 return scale
def rule(x,y,x2,color,width):
 c.setLineWidth(width);c.setStrokeColor(HexColor(color));c.line(x,H-y,x2,H-y)
from itertools import groupby
from pypdf import PdfWriter
fm.registerFont(TTFont('regular','/System/Library/Fonts/HelveticaNeue.ttc',subfontIndex=0))
fm.registerFont(TTFont('light','/System/Library/Fonts/HelveticaNeue.ttc',subfontIndex=12))
P=W/2
def month(n):
 if not n:return
 left,right=36,P-36
 write(left,46,'Біблія за рік','bold',12)
 write(right,46,'План читання на 2027 рік','mid',9,olive,True)
 rule(left,56,right,ink,.85)
 write(left-1,99,months[n-1],'regular',33,olive)
 write(right,99,'%02d'%n,'light',46,olive,True)
 days=[r for r in rows if r[0].month==n]
 groups=[(w,list(g)) for w,g in groupby(days,lambda r:r[0].isocalendar()[1])]
 y=116
 gap=5
 pitch=(H-35-y-gap*(len(groups)-1))/len(days)
 box=4.65*72/25.4
 for w,g in groups:
  rule(left,y,right,'#81988B',.65)
  if len(g)==1:
   write(left,y+pitch/2+2.6,'Тиж. %02d'%w,'bold',8,olive)
  else:
   write(left,y+12,'ТИЖДЕНЬ','bold',6.7,olive,False,.55)
   write(left,y+30,'%02d'%w,'regular',17,olive)
  for j,(dt,d,r) in enumerate(g):
   mid=y+pitch/2
   write(left+48,mid+3,dt.strftime('%d.%m'),'mid',8.7)
   write(left+76,mid+2.6,d,'bold',7.6,muted)
   rx=left+97;avail=right-box-5-rx
   font='regular' if fm.stringWidth(r,'regular',10)<=avail else 'body'
   size=min(10.5,avail/fm.stringWidth(r,font,1))
   assert size>=10,(size,r)
   write(rx,mid+3.45,r,font,size)
   c.setStrokeColor(HexColor(muted));c.setLineWidth(.65)
   c.rect(right-box-.4,H-mid-box/2,box,box,stroke=1,fill=0)
   y+=pitch
   if j<len(g)-1:rule(left+48,y,right,'#CFD7D1',.36)
  y+=gap
 assert abs(y-gap-H+35)<.01
 rule(left,y-gap,right,ink,.7)
def impose(seq):
 return [pair for i in range(len(seq)//4) for pair in [(seq[-1-2*i],seq[2*i]),(seq[1+2*i],seq[-2-2*i])]]
def build(name,spreads):
 global c
 path=root/(name+'.pdf')
 c=Canvas(str(path),pagesize=(P if len(spreads[0])==1 else W,H),initialFontName='mid')
 c.setTitle('Біблія за рік • 2027')
 for side in spreads:
  for j,n in enumerate(side):
   c.saveState();c.translate(P*j,0);month(n);c.restoreState()
  c.showPage()
 c.save()
 reader=PdfReader(path)
 assert sorted(n for s in spreads for n in s if n)==list(range(1,13))
 for page,side in zip(reader.pages,spreads):
  txt=page.extract_text();expect=[r for r in rows if r[0].month in side]
  assert page.get_contents().get_data().count(b' re S')==len(expect)
  assert all(r in txt and dt.strftime('%d.%m') in txt and d in txt for dt,d,r in expect)
  if not any(side):assert not txt.strip()
 subprocess.run(['pdftoppm','-png','-r','180',str(path),str(root/'PNG'/name)],check=True)
 return reader
from math import sin,pi
def jacket():
 global c
 c=Canvas(str(root/'Cover.pdf'),pagesize=(W,H),initialFontName='mid')
 c.setTitle('Біблія за рік • Обкладинка')
 gold='#B39963'
 x=P+39
 write(x,64,'ПЛАН ЧИТАННЯ','bold',10,olive,False,2.1)
 rule(x,79,W-39,olive,.7)
 write(x-2,153,'Біблія за рік','regular',51,ink)
 write(x-2,223,'2027','light',64,olive)
 # Sunset over a continuous panorama
 cx=P+266
 c.setLineWidth(1.05);c.setStrokeColor(HexColor(gold))
 c.circle(cx,H-332,39,fill=0,stroke=1)
 for i in range(12):
  a=i/11
  path=c.beginPath()
  for j in range(801):
   u=j/800
   y=366+115*a+(29-10*a)*sin(4*pi*u+1.6*a-1)+(16-6*a)*sin(6*pi*u-1.4*a)+12*sin(2*pi*u)
   (path.moveTo if not j else path.lineTo)(39+(W-78)*u,H-y)
  c.setLineWidth(.85 if i in (0,11) else .57)
  c.setStrokeColor(HexColor(['#486452','#637B65','#8D997F','#A2AA90'][i//3]))
  c.drawPath(path)
 # small open book on back
 mid=P/2
 for sign in [-1,1]:
  c.setStrokeColor(HexColor(olive));c.setLineWidth(1.1)
  p=c.beginPath();p.moveTo(mid,H-195)
  p.curveTo(mid+sign*6,H-190,mid+sign*14,H-189,mid+sign*22,H-190)
  p.lineTo(mid+sign*22,H-217);p.curveTo(mid+sign*14,H-216,mid+sign*6,H-217,mid,H-222);p.close()
  c.drawPath(p)
  c.bezier(mid,H-225,mid+sign*11,H-219,mid+sign*19,H-221,mid+sign*26,H-221)
 linecolor=gold
 c.setStrokeColor(HexColor(gold));c.setLineWidth(1.3)
 c.line(mid,H-168,mid,H-188);c.line(mid-6,H-175,mid+6,H-175)
 s='52 тижні   /   260 днів читання'
 write(mid-fm.stringWidth(s,'mid',10)/2,255,s,'mid',10,olive)
 c.showPage();c.save()
 subprocess.run(['pdftoppm','-singlefile','-png','-scale-to','1600',str(root/'Cover.pdf'),str(root/'PNG/Cover')],check=True)
jacket()
inside=build('Inside',impose(list(range(1,13))))
build('Reading-A5',[(i,) for i in range(1,13)])
out=PdfWriter()
out.append(root/'Cover.pdf')
out.add_blank_page(width=W,height=H)
out.append(inside)
out.write(root/'Print-A4.pdf')
