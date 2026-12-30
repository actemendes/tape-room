"""Assemble the x64 distribution from verified local packages, never copy the user's gallery."""
from pathlib import Path
import zipfile, shutil, hashlib, sys, os
base=Path(sys.argv[1])
src=Path(__file__).resolve().parent
out=base/'TapeRoom';rt=out/'runtime';lic=out/'licenses'
for d in (rt,lic,out/'Recordings'):d.mkdir(exist_ok=True,parents=True)
def extract(z,key,path):
    path.parent.mkdir(parents=True,exist_ok=True)
    with z.open(key) as r,path.open('wb') as w:shutil.copyfileobj(r,w)
def verify(pkg,checksum):
    assert hashlib.file_digest(open(base/pkg,'rb'),'sha256').hexdigest()==(base/checksum).read_text().split()[0].lower(),pkg
for item in ['PySide6_Essentials','shiboken6','vc']:verify(item+'.whl',item+'.sha')
verify('ff.zip','ff.sha')
with zipfile.ZipFile(base/'python.zip') as z:
    assert z.testzip() is None
    z.extractall(rt)
(rt/'python312._pth').write_text('python312.zip\n.\n',encoding='ascii')
for item in ['PySide6_Essentials','shiboken6','vc']:
    with zipfile.ZipFile(base/(item+'.whl')) as z:
        for name in z.namelist():
            if name.endswith('/'):continue
            p=Path(name)
            if 'license' in name.lower() or p.name=='METADATA':
                extract(z,name,lic/item/p.name)
            if item=='vc':
                if '/Scripts/' in name and name.endswith('.dll'):extract(z,name,rt/p.name)
                continue
            if name.lower().endswith('.py') or name.startswith('PySide6/support/') or name.startswith('shiboken6/') and name.endswith(('.dll','.pyd')) or p.name in ('QtWidgets.pyd','QtGui.pyd','QtCore.pyd','QtSvg.pyd','Qt6Core.dll','Qt6Gui.dll','Qt6Widgets.dll','Qt6Svg.dll','pyside6.abi3.dll','qwindows.dll','qoffscreen.dll','qsvg.dll','qico.dll','qjpeg.dll','qsvgicon.dll','qt.conf'):
                extract(z,name,rt/p)
with zipfile.ZipFile(base/'ff.zip') as z:
    for name in z.namelist():
        if name.endswith('/'):continue
        p=Path(name)
        if p.name in ('ffmpeg.exe','ffprobe.exe','ffplay.exe'):extract(z,name,rt/p.name)
        if 'license' in name.lower() or p.name.lower().startswith('readme'):extract(z,name,lic/'FFmpeg'/p.name)
for f in ['ffmpeg.exe','ffprobe.exe','ffplay.exe','PySide6/plugins/platforms/qwindows.dll','PySide6/QtWidgets.pyd']:assert (rt/f).exists(),f
for name in ['app.py','engine.py','icon.svg','camera.svg','launcher.c']:shutil.copy2(src/name,rt)
shutil.copy2(src.parent/'tape.c',rt)
shutil.copy2(base/'TapeRoom.exe',out);shutil.copy2(base/'tape.exe',rt)
shutil.copy2(src/'PORTABLE.txt',out/'README.txt')
for f in ['GPL-3','LGPL-3']:shutil.copy2('/usr/share/common-licenses/'+f,lic/(f+'.txt'))
if '--zip' in sys.argv:
    file=src.parent/'TapeRoom-Windows-x64.zip'
    with zipfile.ZipFile(file,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        z.writestr('TapeRoom/Recordings/',b'')
        for p in sorted(out.rglob('*')):
            if not p.is_file() or 'Recordings' in p.parts or '__pycache__' in p.parts:continue
            z.write(p,p.relative_to(base))
    print(file,file.stat().st_size)
