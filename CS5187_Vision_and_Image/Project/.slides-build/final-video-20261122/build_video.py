from pathlib import Path
from zipfile import ZipFile
import hashlib, json, math, subprocess

root=Path('/Users/user/Documents/CS5187/Project')
build=root/'.slides-build/final-video-20261122'
ppt=root/'正式提交物/CS5187_Project_Presentation_YuXXXX_XXXX.pptx'
out=root/'正式提交物/CS5187_Project_Presentation_YuXXXX_XXXX.mp4'
assert not out.exists(), 'Refusing to overwrite existing video'
ffmpeg='/opt/homebrew/bin/ffmpeg'
ffprobe='/opt/homebrew/bin/ffprobe'

def probe(path):
    return json.loads(subprocess.check_output([ffprobe,'-v','error','-show_streams','-show_format','-of','json',str(path)]))

entries=[]
with ZipFile(ppt) as z:
    for i in range(1,13):
        audio=build/f'narration{i:02d}.mp3'
        data=z.read(f'ppt/media/narration{i:02d}.mp3')
        audio.write_bytes(data)
        image=build/f'slide-{i:02d}.png'
        assert image.exists(), image
        duration=float(probe(audio)['format']['duration'])
        # Round each segment to a complete frame and leave a short page break.
        segment_duration=math.ceil((duration+0.25)*10)/10
        segment=build/f'segment{i:02d}.mp4'
        cmd=[ffmpeg,'-nostdin','-y','-v','error','-loop','1','-framerate','10','-i',str(image),'-i',str(audio),
             '-map','0:v:0','-map','1:a:0','-vf','scale=1920:1080:flags=lanczos,setsar=1',
             '-c:v','libx264','-preset','veryfast','-tune','stillimage','-crf','18','-pix_fmt','yuv420p',
             '-r','10','-c:a','aac','-b:a','160k','-ar','48000','-ac','1','-af','apad',
             '-t',str(segment_duration),'-movflags','+faststart',str(segment)]
        subprocess.run(cmd,check=True)
        entries.append({'slide':i,'audio_seconds':duration,'video_seconds':segment_duration,
                        'audio_sha256':hashlib.sha256(data).hexdigest(),
                        'image_sha256':hashlib.sha256(image.read_bytes()).hexdigest()})
        print(f'Encoded slide {i}: {segment_duration:.1f}s',flush=True)

concat=build/'segments.ffconcat'
concat.write_text('ffconcat version 1.0\n'+''.join(f"file '{build/f'segment{i:02d}.mp4'}'\n" for i in range(1,13)))
subprocess.run([ffmpeg,'-nostdin','-v','error','-f','concat','-safe','0','-i',str(concat),
                '-c','copy','-movflags','+faststart',str(out)],check=True)
result=probe(out)
subprocess.run([ffmpeg,'-nostdin','-v','error','-i',str(out),'-f','null','-'],check=True)
videos=[s for s in result['streams'] if s['codec_type']=='video']
audios=[s for s in result['streams'] if s['codec_type']=='audio']
assert len(videos)==len(audios)==1
assert abs(float(videos[0]['duration'])-float(audios[0]['duration']))<0.15
receipt={'source_pptx_sha256':hashlib.sha256(ppt.read_bytes()).hexdigest(),
         'output_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),
         'segments':entries,'probe':result,'full_decode':'passed',
         'role':'Optional playback backup; PDF and narrated PPTX remain required deliverables.'}
(build/'validation.json').write_text(json.dumps(receipt,indent=2))
print(json.dumps({'output':str(out),'seconds':result['format']['duration'],
                  'bytes':out.stat().st_size,'full_decode':'passed'}),flush=True)
