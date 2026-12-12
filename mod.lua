local callbacks = require "indonesia_fever_callbacks"

local callbacksInstalled = false

function data()
	return {
		info = {
			minorVersion = 1,
			severityAdd = "WARNING",
			severityRemove = "CRITICAL",
			name = _("mod_name"),
			description = _("mod_desc"),
			authors = {
				{
					name = "tomylana93",
					role = "CREATOR",
					text = "Indonesia Fever project",
				},
				{
					name = "Yeol the Clumsy",
					role = "CO-CREATOR",
					text = "Original Senseless Industries 2.21a industry system",
					tfnetId = "37578",
				},
				{
					name = "Klorid",
					role = "CO-CREATOR",
					text = "Cargo models and textures",
				},
				{
					name = "jay_",
					role = "CO-CREATOR",
					text = "Cargo models and textures",
				},
				{
					name = "Flaconia",
					role = "CO-CREATOR",
					text = "Better draft horses (Workshop 3663347620, CC BY-NC 4.0)",
					tfnetId = 71150,
					steamProfile = "76561198120836613",
				},
				{
					name = "CreativeMachine",
					role = "CO-CREATOR",
					text = "Horse Rig base model (CC BY 4.0)",
				},
			},
			tags = { "script mod", "indonesia", "industry" },
			params = {
				{
					key = "historical_tram_electrification",
					name = _("param_historical_tram"),
					tooltip = _("tooltip_historical_tram"),
					values = { _("param_val_default_tram"), _("param_val_historical_tram") },
					defaultIndex = 1,
				},
				{
					key = "historical_track_electrification",
					name = _("param_historical_track"),
					tooltip = _("tooltip_historical_track"),
					values = { _("param_val_default_track"), _("param_val_historical_track") },
					defaultIndex = 1,
				},
				{
					key = "historical_bus_line",
					name = _("param_historical_bus"),
					tooltip = _("tooltip_historical_bus"),
					values = { _("param_val_default_bus"), _("param_val_historical_bus") },
					defaultIndex = 1,
				},
				{
					key = "vehicle_set",
					name = _("param_vehicle_set"),
					tooltip = _("tooltip_vehicle_set"),
					values = { _("param_val_default"), _("param_val_historical") },
					defaultIndex = 1,
				},
				{
					key = "spawn_animals",
					name = _("param_spawn_animals"),
					tooltip = _("tooltip_spawn_animals"),
					values = { _("On"), _("Off") },
					defaultIndex = 0,
				},
				{
					key = "townspawning",
					name = _("TOWN_SPAWNING"),
					tooltip = _("TOWN_SPAWNING_TOOLTIP"),
					values = { _("No"), _("Yes") },
					defaultIndex = 0,
				},
				{
					key = "town_street_layout",
					name = _("param_town_street_layout"),
					tooltip = _("tooltip_town_street_layout"),
					values = { _("param_val_street_grid"), _("param_val_street_irregular"), _("param_val_street_organic") },
					defaultIndex = 0,
				},
				{
					key = "auto_station_name",
					name = _("param_auto_station_name"),
					tooltip = _("tooltip_auto_station_name"),
					values = { _("On"), _("Off") },
					defaultIndex = 0,
				},
				{
					key = "auto_line_name",
					name = _("param_auto_line_name"),
					tooltip = _("tooltip_auto_line_name"),
					values = { _("On"), _("Off") },
					defaultIndex = 0,
				},
				{
					key = "auto_vehicle_name",
					name = _("param_auto_vehicle_name"),
					tooltip = _("tooltip_auto_vehicle_name"),
					values = { _("On"), _("Off") },
					defaultIndex = 0,
				},
				{
					key = "auto_name_existing",
					name = _("param_auto_name_existing"),
					tooltip = _("tooltip_auto_name_existing"),
					values = { _("No"), _("Yes") },
					defaultIndex = 0,
				},
			},
			visible = true,
		},
		options = {
			nameList = { { "indonesia", _("indonesia") } },
		},
		runFn = function(settings, modParams)
			game.config.earnAchievementsWithMods = true
			game.config.industryButton = true

			-- Ported Better draft horses: keep each overridden vehicle in its own set.
			require("indonesia_fever_draft_horses").install(settings)

			-- Keep the stock truck unload stop out of the game.
			require("indonesia_fever_station_filter").install()

			local params = modParams and modParams[getCurrentModId()]

			if params then
				if params.historical_tram_electrification == 1 then
					game.config.tramCatenaryYearFrom = 1899
				end
				if params.historical_track_electrification == 1 then
					game.config.trackCatenaryYearFrom = 1925
				end
				if params.historical_bus_line == 1 then
					game.config.busLaneYearFrom = 2004
				end

				-- The engine rejects a global populationDensityMultiplier of 0 when a
				-- map loads, so "Off" zeroes each animal model's own density instead.
				if params.spawn_animals == 1 then
					addModifier("loadModel", callbacks.animalCallback)
				end

				-- Load vehicle filter script if Indonesian (Historical) is selected
				if params.vehicle_set == 1 then
					require("indonesia_fever_vehicle_filter").install({
						modId = getCurrentModId(),
						tramElectric = game.config.tramCatenaryYearFrom,
						railElectric = game.config.trackCatenaryYearFrom,
					})
					require("indonesia_fever_timeline").install(getCurrentModId())
				end

				game.config._IndonesiaFever_TownSpawning = params.townspawning or 0

				-- Automatic names (res/config/game_script/indonesia_fever_naming.lua): index 0 = On.
				game.config._IndonesiaFever_AutoStationName = (params.auto_station_name or 0) == 0
				game.config._IndonesiaFever_AutoLineName = (params.auto_line_name or 0) == 0
				game.config._IndonesiaFever_AutoVehicleName = (params.auto_vehicle_name or 0) == 0
				game.config._IndonesiaFever_AutoNameExisting = params.auto_name_existing == 1

				-- Randomize town major street directions (degrees) instead of the stock
				-- 0, which always lays out a straight grid. Index 0 keeps the stock value.
				local streetAngle = ({ [1] = 10.0, [2] = 25.0 })[params.town_street_layout]
				if streetAngle then
					game.config.townMajorStreetAngleRange = streetAngle
					game.config.townInitialMajorStreetAngleRange = streetAngle
				end
			else
				game.config._IndonesiaFever_TownSpawning = 0
				game.config._IndonesiaFever_AutoStationName = true
				game.config._IndonesiaFever_AutoLineName = true
				game.config._IndonesiaFever_AutoVehicleName = true
				game.config._IndonesiaFever_AutoNameExisting = false
			end

			if not callbacksInstalled then
				if callbacks.constructionCallback and callbacks.vehicleCallback and callbacks.moduleCallback then
					addModifier("loadModel", callbacks.vehicleCallback)
					addModifier("loadModel", callbacks.busStopCallback)
					addModifier("loadConstruction", callbacks.constructionCallback)
					addModifier("loadModule", callbacks.moduleCallback)
					callbacksInstalled = true
				else
					print("Indonesia Fever ERROR: callbacks are not reachable")
				end
			end
		end,
		postRunFn = function(settings, modParams)
			-- Disable the town cargo mechanism when the "Town Tuning" mod is present.
			game.config._IndonesiaFever_TownTuning = nil
			for key1, value1 in pairs(modParams or {}) do
				if type(value1) == "table" then
					for key2, value2 in pairs(value1) do
						if key2 == "fasterTownDevelopInterval" then
							game.config._IndonesiaFever_TownTuning = 1
							print("Indonesia Fever: Town Tuning mod found, town cargo mechanism disabled")
						end
					end
				end
			end
		end,
	}
end
