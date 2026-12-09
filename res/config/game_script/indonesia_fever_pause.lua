-- Engine-thread only, not saved: pause once on the first tick after a map loads.
local pausedOnLoad = false

function data()
	return {
		update = function()
			if pausedOnLoad then return end
			pausedOnLoad = true
			game.interface.setGameSpeed(0)
		end,
	}
end
