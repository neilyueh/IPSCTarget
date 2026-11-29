#!/bin/sh
# 用官方 Godot 4.6.1 檢查修改後的腳本能否正確編譯（需先下載 Godot 4.6.1 到「應用程式」）
cd "$(dirname "$0")"
G="/Applications/Godot.app/Contents/MacOS/Godot"
[ -x "$G" ] || { echo "請先從 https://godotengine.org/download/archive/4.6.1-stable/ 下載 macOS 版 Godot 4.6.1 放到「應用程式」"; exit 1; }
python3 - <<'PY'
import struct
d=open('GODotTetris.arm64','rb').read(); sz=struct.unpack('<q',d[-12:-4])[0]; s=len(d)-12-sz
open('/tmp/ipsc_check.pck','wb').write(d[s:s+sz])
PY
mkdir -p /tmp/ipsc_check && cd /tmp/ipsc_check && "$G" --headless --main-pack /tmp/ipsc_check.pck --script "$OLDPWD/tools/check.gd" 2>&1 | grep -E "res://|ERROR|Parse"
