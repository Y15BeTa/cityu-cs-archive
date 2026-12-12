from pathlib import Path
import zipfile, wave, json, hashlib, io
from xml.etree import ElementTree as E
from PIL import Image

ROOT=Path('/Users/user/Documents/CS5187/Project')
SOURCE=ROOT/'slides/CS5187_Project_YuXXXX_嵌入音频前_20261122.pptx.bak'
OUTPUT=ROOT/'.slides-build/audio_compat_candidate.pptx'
NS={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
REL=NS['r']; logs=[]
poster=io.BytesIO((ROOT/'.slides-build/narration-play.png').read_bytes())
with zipfile.ZipFile(SOURCE) as z: data={n:z.read(n) for n in z.namelist()}
assert not any(n.endswith('.wav') for n in data)
data['ppt/media/narration-play.png']=poster.getvalue()
for page in range(1,13):
    path=ROOT/f'slides/audio_clean/Slide{page:02}.wav'
    wav_audio=path.read_bytes()
    audio=(ROOT/f'.slides-build/audio-mp3/Slide{page:02}.mp3').read_bytes()
    with wave.open(io.BytesIO(wav_audio)) as w:
        duration=w.getnframes()/w.getframerate()
        assert (w.getnchannels(),w.getsampwidth(),w.getframerate())==(1,2,16000)
    name=f'ppt/slides/slide{page}.xml'; original=data[name].decode()
    tree=E.fromstring(original)
    assert tree.find('p:timing',NS) is None
    sid=max(int(x.attrib['id']) for x in tree.findall('.//p:cNvPr',NS))+1
    pic=f'''<p:pic xmlns:a="{NS['a']}" xmlns:r="{NS['r']}"><p:nvPicPr><p:cNvPr id="{sid}" name="Slide {page} English narration"><a:hlinkClick action="ppaction://media"/></p:cNvPr><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr><a:videoFile r:link="rIdNarrationAudio"/><p:extLst><p:ext uri="{{DAA4B4D4-6D71-4841-9C94-3DE7FCFB9230}}"><p14:media xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" r:embed="rIdNarrationMedia"/></p:ext></p:extLst></p:nvPr></p:nvPicPr><p:blipFill><a:blip r:embed="rIdNarrationPoster"/><a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr><a:xfrm><a:off x="11521440" y="6126480"/><a:ext cx="365760" cy="263460"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>'''
    timing=f'''<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:audio isNarration="1"><p:cMediaNode vol="100000" numSld="1" showWhenStopped="1"><p:cTn id="2" dur="{round(duration*1000)}" fill="remove" display="0"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="{sid}"/></p:tgtEl></p:cMediaNode></p:audio></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>'''
    new=original.replace('</p:spTree>',pic+'</p:spTree>')
    # Timing precedes any slide extension list, following clrMapOvr/transition.
    end=new.rfind('</p:sld>'); ext=new.find('<p:extLst',new.find('</p:cSld>'))
    insert=ext if ext>=0 else end
    new=new[:insert]+timing+new[insert:]
    E.fromstring(new)
    # Removing the added nodes must restore the exact original slide XML.
    assert new.replace(pic,'').replace(timing,'')==original
    data[name]=new.encode()
    rn=f'ppt/slides/_rels/slide{page}.xml.rels'; rels=data[rn].decode()
    additions=''.join(f'<Relationship Id="{rid}" Type="{typ}" Target="{target}"/>' for rid,typ,target in [
        ('rIdNarrationAudio',REL+'/audio',f'../media/narration{page:02}.mp3'),
        ('rIdNarrationMedia','http://schemas.microsoft.com/office/2007/relationships/media',f'../media/narration{page:02}.mp3'),
        ('rIdNarrationPoster',REL+'/image','../media/narration-play.png')])
    assert 'rIdNarration' not in rels
    data[rn]=rels.replace('</Relationships>',additions+'</Relationships>').encode()
    data[f'ppt/media/narration{page:02}.mp3']=audio
    logs.append({'slide':page,'seconds':duration,'sha256':hashlib.sha256(audio).hexdigest(),'shape_id':sid,'playback':'slide-entry timing; numSld=1; native playback pending'})
ct=data['[Content_Types].xml'].decode()
data['[Content_Types].xml']=ct.replace('</Types>','<Default Extension="mp3" ContentType="audio/mpeg"/></Types>').encode()
for name,b in data.items():
    if name.endswith(('.xml','.rels')): E.fromstring(b)
with zipfile.ZipFile(OUTPUT,'w',zipfile.ZIP_DEFLATED) as z:
    for n,b in data.items(): z.writestr(n,b)
(ROOT/'.slides-build/audio_compat_embedding_manifest.json').write_text(json.dumps({'slides':logs,'total_seconds':sum(x['seconds'] for x in logs),'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'original_shapes_and_text_preserved':True,'visible_play_control_added':True,'notes_and_other_original_parts_preserved':True},indent=2))
print(json.dumps({'output':str(OUTPUT),'slides':len(logs),'seconds':sum(x['seconds'] for x in logs)}))
