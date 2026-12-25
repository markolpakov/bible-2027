from PIL import Image
from pathlib import Path
import base64,io,json
from html import escape
src=Path(__file__).resolve().parent
root=src.parent
p=root/'PNG'
imgs=[]
for i in range(16):

 if i in [0,15]:
  im=Image.open(p/'Cover.png');x=800 if i==0 else 0;im=im.crop((x,0,x+800,im.height))
 elif i in [1,14]: im=Image.new('RGB',(10,14),'white')
 else: im=Image.open(p/('Reading-A5-%02d.png'%(i-1)))
 im.thumbnail((750,1061),Image.Resampling.LANCZOS)
 b=io.BytesIO();im.save(b,'WEBP',quality=74,method=5)
 imgs.append('data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode())

fragment=(src/'template.html').read_text(encoding='utf8').strip().replace('ASSETS_HERE',json.dumps(imgs))
(src/'inline.html').write_text(fragment,encoding='utf8')
(root/'Booklet-preview.html').write_text((src/'wrapper.html').read_text(encoding='utf8').replace('INSERT_FRAGMENT_HERE',fragment),encoding='utf8')
