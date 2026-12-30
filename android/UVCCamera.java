package com.serenegiant.usb;
import android.view.Surface;
// JNI signatures from UVCAndroid 1.0.9, Apache 2.0. Use the permission-granted FD only.
public class UVCCamera {
 static {
  for(String name:new String[]{"jpeg-turbo212","usb1.0","uvc","UVCCamera"})System.loadLibrary(name);
 }
 protected long mNativePtr;
 public void open(int fd, Surface s) {
  mNativePtr=nativeCreate();
  if(mNativePtr==0 || nativeConnect(mNativePtr,fd,0)!=0)throw new IllegalStateException("Нет доступа к UVC");
  if(nativeSetPreviewSize(mNativePtr,640,480,7,30)!=0)throw new IllegalStateException("Нет MJPEG 640×480");
  if(nativeSetPreviewDisplay(mNativePtr,s)!=0 || nativeStartPreview(mNativePtr)!=0)throw new IllegalStateException("Ошибка запуска UVC");
 }
 public void close(){
  long id=mNativePtr;
  if(id!=0){nativeStopPreview(id);nativeRelease(id);nativeDestroy(id);mNativePtr=0;}
 }
    private native long nativeCreate();
    private native void nativeDestroy(final long id_camera);
    private native int nativeConnect(long id_camera, int fileDescriptor, int quirks);
    private native int nativeRelease(final long id_camera);
    private native long nativeGetControl(final long id_camera);
    private native int nativeSetStatusCallback(final long id_camera, final IStatusCallback callback);
    private native int nativeSetButtonCallback(final long id_camera, final IButtonCallback callback);
    private native int nativeSetPreviewSize(final long id_camera, final int width, final int height, final int frameType, final int fps);
    private native String nativeGetSupportedFormats(final long id_camera);
    private native int nativeStartPreview(final long id_camera);
    private native int nativeStopPreview(final long id_camera);
    private native int nativeSetPreviewDisplay(final long id_camera, final Surface surface);
    private native int nativeSetFrameCallback(final long id_camera, final IFrameCallback callback, final int pixelFormat);
    private native int nativeSetCaptureDisplay(final long id_camera, final Surface surface);
}
