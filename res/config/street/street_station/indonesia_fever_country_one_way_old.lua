-- Truck station access: stock street_station/entrance_one_way cross-section so lanes meet the station
-- models, with the kerbless country_small_old surface.
function data()
return {
	laneConfig = {
		{ forward = true },
		{ forward = true },
		{ forward = true },
	},
	streetWidth = 3.0,
	sidewalkWidth = 3.0,
	sidewalkHeight = .0,
	yearFrom = 0,
	yearTo = 1945,
	aiLock = true,
	country = true,
	speed = 20,
	type = "station old one way country",
	name = _("Small one-way country road"),
	desc = _("One-lane one-way country road with a speed limit of %2%."),
	categories = { "one-way" },
	materials = {
		streetPaving = {
			name = "street/indonesia_fever/dirt_road.mtl",
			size = { 8.0, 8.0 }
		},
		streetBorder = {
			name = "",
			size = { 16.0, 2.0 }
		},
		streetLane = {
			name = "street/country_old_small_lane.mtl",
			size = { 8.0, 4.0 }
		},
		streetStripe = {

		},
		streetStripeMedian = {
			name = "",
			size = { 16.0, 2.0 }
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
			name = "",
		},
		crossingLane = {
			name = "street/country_old_small_lane.mtl",
			size = { 8.0, 4.0 }
		},
		crossingBus = {
			name = "",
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
			name = "",
		},
		sidewalkLane = {
		},
		sidewalkBorderInner = {
			name = "",
			size = { 16.0, 3.0 }
		},
		sidewalkBorderOuter = {
			name = "street/country_old_small_sidewalk_border_outer.mtl",
			size = { 8.0, 4.0 }
		},
		sidewalkCurb = {
		},
		sidewalkWall = {
		},
	},
	borderGroundTex = "street_border.lua",
	sidewalkFillGroundTex = "country_sidewalk.lua",
	cost = 12.5,
}
end
