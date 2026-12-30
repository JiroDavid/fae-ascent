--!strict
-- what the Red Cradle's pod drops: the body of the silk grub, grown red
local rig = table.clone(require("./silk_grub")) :: any
rig.scale = 1.3
rig.tint = { 215, 72, 78 }
return rig
