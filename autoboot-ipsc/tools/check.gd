extends SceneTree
# 用官方 Godot 4.6.1 載入修改後的腳本，確認能正確編譯。
func _init():
	for p in ["res://script/bootcamp.gd", "res://scene/main_menu/main_menu.gd"]:
		var s = load(p)
		print(p, "  載入=", s != null, "  可實體化=", s.can_instantiate() if s else false)
	quit()
