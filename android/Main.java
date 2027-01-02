package local.tape.room;
import android.app.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.database.Cursor;
import android.graphics.*;
import android.hardware.usb.*;
import android.media.*;
import android.net.Uri;
import android.os.*;
import android.provider.MediaStore;
import android.view.*;
import android.widget.*;
import com.serenegiant.usb.UVCCamera;
import java.util.Locale;
import java.util.Random;

public class Main extends Activity implements TextureView.SurfaceTextureListener {
 static final String USB="local.tape.room.GRANT", CAM=android.Manifest.permission.CAMERA, AUDIO=android.Manifest.permission.RECORD_AUDIO;
 static final Uri VIDEOS=MediaStore.Video.Media.EXTERNAL_CONTENT_URI;
 static final String FOLDER="Movies/TapeRoom/";
 UsbManager manager;
 UsbDeviceConnection conn;
 UVCCamera cam;
 TextureView screen;
 TextView status, info;
 ImageButton connect; Button record;
 Switch fx,sound;
 Surface preview, output;
 MediaRecorder recorder;
 ParcelFileDescriptor file;
 Uri saved;
 Bitmap frame=Bitmap.createBitmap(640,480,Bitmap.Config.ARGB_8888);
 RenderNode node=new RenderNode("VHS");
 Random random=new Random();
 Handler handler=new Handler(Looper.getMainLooper());
 long last, began;
 int mic;
 boolean visible;
 Paint line=new Paint();
 RenderEffect blur=RenderEffect.createBlurEffect(1.7f,.75f,Shader.TileMode.CLAMP);
 BroadcastReceiver receiver=new BroadcastReceiver(){
  public void onReceive(Context c,Intent i){
   UsbDevice d=i.getParcelableExtra(UsbManager.EXTRA_DEVICE,UsbDevice.class);
   if(!match(d))return;
   if(USB.equals(i.getAction())){
    if(manager.hasPermission(d))open(d);
    else message("Разрешите доступ к USB и нажмите на вилку");
   }else disconnect();
  }
 };
 boolean match(UsbDevice d){return d!=null&&d.getVendorId()==0x18ec&&d.getProductId()==0x5555;}
 UsbDevice find(){for(UsbDevice d:manager.getDeviceList().values())if(match(d))return d;return null;}
 int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
 static final int WHITE=0xfffafafa, GRAY=0xffb6b6ba, RED=0xffff4549, GOLD=0xffffd260;
 TextView timer,empty,normal,tape;
 ImageButton album;
 FrameLayout finder;
 boolean wasLive;
 final java.util.concurrent.ExecutorService thumbs=java.util.concurrent.Executors.newSingleThreadExecutor();
 android.graphics.drawable.GradientDrawable shape(int color,int radius){
  android.graphics.drawable.GradientDrawable d=new android.graphics.drawable.GradientDrawable();
  d.setColor(color);d.setCornerRadius(dp(radius));return d;
 }
 TextView title(String s,int size,int color){
  TextView t=new TextView(this);t.setText(s);t.setTextSize(size);t.setTextColor(color);
  t.setGravity(Gravity.CENTER);t.setTypeface(Typeface.create("sans-serif-medium",0));return t;
 }
 LinearLayout row(){
  LinearLayout l=new LinearLayout(this);l.setGravity(Gravity.CENTER);return l;
 }
 void gap(LinearLayout l,float weight){l.addView(new Space(this),new LinearLayout.LayoutParams(0,0,weight));}
 void bind(View v,String hint,View.OnClickListener fn){
  v.setContentDescription(hint);v.setTooltipText(hint);v.setOnClickListener(fn);
  v.setBackground(new android.graphics.drawable.RippleDrawable(android.content.res.ColorStateList.valueOf(0x44ffffff),null,shape(WHITE,48)));
 }
 class Glyph extends android.graphics.drawable.Drawable {
  final String kind;
  Glyph(String k){kind=k;}
  public void setAlpha(int a){}
  public void setColorFilter(ColorFilter f){}
  public int getOpacity(){return PixelFormat.TRANSLUCENT;}
  public int getIntrinsicWidth(){return dp(28);}
  public int getIntrinsicHeight(){return dp(28);}
  public void draw(Canvas c){
   Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);p.setColor(WHITE);p.setStrokeWidth(1.7f);p.setStrokeCap(Paint.Cap.ROUND);p.setStyle(Paint.Style.STROKE);
   Rect b=getBounds();c.save();c.translate(b.left,b.top);c.scale(b.width()/28f,b.height()/28f);
   switch(kind){
   case "audio":case "mute":
    c.drawRoundRect(10,3,18,17,4,4,p);c.drawArc(6,5,22,21,0,180,false,p);c.drawLine(14,21,14,25,p);c.drawLine(10,25,18,25,p);
    if(kind.equals("mute")){p.setColor(Color.BLACK);p.setStrokeWidth(5);c.drawLine(4,4,24,24,p);p.setColor(WHITE);p.setStrokeWidth(2);c.drawLine(4,4,24,24,p);}break;
   case "album":
    c.drawRoundRect(3,4,25,24,4,4,p);c.drawCircle(10,10,2,p);c.drawLine(4,21,10,15,p);c.drawLine(10,15,14,19,p);c.drawLine(14,19,20,13,p);c.drawLine(20,13,25,18,p);break;
   case "help":c.drawCircle(14,14,10,p);c.drawLine(14,13,14,19,p);c.drawPoint(14,9,p);break;
   case "usb":case "off":
    if(kind.equals("off"))p.setColor(GOLD);
    c.drawLine(10,4,10,10,p);c.drawLine(18,4,18,10,p);c.drawLine(6,10,22,10,p);c.drawLine(7,10,7,13,p);c.drawLine(21,10,21,13,p);c.drawArc(7,6,21,20,0,180,false,p);c.drawLine(14,20,14,25,p);break;
   }
   c.restore();
  }
 }
 ImageButton icon(String key,String hint,View.OnClickListener fn){
  ImageButton v=new ImageButton(this);v.setImageDrawable(new Glyph(key));v.setScaleType(ImageView.ScaleType.CENTER);v.setPadding(0,0,0,0);bind(v,hint,fn);return v;
 }
 void mode(boolean on){
  fx.setChecked(on);screen.setRenderEffect(on?blur:null);
  normal.setBackground(shape(on?0:0xff28282b,24));tape.setBackground(shape(on?0xff28282b:0,24));
  normal.setTextColor(on?WHITE:GOLD);tape.setTextColor(on?GOLD:WHITE);
  normal.setSelected(!on);tape.setSelected(on);
 }
 Quality quality;
 TextView qualityButton;

 void updateQuality(){
  qualityButton.setText(quality.label+"  ▾");
  String estimate=Quality.gb(quality.bytesFor(60,sound.isChecked()));
  qualityButton.setContentDescription("Сжатие видео. "+quality.label+", примерно "+estimate+" за час");
  qualityButton.setTooltipText("Примерно "+estimate+" за час");
 }

 void chooseQuality(){
  if(recorder!=null)return;
  boolean audio=sound.isChecked();
  AlertDialog dialog=new AlertDialog.Builder(this)
    .setTitle("Сжатие видео").setNegativeButton("Отмена",null).create();
  LinearLayout list=new LinearLayout(this);
  list.setOrientation(LinearLayout.VERTICAL);
  list.setPadding(dp(16),dp(8),dp(16),dp(4));
  long free=Environment.getExternalStorageDirectory().getUsableSpace();
  TextView summary=title((free>0?"Свободно "+Quality.gb(free)+"\n":"")+
    (audio?"MP4 со звуком":"MP4 без звука")+"  ·  640 × 480",14,GRAY);
  summary.setPadding(0,0,0,dp(12));
  list.addView(summary,-1,-2);
  for(Quality option:Quality.values()){
   boolean selected=quality==option;
   LinearLayout item=new LinearLayout(this);
   item.setOrientation(LinearLayout.VERTICAL);
   item.setPadding(dp(12),dp(12),dp(12),dp(12));
   item.setBackground(shape(selected?0xff353536:0xff222224,12));
   TextView name=title(option.label+"   ·   "+option.rate(),16,selected?GOLD:WHITE);
   TextView size=title("60 мин ≈ "+Quality.gb(option.bytesFor(60,audio))+
     "\n90 мин ≈ "+Quality.gb(option.bytesFor(90,audio)),14,0xffd1d1d6);
   name.setGravity(Gravity.START);size.setGravity(Gravity.START);
   size.setPadding(0,dp(4),0,0);
   item.addView(name);item.addView(size);
   item.setSelected(selected);
   item.setOnClickListener(v->{
    if(recorder==null){
     quality=option;
     getPreferences(MODE_PRIVATE).edit().putString("quality",quality.name()).apply();
     updateQuality();
     message(quality.label+"   ·   ≈ "+Quality.gb(quality.bytesFor(60,audio))+" за час");
    }
    dialog.dismiss();
   });
   LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);
   lp.bottomMargin=dp(8);list.addView(item,lp);
  }
  TextView note=title("Для VHS и движения лучше «Баланс» или «Высокое». Фактический размер может отличаться.",13,GRAY);
  list.addView(note,-1,-2);
  ScrollView scroll=new ScrollView(this);scroll.addView(list);
  dialog.setView(scroll);dialog.show();
 }
 void controls(boolean active){
  for(View v:new View[]{normal,tape,album,connect,audioButton,help,qualityButton}){
   v.setEnabled(!active);v.setAlpha(active?.38f:1f);
  }
  record.setContentDescription(active?"Остановить запись":"Начать запись");
  record.setTooltipText(record.getContentDescription());record.invalidate();
 }
 ImageButton audioButton,help;
 void message(String s){
  info.setText(s);info.setVisibility(View.VISIBLE);info.removeCallbacks(clearMessage);info.postDelayed(clearMessage,5500);
 }
 Runnable clearMessage=()->info.setVisibility(View.GONE);
 void thumb(Uri uri,ImageView view,int size){
  view.setTag(uri);
  thumbs.execute(()->{
   try{
    Bitmap b=getContentResolver().loadThumbnail(uri,new android.util.Size(size,size),null);
    handler.post(()->{if(!isDestroyed()&&uri.equals(view.getTag())){view.setImageBitmap(b);view.setScaleType(ImageView.ScaleType.CENTER_CROP);}});
   }catch(Exception ignored){}
  });
 }
 void latest(){
  album.setTag(null);album.setScaleType(ImageView.ScaleType.CENTER);album.setImageDrawable(new Glyph("album"));
  try(Cursor c=getContentResolver().query(VIDEOS,new String[]{"_id"},"relative_path=? AND is_pending=0",new String[]{FOLDER},"date_added DESC")){
   if(c!=null&&c.moveToFirst())thumb(ContentUris.withAppendedId(VIDEOS,c.getLong(0)),album,dp(60));
  }catch(Exception ignored){}
 }
 protected void onCreate(Bundle b){
  super.onCreate(b);
  manager=getSystemService(UsbManager.class);
  getWindow().setDecorFitsSystemWindows(false);
  LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);root.setGravity(Gravity.CENTER_HORIZONTAL);root.setBackgroundColor(Color.BLACK);
  setContentView(root);
  root.setOnApplyWindowInsetsListener((v,i)->{
   Insets a=i.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());
   v.setPadding(a.left,a.top,a.right,a.bottom);return i;
  });
  fx=new Switch(this);sound=new Switch(this);sound.setChecked(true);
  LinearLayout top=row();top.setPadding(dp(12),0,dp(12),0);root.addView(top,-1,dp(60));
  help=icon("help","О съёмке",v->new AlertDialog.Builder(this).setTitle("Tape Room").setMessage("Подключите Espada через OTG и нажмите на вилку. Включите на Sony режим CAMERA или PLAY/EDIT.\n\nНажмите на название качества под кадром, чтобы выбрать сжатие. Видео сохраняется в Movies/TapeRoom. В режиме VHS эффект сразу попадает в MP4.\n\nПри сворачивании приложения запись завершится.").setPositiveButton("Понятно",null).show());
  top.addView(help,dp(48),dp(48));gap(top,1);
  status=title("Espada",15,WHITE);top.addView(status);gap(top,1);
  audioButton=icon("audio","Выключить USB-звук",v->{
   boolean on=!sound.isChecked();sound.setChecked(on);updateQuality();audioButton.setImageDrawable(new Glyph(on?"audio":"mute"));
   String hint=on?"Выключить USB-звук":"Включить USB-звук";v.setContentDescription(hint);v.setTooltipText(hint);message(on?"Звук с USB":"Без звука");
  });top.addView(audioButton,dp(48),dp(48));
  gap(root,1);
  timer=title("00:00:00",18,WHITE);timer.setTypeface(Typeface.MONOSPACE);root.addView(timer,-1,dp(44));
  finder=new FrameLayout(this){
   protected void onMeasure(int w,int h){
    int width=Math.min(MeasureSpec.getSize(w),Math.max(dp(120),root.getHeight()-root.getPaddingTop()-root.getPaddingBottom()-dp(316))*4/3);
    if(root.getHeight()==0)width=MeasureSpec.getSize(w);
    super.onMeasure(MeasureSpec.makeMeasureSpec(width,MeasureSpec.EXACTLY),MeasureSpec.makeMeasureSpec(width*3/4,MeasureSpec.EXACTLY));
   }
  };
  root.addView(finder,-1,-2);finder.setBackgroundColor(0xff111113);
  screen=new TextureView(this);screen.setSurfaceTextureListener(this);finder.addView(screen,-1,-1);
  empty=title("Подключите Espada через OTG",16,GRAY);empty.setBackgroundColor(0xff111113);
  empty.setOnClickListener(v->{if(cam==null)request();});finder.addView(empty,-1,-1);
  info=title("",14,WHITE);info.setPadding(dp(16),dp(8),dp(16),dp(8));info.setBackgroundColor(0xd9000000);info.setVisibility(View.GONE);
  finder.addView(info,new FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM));
  LinearLayout meta=row();meta.setPadding(dp(16),0,dp(16),0);root.addView(meta,-1,dp(48));
  meta.addView(title("640 × 480  ·  MP4",14,GRAY));gap(meta,1);
  quality=Quality.restore(getPreferences(MODE_PRIVATE).getString("quality",""));
  qualityButton=title("",15,GOLD);
  qualityButton.setPadding(dp(12),0,dp(12),0);
  qualityButton.setOnClickListener(v->chooseQuality());
  meta.addView(qualityButton,-2,dp(48));updateQuality();
  gap(root,1);
  LinearLayout modes=row();root.addView(modes,-1,dp(56));
  normal=title("Видео",16,WHITE);tape=title("VHS",16,WHITE);
  for(TextView t:new TextView[]{normal,tape}){modes.addView(t,dp(96),dp(48));t.setOnClickListener(v->mode(v==tape));}
  mode(false);
  LinearLayout bottom=row();root.addView(bottom,-1,dp(108));
  album=icon("album","Галерея",v->gallery());
  album.setBackground(shape(0xff252527,28));album.setClipToOutline(true);
  gap(bottom,1);bottom.addView(album,dp(56),dp(56));gap(bottom,1);
  record=new Button(this){
   protected void onDraw(Canvas c){
    Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);p.setColor(isEnabled()?WHITE:0xff66666a);
    p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(dp(3));float x=getWidth()/2f,y=getHeight()/2f;
    c.drawCircle(x,y,dp(36),p);p.setStyle(Paint.Style.FILL);p.setColor(isEnabled()?RED:0xff813337);
    if(recorder==null)c.drawCircle(x,y,dp(isPressed()?27:30),p);
    else c.drawRoundRect(x-dp(14),y-dp(14),x+dp(14),y+dp(14),dp(4),dp(4),p);
   }
  };
  record.setStateListAnimator(null);record.setElevation(0);bind(record,"Начать запись",v->{if(recorder!=null)stop(true);else start();});record.setEnabled(false);
  bottom.addView(record,dp(88),dp(88));gap(bottom,1);
  connect=icon("usb","Подключить Espada",v->{if(cam!=null)disconnect();else request();});
  connect.setBackground(shape(0xff252527,28));bottom.addView(connect,dp(56),dp(56));gap(bottom,1);
  gap(root,.65f);
  IntentFilter filter=new IntentFilter(USB);filter.addAction(UsbManager.ACTION_USB_DEVICE_DETACHED);
  registerReceiver(receiver,filter,RECEIVER_NOT_EXPORTED);
  node.setPosition(0,0,640,480);
 }
 protected void onResume(){super.onResume();latest();visible=true;handler.post(tick);}
 protected void onPause(){visible=false;handler.removeCallbacks(tick);if(recorder!=null)stop(true);super.onPause();}
 protected void onStop(){disconnect();super.onStop();}
 protected void onDestroy(){thumbs.shutdownNow();unregisterReceiver(receiver);super.onDestroy();}
 void request(){
  UsbDevice d=find();
  if(d==null){message("Проверьте подключение OTG");return;}
  if(checkSelfPermission(CAM)!=PackageManager.PERMISSION_GRANTED){requestPermissions(new String[]{CAM},1);return;}
  if(manager.hasPermission(d))open(d);
  else manager.requestPermission(d,PendingIntent.getBroadcast(this,1,new Intent(USB).setPackage(getPackageName()),PendingIntent.FLAG_MUTABLE|PendingIntent.FLAG_UPDATE_CURRENT));
 }
 public void onRequestPermissionsResult(int code,String[] p,int[] grants){
  super.onRequestPermissionsResult(code,p,grants);
  if(grants.length>0&&grants[0]==PackageManager.PERMISSION_GRANTED){
   if(code==1)request();else message("Разрешение получено. Нажмите запись ещё раз.");
  }else message("Нет разрешения. Проверьте настройки приложения.");
 }
 void open(UsbDevice d){
  if(cam!=null||!screen.isAvailable())return;
  try{
   conn=manager.openDevice(d);
   if(conn==null)throw new Exception("USB занят");
   SurfaceTexture t=screen.getSurfaceTexture();t.setDefaultBufferSize(640,480);preview=new Surface(t);
   cam=new UVCCamera();cam.open(conn.getFileDescriptor(),preview);
   plug(true);screen.setKeepScreenOn(true);
  }catch(Exception|LinkageError ex){disconnect();message("UVC • "+ex.getMessage());}
 }
 void plug(boolean on){
  connect.setImageDrawable(new Glyph(on?"off":"usb"));connect.setContentDescription(on?"Отключить Espada":"Подключить Espada");connect.setTooltipText(connect.getContentDescription());
  if(!on){empty.setVisibility(View.VISIBLE);wasLive=false;}
 }
 void disconnect(){
  if(recorder!=null)stop(true);
  if(cam!=null){cam.close();cam=null;}
  if(preview!=null){preview.release();preview=null;}
  if(conn!=null){conn.close();conn=null;}
  last=0;record.setEnabled(false);plug(false);screen.setKeepScreenOn(false);
 }
 AudioDeviceInfo input(){
  AudioDeviceInfo found=null;
  for(AudioDeviceInfo d:getSystemService(AudioManager.class).getDevices(AudioManager.GET_DEVICES_INPUTS)){
   if(d.getType()==AudioDeviceInfo.TYPE_USB_DEVICE||d.getType()==AudioDeviceInfo.TYPE_USB_HEADSET){
    if(found!=null)return null;
    found=d;
   }
  }
  return found;
 }
 Runnable tick=new Runnable(){public void run(){
  long now=SystemClock.elapsedRealtime();
  boolean live=cam!=null&&last>0&&now-last<1800;
  if(cam!=null&&find()==null){disconnect();live=false;}
  if(recorder!=null){
   AudioDeviceInfo route=mic==0?null:recorder.getRoutedDevice();
   if(mic!=0&&(route==null||route.getId()!=mic)){stop(true);message("Потерян USB-звук. Проверьте последний файл.");}
   else if(!live)stop(true);
  }
  live=cam!=null&&last>0&&now-last<1800;
  boolean attached=cam!=null||find()!=null;
  status.setText(live?"Espada":cam!=null?"Ожидание видео":attached?"Espada обнаружена":"Нет подключения");
  if(!live)empty.setText(cam!=null?"Ждём сигнал…":attached?"Подключить Espada":"Подключите Espada через OTG");
  if(live!=wasLive){empty.setVisibility(live?View.GONE:View.VISIBLE);wasLive=live;}
  long elapsed=recorder==null?0:(now-began)/1000;
  timer.setTextColor(recorder==null?WHITE:RED);
  timer.setText(String.format(Locale.ROOT,"%02d:%02d:%02d",elapsed/3600,elapsed/60%60,elapsed%60));
  record.setEnabled(recorder!=null||live);
  if(visible)handler.postDelayed(this,450);
 }};
 void start(){
  if(cam==null||recorder!=null||find()==null)return;
  boolean audio=sound.isChecked();
  if(audio&&checkSelfPermission(AUDIO)!=PackageManager.PERMISSION_GRANTED){requestPermissions(new String[]{AUDIO},2);return;}
  AudioDeviceInfo device=audio?input():null;
  if(audio&&device==null){message("Нужен один вход USB. Можно отключить звук.");return;}
  try{
   MediaRecorder r=recorder=new MediaRecorder(this);
   if(audio)r.setAudioSource(MediaRecorder.AudioSource.DEFAULT);
   r.setVideoSource(MediaRecorder.VideoSource.SURFACE);r.setOutputFormat(MediaRecorder.OutputFormat.MPEG_4);
   r.setVideoSize(640,480);r.setVideoFrameRate(25);r.setVideoEncodingBitRate(quality.videoRate);
   r.setVideoEncoder(MediaRecorder.VideoEncoder.H264);
   if(audio){r.setAudioEncoder(MediaRecorder.AudioEncoder.AAC);r.setAudioChannels(1);r.setAudioSamplingRate(48000);r.setAudioEncodingBitRate(Quality.AUDIO_RATE);}
   ContentValues v=new ContentValues();
   v.put("_display_name","Tape-"+System.currentTimeMillis()+".mp4");v.put("mime_type","video/mp4");v.put("relative_path",FOLDER);v.put("is_pending",1);
   saved=getContentResolver().insert(VIDEOS,v);file=getContentResolver().openFileDescriptor(saved,"rw");
   r.setOutputFile(file.getFileDescriptor());r.prepare();output=r.getSurface();
   mic=audio?device.getId():0;
   if(audio&&!r.setPreferredDevice(device))throw new Exception("USB-аудио недоступно");
   r.setOnErrorListener((m,w,x)->{if(recorder==m){stop(true);message("Ошибка записи "+w);}});
   r.start();began=SystemClock.elapsedRealtime();
   if(audio&&(r.getRoutedDevice()==null||r.getRoutedDevice().getId()!=mic))throw new Exception("Android не подтвердил USB-звук");
   controls(true);fx.setEnabled(false);sound.setEnabled(false);
   message(audio?"Запись с USB-звуком":"Запись без звука");
  }catch(Exception e){stop(false);message("Ошибка • "+e.getMessage());}
 }
 void stop(boolean keep){
  MediaRecorder r=recorder;recorder=null;if(r==null)return;
  try{r.stop();}catch(Exception e){keep=false;}
  r.release();if(output!=null)output.release();output=null;
  try{
   if(file!=null)file.close();
   if(saved!=null){
    if(keep){ContentValues v=new ContentValues();v.put("is_pending",0);getContentResolver().update(saved,v,null,null);}
    else getContentResolver().delete(saved,null,null);
   }
  }catch(Exception e){keep=false;}
  saved=null;file=null;controls(false);if(keep)latest();fx.setEnabled(true);sound.setEnabled(true);
  message(keep?"Сохранено в Movies/TapeRoom":"Не удалось сохранить запись");
 }
 public void onSurfaceTextureUpdated(SurfaceTexture t){
  last=SystemClock.elapsedRealtime();if(recorder==null)return;
  try{
   if(screen.getBitmap(frame)==null)return;
   boolean effect=fx.isChecked();
   node.setRenderEffect(effect?blur:null);
   Canvas c=node.beginRecording();
   c.drawBitmap(frame,0,0,null);
   if(effect){
    line.setAlpha(25);c.drawBitmap(frame,4,0,line);
    for(int y=0;y<480;y+=3){
     line.setColor(random.nextBoolean()?0x09ffffff:0x09000000);c.drawLine(0,y,640,y,line);
    }
    line.setColor(0x33ffffff);c.drawLine(0,474,640,474,line);
   }
   node.endRecording();
   Canvas target=output.lockHardwareCanvas();
   try{target.drawRenderNode(node);}finally{output.unlockCanvasAndPost(target);}
  }catch(Exception e){stop(true);message("Сбой видеопотока • "+e.getMessage());}
 }
 public void onSurfaceTextureAvailable(SurfaceTexture t,int w,int h){}
 public void onSurfaceTextureSizeChanged(SurfaceTexture t,int w,int h){}
 public boolean onSurfaceTextureDestroyed(SurfaceTexture t){disconnect();return true;}
 void gallery(){
  java.util.ArrayList<Uri> urls=new java.util.ArrayList<>();
  java.util.ArrayList<String> labels=new java.util.ArrayList<>();
  try(Cursor c=getContentResolver().query(VIDEOS,new String[]{"_id","date_added","duration"},"relative_path=? AND is_pending=0",new String[]{FOLDER},"date_added DESC")){
   while(c!=null&&c.moveToNext()){
    labels.add(new java.text.SimpleDateFormat("d MMMM yyyy, HH:mm",new Locale("ru")).format(new java.util.Date(c.getLong(1)*1000))+"\n"+android.text.format.DateUtils.formatElapsedTime(c.getLong(2)/1000));
    urls.add(ContentUris.withAppendedId(VIDEOS,c.getLong(0)));
   }
  }
  android.app.Dialog d=new android.app.Dialog(this,android.R.style.Theme_Material_NoActionBar);
  LinearLayout wrap=new LinearLayout(this);wrap.setBackgroundColor(Color.BLACK);wrap.setOrientation(LinearLayout.VERTICAL);
  wrap.setOnApplyWindowInsetsListener((v,i)->{Insets a=i.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());v.setPadding(a.left+dp(16),a.top,a.right+dp(16),a.bottom);return i;});
  LinearLayout bar=row();wrap.addView(bar,-1,dp(64));bar.addView(title("Галерея",22,WHITE));gap(bar,1);
  TextView close=title("Готово",16,GOLD);close.setOnClickListener(v->d.dismiss());bar.addView(close,dp(80),dp(48));
  if(urls.isEmpty())wrap.addView(title("Здесь появятся ваши записи",16,GRAY),-1,-1);
  else{
   ListView list=new ListView(this);wrap.addView(list,-1,-1);list.setDividerHeight(0);
   list.setAdapter(new BaseAdapter(){
    public int getCount(){return urls.size();}
    public Uri getItem(int i){return urls.get(i);}
    public long getItemId(int i){return i;}
    public View getView(int i,View recycled,ViewGroup parent){
     LinearLayout item=recycled==null?row():(LinearLayout)recycled;
     if(recycled==null){
      item.setPadding(0,dp(8),0,dp(8));ImageView pic=new ImageView(Main.this);
      pic.setBackground(shape(0xff202022,8));pic.setClipToOutline(true);item.addView(pic,dp(104),dp(78));
      TextView caption=title("",16,WHITE);caption.setPadding(dp(16),0,0,0);caption.setGravity(Gravity.START|Gravity.CENTER_VERTICAL);caption.setLineSpacing(dp(4),1);item.addView(caption,new LinearLayout.LayoutParams(0,-2,1));
     }
     ImageView pic=(ImageView)item.getChildAt(0);pic.setImageDrawable(null);thumb(getItem(i),pic,dp(104));
     ((TextView)item.getChildAt(1)).setText(labels.get(i));return item;
    }
   });
   list.setOnItemClickListener((p,v,n,id)->{
    try{startActivity(new Intent(Intent.ACTION_VIEW).setDataAndType(urls.get(n),"video/mp4").addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION));}
    catch(ActivityNotFoundException e){Toast.makeText(this,"Нет видеоплеера",Toast.LENGTH_SHORT).show();}
   });
  }
  d.setContentView(wrap);d.show();
 }
}
