local tu = require "texutil"

-- Engine-drawn building/station connection border: every texel is index 0, which
-- no material maps to, so nothing is painted and the terrain shows through.
function data()
return {
	texture = tu.makeTextureLinearNearest("res/textures/terrain/material/indonesia_fever_transparent.tga", true, false, false),
	texSize = { 1.0, 1.0 },
	priority = 0,
	materialIndexMap = {
		[255] = "shared/asphalt_01.lua",
	},
}
end
