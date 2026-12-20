--!strict
-- the skill effect meshes from Blender, written from skill_fx.json by build_skillfx.py
-- size and centre are in studs, in game axes, for a scale of 1
export type Entry = { size: { number }, centre: { number } }

local FxMeshes: { [string]: Entry } = {
	fx_beast = { size = { 1.5375, 4.1034, 6.3963 }, centre = { -0.0002, 2.0894, 0.303 } },
	fx_bolt = { size = { 0.55, 1.8, 0.14 }, centre = { 0.005, 0.4, -0.0 } },
	fx_boulder = { size = { 1.8424, 1.5715, 1.9299 }, centre = { 0.0719, 0.0066, -0.0368 } },
	fx_claw = { size = { 1.8495, 2.4, 0.06 }, centre = { 0.0208, 0.0, -0.0 } },
	fx_crack = { size = { 1.9841, 0.04, 1.9925 }, centre = { -0.0143, 0.02, -0.006 } },
	fx_drop = { size = { 1.1223, 1.6, 1.1223 }, centre = { 0.0, 0.8, -0.0 } },
	fx_flame = { size = { 1.0035, 2.4, 1.0616 }, centre = { 0.0589, 1.2, -0.0131 } },
	fx_funnel = { size = { 1.8991, 3.0107, 1.8991 }, centre = { 0.0, 1.5053, -0.0 } },
	fx_gear = { size = { 1.5803, 0.22, 1.6 }, centre = { 0.0, 0.0, -0.0 } },
	fx_gust = { size = { 1.9549, 0.3907, 1.5916 }, centre = { 0.0, 0.1822, -0.0 } },
	fx_leaf = { size = { 0.446, 0.17, 1.2 }, centre = { 0.0, 0.065, -0.0 } },
	fx_note = { size = { 0.9475, 1.5074, 0.12 }, centre = { 0.151, 0.4963, -0.0 } },
	fx_ring = { size = { 2.0, 0.06, 2.0 }, centre = { 0.0, 0.0, -0.0 } },
	fx_rock_spike = { size = { 0.9212, 2.274, 1.0193 }, centre = { 0.0073, 1.063, 0.004 } },
	fx_rune_circle = { size = { 2.0599, 0.03, 2.0599 }, centre = { 0.0, 0.015, -0.0 } },
	fx_shard = { size = { 0.4137, 1.4, 0.3811 }, centre = { -0.0262, 0.7, -0.0063 } },
	fx_shield = { size = { 1.9449, 2.045, 2.045 }, centre = { 0.0, 0.0, -0.0 } },
	fx_slash = { size = { 1.9992, 0.07, 1.1736 }, centre = { 0.0, 0.0, -0.4132 } },
	fx_splash = { size = { 2.02, 1.2, 2.02 }, centre = { 0.0, 0.6, -0.0 } },
	fx_thorn = { size = { 0.64, 1.3463, 0.8618 }, centre = { 0.0, 0.6732, -0.1109 } },
	fx_tornado = { size = { 1.9972, 3.0962, 1.9972 }, centre = { 0.0, 1.5206, -0.0 } },
	fx_turret = { size = { 2.5659, 2.4236, 3.1965 }, centre = { -0.0, 1.1882, -0.7767 } },
	fx_turret_core = { size = { 0.7228, 1.45, 3.13 }, centre = { 0.0, 2.305, -0.885 } },
	fx_wave = { size = { 2.4, 1.5432, 1.5556 }, centre = { 0.0, 0.6163, 0.2607 } },
	-- v2 (art/fx_kit_v2.py, asset 111208382534326)
	fx2_afterimage = { size = { 1.17, 2.0369, 0.7465 }, centre = { 0.035, 0.9816, -0.1268 } },
	fx2_boulder = { size = { 1.6444, 1.56, 1.7301 }, centre = { 0.0269, 0.02, -0.0755 } },
	fx2_crack = { size = { 1.4933, 0.04, 1.7116 }, centre = { 0.0556, 0.0, 0.0761 } },
	fx2_crescent = { size = { 1.9997, 0.154, 1.1736 }, centre = { 0.0, 0.0, -0.4132 } },
	fx2_drop = { size = { 0.9305, 1.6, 0.9072 }, centre = { 0.0, 0.8, -0.0 } },
	fx2_flame = { size = { 1.0236, 2.4, 1.0844 }, centre = { 0.0227, 1.2, 0.0019 } },
	fx2_ring = { size = { 2.0, 0.06, 2.0 }, centre = { 0.0, 0.0, -0.0 } },
	fx2_rock_spike = { size = { 0.929, 2.299, 0.7251 }, centre = { 0.0178, 1.1205, -0.0007 } },
	fx2_rune_circle = { size = { 2.0, 0.03, 2.0 }, centre = { 0.0, 0.0, -0.0 } },
	fx2_shard = { size = { 0.38, 1.4, 0.3464 }, centre = { 0.01, 0.7, -0.0 } },
	fx2_shockring = { size = { 2.115, 0.47, 2.115 }, centre = { 0.0, 0.215, -0.0 } },
	fx2_splash = { size = { 2.0048, 1.2, 1.9211 }, centre = { 0.0024, 0.6, -0.0004 } },
	fx2_star4 = { size = { 2.0, 2.0, 0.4 }, centre = { 0.0, 0.0, -0.0 } },
	fx2_starburst = { size = { 2.0, 0.7, 2.0 }, centre = { 0.0, 0.02, -0.0 } },
	fx2_tornado = { size = { 1.9369, 3.18, 1.9887 }, centre = { -0.0039, 1.56, -0.0354 } },
}

return FxMeshes
