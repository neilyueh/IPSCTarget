import sys;sys.path.insert(0,'.')
from gdcpatch import G,TI
# 1) bootcamp: start on ipsc_mini (index 1)
g=G('ex/script/bootcamp.gdc')
fn=g.find_line("func _start_drill_immediately")
i=g.find_line.__func__  # noqa
starts=sorted(g.LM)
at=[s for s in starts if s>fn and g.render(s,s+3)=="current_target_index = 0"][0]
assert g.toks[at+2][0]==TI['LITERAL'] and g.cs[g.toks[at+2][1]]==0
g.toks[at+2][1]=g.const(1)
g.save('patched/bootcamp.gdc')
# 2) main_menu: first time after boot, press Targets automatically
m=G('ex/scene/main_menu/main_menu.gdc')
at=m.find_line("if global_data and global_data . return_source != ''")
col=m.CM[at]
inner=[s for s in sorted(m.LM) if s>at][0]; icol=m.CM[inner]
assert icol>col
m.insert_before(at,[
 (col,"if global_data and global_data.return_source == '' and not global_data.ota_mode and not global_data.has_meta('auto_ipsc_done'):"),
 (icol,"global_data.set_meta('auto_ipsc_done', True)"),
 (icol,"call_deferred('_on_bootcamp_pressed')"),
])
m.save('patched/main_menu.gdc')
