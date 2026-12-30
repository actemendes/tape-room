"""Portable capture and export. Never fall back to the default camera or microphone."""
import os, re, sys, json, shutil, subprocess as sp, threading, time, tempfile
from pathlib import Path
from datetime import datetime

HERE = Path(__file__).resolve().parent
WIN = sys.platform == 'win32'
ROOT = HERE.parent / 'Recordings' if WIN else Path(os.environ.get('TAPE_ROOM_DIR', HERE.parent))
DEVICE = Path('/dev/v4l/by-id/usb-ARKMICRO_USB2.0_PC_CAMERA-video-index0')
FLAGS = sp.CREATE_NO_WINDOW if WIN else 0
FRAME = 480*360*3
def tool(name):
    if WIN: return str(HERE / (name+'.exe'))
    return shutil.which(name) or str(Path.home()/'.local/bin'/name)

def run(args, timeout=15):
    return sp.run(args, stdout=sp.PIPE, stderr=sp.PIPE, stdin=sp.DEVNULL,
                  creationflags=FLAGS, timeout=timeout)

def dshow(text):
    devs = []
    for line in text.splitlines():
        m = re.search(r'"(.*)" \((video|audio)\)',line)
        alt = re.search(r'Alternative name "(.*)"',line)
        if m: devs.append([m[2],m[1],m[1]])
        elif alt and devs: devs[-1][2]=alt[1]
    matches = [ident for typ,name,ident in devs if typ=='video' and 'vid_18ec&pid_5555' in ident.lower()]
    if not matches:
        matches = [ident for typ,name,ident in devs if typ=='video' and name.upper()=='USB2.0 PC CAMERA' and 'vid_' not in ident.lower()]
    inputs = [(name,ident) for typ,name,ident in devs if typ=='audio']
    usb = [ident for name,ident in inputs if any(k in (name+' '+ident).lower() for k in ('arkmicro','usb2.0 pc camera','vid_18ec&pid_5555'))]
    return (matches[0] if len(matches)==1 else '',usb[0] if len(usb)==1 else '',inputs)

def detect():
    if WIN:
        r=run([tool('ffmpeg'),'-hide_banner','-list_devices','true','-f','dshow','-i','dummy'],10)
        return dshow(r.stderr.decode('utf8','replace'))
    try: ok=Path('/proc/asound/CAMERA/usbid').read_text().strip()=='18ec:5555'
    except OSError: ok=False
    return (str(DEVICE) if DEVICE.exists() else '', 'hw:CARD=CAMERA,DEV=0' if ok else '', [])

def unique(stem,ext):
    p=ROOT/(stem+ext)
    i=1
    while p.exists():
        i+=1;p=ROOT/f'{stem}-{i}{ext}'
    return p

def command(video,audio,dest,vhs):
    a=[tool('ffmpeg'),'-hide_banner','-loglevel','error','-n','-thread_queue_size','256']
    sound=bool(dest and audio)
    if WIN:
        src='video='+video+(':audio='+audio if sound else '')
        a+=['-f','dshow','-rtbufsize','128M','-video_size','640x480','-framerate','30','-vcodec','mjpeg','-i',src]
    else:
        a+=['-f','v4l2','-input_format','mjpeg','-video_size','640x480','-framerate','30','-i',video]
        if sound:a+=['-thread_queue_size','1024','-f','alsa','-sample_rate','48000','-ch_layout','mono','-i',audio]
    if dest:
        a+=['-map','0:v','-c:v','copy']
        if sound:a+=['-map','0:a' if WIN else '1:a','-af','aresample=async=100:first_pts=0','-ar','48000','-ac','1','-c:a','pcm_s16le']
        a+=[str(dest)]
    vf='fps=15,scale=480:360'
    if vhs:vf+=',gblur=sigma=1.1:sigmaV=0.4:planes=1,gblur=sigma=2:sigmaV=1:planes=6,chromashift=cbh=1:crh=1,noise=alls=4:allf=t'
    return a+['-map','0:v','-an','-vf',vf,'-pix_fmt','rgb24','-f','rawvideo','pipe:1']

class Stream:
    def __init__(self,args,dest,done):
        self.dest=dest; self.start=time.monotonic(); self.last=0; self.frame=None
        self.stopping=False;self.errors=''
        self.p=sp.Popen(args,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.PIPE,creationflags=FLAGS)
        def stderr():
            for line in self.p.stderr:self.errors=(self.errors+line.decode('utf8','replace'))[-1200:]
        def read():
            while True:
                data=self.p.stdout.read(FRAME)
                if len(data)!=FRAME:break
                self.frame=data;self.last=time.monotonic()
            done(self,self.p.wait())
        for fn in (stderr,read):threading.Thread(target=fn,daemon=True).start()
    def stop(self):
        if self.stopping:return
        self.stopping=True
        def finish():
            try:self.p.stdin.write(b'q');self.p.stdin.flush();self.p.wait(7)
            except (OSError,sp.TimeoutExpired):
                if self.p.poll() is None:self.p.terminate()
        threading.Thread(target=finish,daemon=True).start()

def probe(path):
    r=run([tool('ffprobe'),'-v','error','-select_streams','v:0','-show_entries','stream=width,height:format=duration','-of','json',str(path)])
    j=json.loads(r.stdout);v=j['streams'][0]
    return float(j['format']['duration']),v['width'],v['height']

def thumbnail(path,t):
    return run([tool('ffmpeg'),'-v','error','-ss',str(min(t*.3,10)),'-i',str(path),'-vf','scale=224:168:force_original_aspect_ratio=decrease,pad=224:168:(ow-iw)/2:(oh-ih)/2','-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-']).stdout

def export(path,progress):
    total,w,h=probe(path)
    if (w,h)!=(640,480) or total<=0:raise ValueError('Для VHS нужен файл 640 × 480')
    out=unique(path.stem+'-VHS','.mp4')
    temp=ROOT/('.'+out.stem+'-'+str(time.time_ns())+'.mp4')
    vf='fps=25,setparams=range=limited,format=yuv422p,gblur=sigma=1.38:sigmaV=0.52:steps=3:planes=1,gblur=sigma=2.85:sigmaV=1.4:steps=3:planes=6'
    decode=[tool('ffmpeg'),'-v','error','-xerror','-i',str(path),'-map','0:v:0','-vf',vf,'-f','rawvideo','-']
    encode=[tool('ffmpeg'),'-n','-v','error','-progress','pipe:1','-nostats','-f','rawvideo','-pix_fmt','yuv422p','-s','640x480','-r','25','-i','-','-i',str(path),'-map','0:v','-map','1:a:0?','-vf','format=yuv420p,setsar=1','-c:v','libx264','-preset','veryfast','-crf','16','-c:a','aac','-b:a','160k','-movflags','+faststart',str(temp)]
    jobs=[]
    try:
        with tempfile.TemporaryFile() as logs:
            for cmd in (decode,[str(HERE/('tape.exe' if WIN else 'tape'))],encode):
                p=sp.Popen(cmd,stdin=jobs[-1].stdout if jobs else sp.DEVNULL,stdout=sp.PIPE,stderr=logs,creationflags=FLAGS)
                if jobs:jobs[-1].stdout.close()
                jobs.append(p)
            for line in p.stdout:
                if line.startswith(b'out_time_us=') and line[12:].strip().isdigit():progress(min(99,int(float(line[12:])/10000/total)))
            if any([j.wait() for j in reversed(jobs)]) or probe(temp)[0]<total-.5:
                logs.seek(0);raise RuntimeError('Ошибка VHS '+logs.read()[-220:].decode('utf8','replace'))
            temp.rename(out)
            return out
    finally:
        for j in jobs:
            if j.poll() is None:j.kill()
        if temp.exists():temp.unlink()
