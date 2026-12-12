-- Truck station access: stock street_station/entrance_one_way cross-section so lanes meet the station
-- models, with the town_small_old surface and a raised 0.3 m sidewalk like the stock walkway.
function data()
return {
	laneConfig = {
		{ forward = true },
		{ forward = true },
		{ forward = true },
	},
	streetWidth = 3.0,
	sidewalkWidth = 3.0,
	sidewalkHeight = .3,
	yearFrom = 0,
	yearTo = 1945,
	aiLock = true,
	country = false,
	speed = 20,
	type = "station old one way town",
	name = _("Small one-way street"),
	desc = _("One-lane one-way street with a speed limit of %2%."),
	categories = { "one-way" },
	borderGroundTex = "street_border.lua",
	materials = {
		streetPaving = {
			name = "street/indonesia_fever/stone_road.mtl",
			size = { 3.0, 3.0 }
		},
		streetBorder = {
			name = "street/old_medium_border.mtl",
			size = {8,0.8}
		},
		streetLane = {
			name = "street/old_small_lane.mtl",
			size = { 12.0, 3.0 }
		},
		streetStripe = {

		},
		streetStripeMedian = {
		},
		streetTram = {
			name = "street/old_medium_tram_paving.mtl",
			size = { 2.0, 2.0 }
		},
		streetTramTrack = {
			name = "street/old_medium_tram_track.mtl",
			size = { 2.0, 2.0 }
		},
		streetBus = {
		},
		crossingLane = {
			name = "street/old_small_lane.mtl",
			size = { 12.0, 2.5 }
		},
		crossingBus = {
		},
		crossingTram = {
			name = "street/old_medium_tram_paving.mtl",
			size = { 2.0, 2.0 }
		},
		crossingTramTrack = {
			name = "street/old_medium_tram_track.mtl",
			size = { 2.0, 2.0 }
		},
		crossingCrosswalk = {
		},
		sidewalkPaving = {
			name = "street/old_medium_sidewalk.mtl",
			size = {5.0,5.0}
		},
		sidewalkLane = {

		},
		sidewalkBorderInner = {
			name = "street/old_medium_sidewalk_border_inner.mtl",
			size = { 8.0, 1.2 }
		},
		sidewalkBorderOuter = {
			name = "street/old_medium_sidewalk_border_outer.mtl",
			size = { 3.0, 0.6 }
		},
		sidewalkCurb = {
			name = "street/old_medium_sidewalk_curb.mtl",
			size = {8.0,.3}
		},
		sidewalkWall = {
			name = "street/old_medium_sidewalk_wall.mtl",
			size = {.3,.3}
		}
	},
	assets = {
		{
			name = "street/street_asset_mix/fireplug_eu_a.mdl",
			offset = 10.0,
			distance = 50.0,
			prob = 0.5,
			offsetOrth = 0.4,
			randRot = false,
			oneSideOnly = false,
			alignToElevation = true,
			avoidFaceEdges = false,
		},
		Lamp = {
			name = "street/street_light_eu_a.mdl",
			offset = 6.0,
			distance = 12.0,
			prob = 1.0,
			offsetOrth = 2.4,
			randRot = false,
			oneSideOnly = true,
			alignToElevation = false,
			avoidFaceEdges = false,
			placeOnBridge = true,
		},
		{
			name = "asset/tree_bed_old.mdl",
			offset = 15.0,
			distance = 30.0,
			prob = 1.0,
			offsetOrth = 2.09,
			randRot = false,
			oneSideOnly = false,
			alignToElevation = true,
			avoidFaceEdges = true,
		},
		{
			name = "tree/lombardy_poplar.mdl",
			offset = 15.0,
			distance = 30.0,
			prob = 1.0,
			offsetOrth = 2.0,
			randRot = true,
			oneSideOnly = false,
			alignToElevation = false,
			avoidFaceEdges = true,
		},
	},
	cost = 15,
}
end
