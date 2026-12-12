from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from xml.etree import ElementTree as E
import json,re,hashlib
r=Path('/Users/user/Documents/CS5187/Project');b=r/'.slides-build/review-fixes-20261122'
with ZipFile(b/'CS5187_Project_YuXXXX_Playback_v2.pptx') as z:items={n:z.read(n) for n in z.namelist()};infos=z.infolist()
with ZipFile(b/'artifact-edits.pptx') as z:edited={i:z.read(f'ppt/slides/slide{i}.xml').decode() for i in [8,9]}
def named_fragment(s,name,tag='sp'):
 arr=re.findall(fr'<p:{tag}>.*?</p:{tag}>',s)
 match=[x for x in arr if f'name="{name}"' in x]
 assert len(match)==1,(name,len(match))
 return match[0]
for i,name in [(8,'Conditional metric definition'),(9,'Gallery fusion chart caption')]:
 n=f'ppt/slides/slide{i}.xml';s=items[n].decode();old=named_fragment(s,name);new=named_fragment(edited[i],name)
 items[n]=s.replace(old,new).encode()
n='ppt/slides/slide9.xml';s=items[n].decode()
for name in ['Human result label','Human result values','Human result gain','Human result interval','Human result scope']:
 new=named_fragment(edited[9],name)
 s=s.replace('</p:spTree>',new+'</p:spTree>')
old_pic=named_fragment(s,'Picture 4','pic');new_pic=named_fragment(edited[9],'Picture 4','pic')
xfrm=re.search(r'<a:xfrm[^>]*>.*?</a:xfrm>',new_pic).group()
updated=re.sub(r'<a:xfrm[^>]*>.*?</a:xfrm>',lambda _:xfrm,old_pic,count=1)
s=s.replace(old_pic,updated);items[n]=s.encode()
items['ppt/media/image3.png']=(r/'report/figs/F2_scale_benchmark.png').read_bytes()
edit=json.loads((b/'notes-change.json').read_text());n='ppt/notesSlides/notesSlide8.xml';s=items[n].decode();assert s.count(edit['old'])==1
items[n]=s.replace(edit['old'],edit['next']).encode()
for i in [8,9]:
 e=E.fromstring(items[f'ppt/slides/slide{i}.xml']);ids=[x.attrib['id'] for x in e.iter('{http://schemas.openxmlformats.org/presentationml/2006/main}cNvPr')]
 assert len(ids)==len(set(ids)),ids
out=b/'candidate.pptx'
with ZipFile(out,'w',compression=ZIP_DEFLATED) as z:
 for info in infos:z.writestr(info,items[info.filename])
with ZipFile(b/'CS5187_Project_YuXXXX_Playback_v2.pptx') as a,ZipFile(out) as z:
 changed=[n for n in a.namelist() if a.read(n)!=z.read(n)]
 assert sorted(changed)==sorted(['ppt/media/image3.png','ppt/slides/slide8.xml','ppt/slides/slide9.xml','ppt/notesSlides/notesSlide8.xml'])
 aud=[n for n in a.namelist() if n.endswith('.mp3')];assert len(aud)==12
 assert all(a.read(n)==z.read(n) for n in aud)
 for i in range(1,13):
  n=f'ppt/slides/slide{i}.xml';assert re.search(rb'<p:timing>.*?</p:timing>',a.read(n)).group()==re.search(rb'<p:timing>.*?</p:timing>',z.read(n)).group()
 (b/'media-preservation.json').write_text(json.dumps({'changed_parts':changed,'audio_unchanged':12,'timing_unchanged':12,'sha256':hashlib.sha256(out.read_bytes()).hexdigest()},indent=2))
print('Preserved 12 audio files and 12 timing blocks; modified only slides8/9 content and slide8 source note.')
