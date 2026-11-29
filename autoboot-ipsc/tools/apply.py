# 從原廠 .gdc（ex/ 底下，用 ext.py 解出）產生修改版腳本到 patched/
import sys;sys.path.insert(0,'.')
from gdcpatch import G,TI
L=lambda n:1+4*n   # column of indent level n (tabs)

# ---- bootcamp（練習畫面）----
g=G('ex/script/bootcamp.gdc')
# 1) 練習畫面從 IPSC 紙靶（index 1）開始
fn=g.find_line("func _start_drill_immediately")
at=[s for s in sorted(g.LM) if s>fn and g.render(s,s+3)=="current_target_index = 0"][0]
assert g.cs[g.toks[at+2][1]]==0
g.toks[at+2][1]=g.const(1)
# 2) 最上方狀態列、Wi-Fi 圖示左邊顯示靶機 IP（圖示在 x 604–704、y 12–60）
at=g.find_line("start_bootcamp_drill ( )")
assert g.CM[at]==L(1)
g.insert_before(at,[(L(1),"_setup_ip_label()")])
g.append([
 (L(0),"var _ip_label: Label = null"),
 (L(0),"func _setup_ip_label():"),
 (L(1),"var holder = get_node_or_null('CanvasLayerStats/Control')"),
 (L(1),"if not holder:"),
 (L(2),"return"),
 (L(1),"_ip_label = Label.new()"),
 (L(1),"_ip_label.name = 'IpLabel'"),
 (L(1),"_ip_label.mouse_filter = Control.MOUSE_FILTER_IGNORE"),
 (L(1),"_ip_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT"),
 (L(1),"_ip_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER"),
 (L(1),"_ip_label.add_theme_font_size_override('font_size', 28)"),
 (L(1),"_ip_label.modulate = Color(1.0, 1.0, 1.0, 0.85)"),
 (L(1),"_ip_label.position = Vector2(190, 12)"),
 (L(1),"_ip_label.size = Vector2(400, 46)"),
 (L(1),"holder.add_child(_ip_label)"),
 (L(1),"var gd = get_node_or_null('/root/GlobalData')"),
 (L(1),"if gd:"),
 (L(2),"gd.netlink_status_loaded.connect(_update_ip_label)"),
 (L(1),"_update_ip_label()"),
 (L(0),"func _update_ip_label():"),
 (L(1),"if not _ip_label or not is_instance_valid(_ip_label):"),
 (L(2),"return"),
 (L(1),"var ip = ''"),
 (L(1),"var gd = get_node_or_null('/root/GlobalData')"),
 (L(1),"if gd and typeof(gd.netlink_status) == TYPE_DICTIONARY:"),
 (L(2),"ip = str(gd.netlink_status.get('wifi_ip', ''))"),
 (L(1),"_ip_label.text = 'IP: ' + ip if ip != '' and ip != '0.0.0.0' and ip != '<null>' else 'IP: --'"),
])
g.save('patched/bootcamp.gdc')

# ---- main_menu：開機後第一次進主選單自動按「靶」----
m=G('ex/scene/main_menu/main_menu.gdc')
at=m.find_line("if global_data and global_data . return_source != ''")
m.insert_before(at,[
 (L(1),"if global_data and global_data.return_source == '' and not global_data.ota_mode and not global_data.has_meta('auto_ipsc_done'):"),
 (L(2),"global_data.set_meta('auto_ipsc_done', true)"),
 (L(2),"call_deferred('_on_bootcamp_pressed')"),
])
m.save('patched/main_menu.gdc')
print('ok')
