# countdown-live-wallpaper

Use any HTML page as your live wallpaper.

Edit or replace `index.html`. The X11 wallpaper reloads automatically within a few seconds of saving.

![Exam countdown example](home.png)

## Setup (LXQt on X11)

Set the desktop to white and keep icons in the left 278 px.
Run from this folder on Debian or Ubuntu.

```sh
sudo apt install python3-gi gir1.2-gtk-3.0 libwebkit2gtk-4.1-0
/usr/bin/python3 wallpaper.py
```

## Start at login (LXQt on X11)

Run once from this folder.

```sh
dir="${XDG_CONFIG_HOME:-$HOME/.config}/autostart"
mkdir -p "$dir"
cat > "$dir/countdown-live-wallpaper.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Countdown Live Wallpaper
Exec=/usr/bin/python3 "$PWD/wallpaper.py"
Terminal=false
EOF
```

**These setup and autostart instructions are only for LXQt on X11 with PCManFM-Qt.** They do not cover Wayland or other desktop environments.
