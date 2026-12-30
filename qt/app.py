import os, sys, time, threading, shutil, subprocess as sp, traceback
from datetime import datetime
from pathlib import Path
from PySide6.QtCore import Qt, QTimer, QSize, QObject, Signal, QUrl, QLockFile, QStandardPaths
from PySide6.QtGui import QIcon, QImage, QPixmap, QPainter, QDesktopServices, QColor
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (QApplication,QWidget,QLabel,QHBoxLayout,QVBoxLayout,QPushButton,
    QScrollArea,QButtonGroup,QFrame,QMenu,QMessageBox,QSizePolicy)
import engine as e

C=Qt.AlignmentFlag.AlignCenter
STYLE="""
QWidget {background:#050506;color:#f6f6f7;font-size:14px;}
QLabel {background:transparent;}
QLabel#muted {color:#b0b0b7;font-size:13px;}
QLabel#detail {color:#babac1;font-size:12px;}
QLabel#heading {font-size:20px;font-weight:600;}
QLabel#caption {font-weight:600;}
QFrame#side,QWidget#items,QScrollArea {background:#141416;border:none;}
QFrame#side {border-left:1px solid #28282b;}
QFrame#divider {background:#2b2b2f;}
QPushButton {border:none;background:transparent;padding:0;border-radius:10px;font-weight:500;}
QPushButton:hover {background:#29292c;}
QPushButton:pressed {background:#39393d;}
QPushButton:focus {border:1px solid #8a8a91;}
QPushButton:disabled {color:#757578;}
QPushButton#mode {border-radius:20px;}
QPushButton#mode:checked {color:#ffda75;background:#28282b;}
QPushButton#round {border-radius:24px;background:#242427;}
QPushButton#round:hover,QPushButton#small:hover {background:#39393d;}
QPushButton#small {font-size:12px;padding:4px 10px;background:#27272b;border-radius:8px;}
QPushButton#shutter {border:3px solid #fafafa;border-radius:38px;background:#050506;}
QPushButton#shutter:disabled {border-color:#77777c;}
QPushButton#shutter:hover {background:#262629;}
QPushButton#clip {background:#242427;border-radius:6px;}
QLabel#length {background:rgba(0,0,0,195);border-radius:4px;font-size:11px;padding:2px 4px;}
QLabel#notice {background:rgba(35,35,38,245);padding:10px 14px;border-radius:10px;}
QScrollBar:vertical {background:#141416;width:8px;}
QScrollBar::handle:vertical {background:#48484e;border-radius:4px;min-height:32px;}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {height:0;}
QMenu {background:#212124;border:1px solid #464649;padding:6px;}
QMenu::item {padding:8px 18px;}
QMenu::item:selected {background:#424246;}
QToolTip {color:white;background:#323236;border:0;padding:5px;}
QMessageBox QPushButton {padding:8px 16px;background:#333337;}
"""
paths={
'grid':'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
'pause':'M9 5v14 M15 5v14',
'play':'M6 4l13 8-13 8z',
'folder':'M2 6q0-2 2-2h5l2 3h9q2 0 2 2v9q0 2-2 2H4q-2 0-2-2z M2 10h20',
'mic':'M9 5a3 3 0 0 1 6 0v7a3 3 0 0 1-6 0z M5 11a7 7 0 0 0 14 0 M12 18v4',
'mute':'M9 5a3 3 0 0 1 6 0v6 M9 10v2a3 3 0 0 0 4 3 M5 11a7 7 0 0 0 11 6 M19 11l-1 3 M12 18v4 M3 3l18 18',
'side':'M4 3h16q1 0 1 2v14q0 2-2 2H5q-2 0-2-2V5q0-2 1-2 M15 3v18',
'audio':'M4 9v6 M8 5v14 M12 2v20 M16 6v12 M20 9v6'
}
def svg(source,size):
    r=QSvgRenderer(source);p=QPixmap(size*2,size*2);p.fill(Qt.GlobalColor.transparent)
    painter=QPainter(p);r.render(painter);painter.end();p.setDevicePixelRatio(2);return p
def icon(key):
    return QIcon(svg(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="{paths[key]}" fill="none" stroke="#eeeeef" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'.encode(),24))
def row(parent=None,gap=8):
    a=QHBoxLayout(parent);a.setContentsMargins(0,0,0,0);a.setSpacing(gap);return a
def col(parent=None,gap=8):
    a=QVBoxLayout(parent);a.setContentsMargins(0,0,0,0);a.setSpacing(gap);return a
def label(text='',style='muted'):
    w=QLabel(text);w.setObjectName(style);w.setTextFormat(Qt.TextFormat.PlainText);return w
def btn(text,fn,style='',hint='',key=None):
    b=QPushButton(text);b.setObjectName(style);b.setToolTip(hint);b.setAccessibleName(hint or text)
    b.setCursor(Qt.CursorShape.PointingHandCursor);b.clicked.connect(lambda _:fn())
    if key:
        b.setIcon(icon(key));n=48 if style=='round' else 36;b.setFixedSize(n,n);b.setIconSize(QSize(22,22))
    return b
def rgb(data,w,h):return QPixmap.fromImage(QImage(data,w,h,w*3,QImage.Format.Format_RGB888).copy())
def clock(seconds):
    m,s=divmod(int(seconds),60);return f'{m//60:02}:{m%60:02}:{s:02}'
def thread(fn):threading.Thread(target=fn,daemon=True).start()

class Screen(QWidget):
    def __init__(self):
        super().__init__();self.frame=None;self.hint='Подключите Espada к USB'
        self.setMinimumSize(360,200);self.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Expanding)
        self.camera=svg(str(e.HERE/'camera.svg'),90)
        self.note=label('','notice');self.note.setParent(self);self.note.hide()
        self.delay=QTimer(self);self.delay.setSingleShot(True);self.delay.timeout.connect(self.note.hide)
    def message(self,s):
        self.note.setText(self.fontMetrics().elidedText(s,Qt.TextElideMode.ElideRight,self.width()-60))
        self.note.setToolTip(s);self.note.adjustSize();self.note.show();self.place();self.delay.start(5200)
    def place(self):self.note.move((self.width()-self.note.width())//2,self.height()-self.note.height()-16)
    def resizeEvent(self,ev):self.place()
    def paintEvent(self,ev):
        p=QPainter(self);p.fillRect(self.rect(),QColor('#101012'));x=self.width()//2;y=self.height()//2
        if self.frame:
            p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            size=self.frame.size().scaled(self.size(),Qt.AspectRatioMode.KeepAspectRatio)
            p.translate(x-size.width()//2,y-size.height()//2)
            p.drawPixmap(0,0,size.width(),size.height(),self.frame)
        else:
            p.drawPixmap(x-45,y-64,self.camera);p.setPen(QColor('#eeeeef'))
            p.drawText(0,y+28,self.width(),30,C,self.hint)
        p.end()

class Shutter(QPushButton):
    def paintEvent(self,event):
        super().paintEvent(event);p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen);p.setBrush(QColor('#ff4549' if self.isEnabled() else '#813337'))
        if self.property('recording'):p.drawRoundedRect(24,24,28,28,5,5)
        else:
            r=26 if self.isDown() else 29;p.drawEllipse(38-r,38-r,2*r,2*r)
        p.end()

class Room(QWidget):
    devices=Signal(object);ended=Signal(object,int);loaded=Signal(int,str,float,bytes)
    progress=Signal(str);rendered=Signal(str)
    def __init__(self):
        super().__init__();self.setWindowTitle('Tape Room');self.setWindowIcon(QIcon(svg(str(e.HERE/'icon.svg'),128)))
        self.resize(1080,720);self.setMinimumSize(820,550)
        self.video=self.mic=self.choice='';self.inputs=[];self.stream=None
        self.paused=self.muted=self.closing=self.rendering=self.pending=self.scanning=False
        self.prev=None;self.retry=0;self.files=None;self.gen=0;self.flat=False
        main=row(self,0);left=col(gap=0);left.setContentsMargins(20,0,20,16);main.addLayout(left,1)
        top=row();left.addLayout(top);top.setContentsMargins(0,8,0,8)
        self.status=label();self.timer=label('00:00:00','timer');self.timer.setAlignment(C)
        top.addWidget(self.status,1);top.addWidget(self.timer)
        actions=row();top.addLayout(actions,1);actions.addStretch()
        if e.WIN:actions.addWidget(btn('',self.choose,'','Выбрать вход Espada','audio'))
        self.sound=btn('',self.mute,'','Выключить USB-звук','mic');actions.addWidget(self.sound)
        self.screen=Screen();left.addWidget(self.screen,1)
        meta=row();meta.setContentsMargins(0,10,0,12);left.addLayout(meta)
        meta.addWidget(label('4:3    ·    640 × 480'));meta.addStretch();self.info=label();meta.addWidget(self.info)
        modes=row(gap=4);left.addLayout(modes);modes.addStretch();self.group=QButtonGroup(self)
        self.normal=btn('Видео',self.toggle,'mode','Сохранить оригинал MKV')
        self.fx=btn('VHS',self.toggle,'mode','Сохранить оригинал и копию VHS Classic')
        for b in (self.normal,self.fx):
            b.setCheckable(True);b.setFixedSize(88,40);self.group.addButton(b);modes.addWidget(b)
        self.normal.setChecked(True);modes.addStretch()
        controls=row(gap=44);left.addLayout(controls);controls.setContentsMargins(0,16,0,0)
        controls.addStretch();controls.addWidget(btn('',self.sidebar,'round','Показать или скрыть галерею','grid'))
        self.rec=Shutter();self.rec.setObjectName('shutter');self.rec.setFixedSize(76,76)
        self.rec.setCursor(Qt.CursorShape.PointingHandCursor);self.rec.clicked.connect(self.record);controls.addWidget(self.rec)
        self.pause=btn('',self.disconnect,'round','Отключить захват','pause');controls.addWidget(self.pause);controls.addStretch()
        self.panel=QFrame();self.panel.setObjectName('side');self.panel.setFixedWidth(350);main.addWidget(self.panel)
        side=col(self.panel);side.setContentsMargins(16,12,8,12);head=row();side.addLayout(head)
        head.addWidget(label('Галерея','heading'));self.count=label();head.addWidget(self.count);head.addStretch()
        head.addWidget(btn('',lambda:QDesktopServices.openUrl(QUrl.fromLocalFile(str(e.ROOT))),'','Открыть папку записей','folder'))
        self.scroll=QScrollArea();self.scroll.setWidgetResizable(True);self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        side.addWidget(self.scroll,1);self.report=label();self.report.setWordWrap(True);side.addWidget(self.report);self.space=label();side.addWidget(self.space)
        self.devices.connect(self.found);self.ended.connect(self.finished);self.loaded.connect(self.showthumb)
        self.progress.connect(self.report.setText);self.rendered.connect(self.complete)
        self.refresh();self.scan();self.tick()
        for interval,fn in [(40,self.paint),(200,self.tick),(3000,self.scan),(4000,self.refresh)]:
            t=QTimer(self);t.timeout.connect(fn);t.start(interval)
    def sidebar(self):self.panel.setVisible(self.panel.isHidden())
    def choose(self):
        if self.recording() or self.pending:return
        m=QMenu(self)
        for name,value in [('Автовыбор Espada','')]+self.inputs:
            act=m.addAction(name);act.setCheckable(True);act.setChecked(self.choice==value)
            act.triggered.connect(lambda _,v=value:setattr(self,'choice',v))
        m.exec(self.cursor().pos())
    def audio(self):
        if self.muted:return ''
        if self.choice:return self.choice if self.choice in dict((i,n) for n,i in self.inputs) else ''
        return self.mic
    def mute(self):
        self.muted=not self.muted;self.sound.setIcon(icon('mute' if self.muted else 'mic'))
        self.sound.setToolTip('Включить USB-звук' if self.muted else 'Выключить USB-звук')
    def toggle(self):
        if self.prev==self.fx.isChecked():return
        if self.fx.isChecked():self.screen.message('После записи будет создана отдельная VHS-копия')
        if self.stream and not self.recording():self.stream.stop()
    def disconnect(self):
        self.paused=not self.paused;self.pause.setIcon(icon('play' if self.paused else 'pause'))
        self.pause.setToolTip('Подключить захват' if self.paused else 'Отключить захват')
        if self.stream:self.stream.stop()
        if not self.paused:self.scan()
    def scan(self):
        if self.scanning or self.closing or self.recording() or self.pending:return
        self.scanning=True
        def worker():
            try:result=e.detect()
            except Exception:result=('', '', [])
            self.devices.emit(result)
        thread(worker)
    def found(self,result):
        self.scanning=False
        if not self.recording() and not self.pending:self.video,self.mic,self.inputs=result
    def recording(self):return bool(self.stream and self.stream.dest)
    def record(self):
        if self.recording():self.stream.stop()
        elif self.stream and not self.rendering:
            self.pending=True;self.stream.stop()
        self.tick()
    def launch(self,dest=None):
        self.prev=self.fx.isChecked()
        try:
            self.stream=e.Stream(e.command(self.video,self.audio(),dest,self.prev),dest,self.ended.emit)
        except OSError as err:
            self.retry=time.monotonic()+5;self.screen.message(str(err))
    def finished(self,obj,code):
        if obj is not self.stream:return
        self.stream=None;self.screen.frame=None;self.screen.update()
        if obj.dest:
            if code==0 and obj.dest.exists() and obj.dest.stat().st_size>1000:
                self.screen.message('Сохранено   '+obj.dest.name)
                if self.prev:self.export(obj.dest)
            else:self.screen.message('Запись прервана. Проверьте USB и файл.')
            self.refresh()
        if code:
            self.screen.setToolTip(obj.errors);self.retry=time.monotonic()+4
            if not obj.dest:self.screen.message('Не удалось открыть Espada. Закройте другие программы захвата.')
        start=self.pending;self.pending=False
        if self.closing:
            if not self.rendering:self.close()
        elif start and not code and self.video and (self.muted or self.audio()):
            self.launch(e.unique(datetime.now().strftime('Sony-%Y%m%d-%H%M%S'),'.mkv'))
        self.tick()
    def paint(self):
        if self.stream and self.stream.frame is not None:
            data=self.stream.frame;self.stream.frame=None
            self.screen.frame=rgb(data,480,360);sample=data[::309];self.flat=max(sample)-min(sample)<26;self.screen.update()
    def tick(self):
        now=time.monotonic();free=shutil.disk_usage(e.ROOT).free/2**30
        self.space.setText(f'{free:.1f} ГиБ свободно')
        if self.video and not (self.paused or self.stream or self.closing) and now>=self.retry:self.launch()
        rec=self.recording();s=self.stream;live=bool(s and s.last and now-s.last<2)
        if s and (not self.video or (rec and free<.25) or now-(s.last or s.start)>12):s.stop()
        busy=bool(self.closing or self.pending or (s and s.stopping))
        if not live:self.screen.frame=None
        self.status.setText('Переключение…' if busy else 'Захват отключён' if self.paused else ('Однотонный кадр' if self.flat else 'Espada подключена') if live else 'Ожидание видео' if self.video else 'Нет подключения')
        self.screen.hint='Захват отключён' if self.paused else 'Ожидание видео…' if self.video else 'Подключите Espada к USB'
        if not live:self.screen.update()
        self.timer.setText(clock(now-s.start if rec else 0))
        color='#ff5559' if rec else '#fafafa'
        self.timer.setStyleSheet('font: 18px "Consolas", "DejaVu Sans Mono"; color:'+color)
        self.info.setText('Без звука' if self.muted else '48 кГц  ·  Моно' if self.audio() else 'Нет USB-звука')
        self.rec.setEnabled(not busy and (rec or (live and free>.5 and (self.muted or bool(self.audio())) and not self.rendering)))
        reason='Нет сигнала Espada' if not live else 'Идёт экспорт VHS' if self.rendering else 'Мало места' if free<=.5 else 'Выберите вход или отключите звук'
        hint='Остановить запись' if rec else 'Начать запись' if self.rec.isEnabled() else reason
        self.rec.setToolTip(hint);self.rec.setAccessibleName(hint);self.rec.setProperty('recording',rec);self.rec.update()
        for b in (self.normal,self.fx,self.pause,self.sound):b.setEnabled(not busy and not rec)
    def refresh(self):
        try:
            files=sorted([p for p in e.ROOT.iterdir() if p.suffix.lower() in ('.mkv','.mp4','.mov') and not p.name.startswith('.') and (not self.stream or p!=self.stream.dest)],key=lambda p:p.stat().st_mtime,reverse=True)
        except OSError:return
        if files==self.files:return
        self.files=files;self.gen+=1;gen=self.gen;self.cards={}
        items=QWidget();items.setObjectName('items');layout=col(items,12)
        self.count.setText(str(len(files)))
        if not files:layout.addWidget(label('Здесь появятся записи'))
        for p in files:
            try:stat=p.stat()
            except OSError:continue
            r=row(gap=12);layout.addLayout(r)
            clip=btn('',lambda f=p:self.play(f),'clip','Смотреть '+p.name)
            clip.setFixedSize(112,84);clip.setIconSize(QSize(112,84));r.addWidget(clip)
            length=label('…','length');length.setParent(clip);length.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            length.move(86,60);self.cards[str(p)]=(clip,length)
            fields=col(gap=4);r.addLayout(fields,1)
            try:
                dt=datetime.strptime(p.stem[:20],'Sony-%Y%m%d-%H%M%S')
                title=dt.strftime('%d.%m.%Y  %H:%M:%S')+('  VHS' if p.stem.endswith('-VHS') else '')
            except ValueError:title=p.stem
            name=label('','caption');name.setText(name.fontMetrics().elidedText(title,Qt.TextElideMode.ElideRight,181));name.setToolTip(p.name)
            fields.addWidget(name)
            fields.addWidget(label(f'{p.suffix[1:].upper()}   ·   {stat.st_size/1048576:.1f} МБ','detail'))
            actions=row(gap=6);fields.addLayout(actions)
            actions.addWidget(btn('Смотреть',lambda f=p:self.play(f),'small'))
            if p.suffix.lower()=='.mkv':actions.addWidget(btn('VHS',lambda f=p:self.export(f),'small','Создать VHS-копию MP4'))
            actions.addStretch()
            line=QFrame();line.setObjectName('divider');line.setFixedHeight(1);layout.addWidget(line)
        layout.addStretch();self.scroll.setWidget(items)
        def worker():
            for p in files:
                if self.closing or self.gen!=gen:return
                try:t=e.probe(p)[0];data=e.thumbnail(p,t)
                except Exception:t=0;data=b''
                if not self.closing:self.loaded.emit(gen,str(p),t,data)
        thread(worker)
    def showthumb(self,gen,p,t,data):
        if gen!=self.gen or p not in self.cards:return
        clip,length=self.cards[p]
        if len(data)==224*168*3:clip.setIcon(QIcon(rgb(data,224,168)))
        length.setText(clock(t) if t else '—');length.adjustSize();length.move(108-length.width(),80-length.height())
    def play(self,path):
        try:sp.Popen([e.tool('ffplay'),'-loglevel','error','-autoexit',str(path)],creationflags=e.FLAGS)
        except OSError as err:self.screen.message(str(err))
    def export(self,path):
        if self.rendering or self.recording() or self.pending:
            self.screen.message('Дождитесь окончания записи или обработки');return
        self.panel.show();self.rendering=True;self.report.setText('Подготовка VHS…')
        def worker():
            try:
                e.export(path,lambda n:self.progress.emit(f'VHS Classic   ·   {n}%'))
                self.rendered.emit('VHS сохранён')
            except Exception as err:self.rendered.emit(str(err)[:160])
        thread(worker)
    def complete(self,text):
        self.report.setText(text);self.rendering=False;self.refresh()
        if self.closing:self.close()
    def closeEvent(self,ev):
        self.closing=True;self.pending=False
        if self.stream:self.stream.stop()
        if self.rendering:self.screen.message('Окно закроется после экспорта VHS')
        if self.stream or self.rendering:ev.ignore()
        else:ev.accept()

def main():
    app=QApplication(sys.argv);app.setApplicationName('Tape Room');app.setDesktopFileName('local.tape.Room')
    app.setStyle('Fusion');app.setStyleSheet(STYLE)
    try:
        e.ROOT.mkdir(exist_ok=True)
        lock=QLockFile(str(e.ROOT/'.tape-room.lock'))
        if not lock.tryLock(0):
            QMessageBox.information(None,'Tape Room','Приложение уже открыто или нет доступа к папке записей.');return
        window=Room();window.show()
        if '--smoke' in sys.argv:
            def check():
                window.grab().save(str(e.ROOT/'test.png'))
                window.close()
            QTimer.singleShot(3000,check)
        app.exec()
    except Exception:
        QMessageBox.critical(None,'Tape Room',traceback.format_exc())
        raise
if __name__=='__main__':main()
