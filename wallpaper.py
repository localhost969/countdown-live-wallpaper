#!/usr/bin/python3
import ctypes as c
import fcntl
import os
import pathlib
import gi

os.environ["GDK_BACKEND"]="x11"
gi.require_version('Gtk','3.0')
from gi.repository import Gtk,Gdk,GLib
base=pathlib.Path(__file__).resolve().parent
runtime=pathlib.Path(GLib.get_user_runtime_dir())/'exam-wallpaper'
runtime.mkdir(mode=0o700,exist_ok=True)
lock=open(runtime/'lock','w')
fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
lxqt="LXQt" in os.environ.get("XDG_CURRENT_DESKTOP","").split(":")
gap=int(os.environ.get("ICON_WIDTH",278 if lxqt else 0))
w=Gtk.Window(type=Gtk.WindowType.POPUP if lxqt else Gtk.WindowType.TOPLEVEL)
if not lxqt:
    w.set_type_hint(Gdk.WindowTypeHint.DESKTOP)
    w.set_keep_below(True)
    w.stick()
w.set_title('Exam Wallpaper')
w.set_type_hint(Gdk.WindowTypeHint.DESKTOP)
w.set_decorated(False)
w.set_accept_focus(False)
w.stick()
w.set_skip_taskbar_hint(True)
w.set_skip_pager_hint(True)


def resize(*args):
    d=w.get_screen().get_display()
    monitor=d.get_primary_monitor() or d.get_monitor(0)
    if not monitor: return
    a=monitor.get_workarea()
    w.move(a.x+gap,a.y)
    w.resize(a.width-gap,a.height)
resize()
w.get_screen().connect('monitors-changed',resize)
lib=c.CDLL('libwebkit2gtk-4.1.so.0')
lib.webkit_web_view_new.restype=c.c_void_p
v=c.c_void_p(lib.webkit_web_view_new())
lib.gtk_container_add(c.c_void_p(hash(w)),v)
view=w.get_child()
view.connect("context-menu",lambda *args: True)
view.connect("button-press-event",lambda widget,event: True)
view.connect("button-release-event",lambda widget,event: True)
view.set_can_focus(False)
src=base/'index.html'
stamp=None


def refresh():
    global stamp
    if src.exists() and src.stat().st_mtime_ns!=stamp:
        stamp=src.stat().st_mtime_ns
        lib.webkit_web_view_load_uri(v,src.as_uri().encode())
    return True
refresh()
GLib.timeout_add_seconds(3,refresh)
from gi.repository import GdkX11
x=c.CDLL("libX11.so.6")
display=Gdk.Display.get_default()
connection=c.c_void_p(hash(display.get_xdisplay()))


def attach():
    for win in w.get_screen().get_window_stack() or []:
        name=c.c_char_p()
        if x.XFetchName(connection,win.get_xid(),c.byref(name)):
            desktop=name.value==b'pcmanfm-desktop0'
            x.XFree(name)
            if desktop:
                resize()
                w.realize()
                x.XReparentWindow(connection,w.get_window().get_xid(),win.get_xid(),gap,0)
                display.sync()
                w.show_all()
                return False
    return True
w.get_screen().connect("size-changed",resize)


def settle():
    resize()
    return False
for delay in (2,5,10): GLib.timeout_add_seconds(delay,settle)
if lxqt:
    if attach(): GLib.timeout_add(500,attach)
else:
    w.show_all()
w.connect('destroy',Gtk.main_quit)
Gtk.main()
