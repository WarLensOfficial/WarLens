# Position the Sun or Moon in a shot

Use this workflow when the player specifies a heading toward the Sun or Moon, rim light from a named direction, or a celestial body in the frame. Start with the map and weather already chosen for the shot.

## Set the sky inputs

Check the installed CDK mission schema. The current schema places a `stars` group inside `mission_settings.mission` and exposes `latitude`, `longitude`, `year`, `month`, `day`, and `localTime`. Use signed degrees with north and east positive. Express `localTime` in decimal hours, for example `8.1` for 08:06. Choose the supported `environment` preset that matches the brief, such as `Dawn`, `Dusk`, or `Night`. Older templates can also contain `mission_settings.stars.time`. When cloning one with an explicit sky time, check the legacy value for conflicts. Verify which settings the game applies for the chosen level and preset. [Official mission BLK example](https://wiki.warthunder.com/cdk/1025-enabling-aurora-borealis) · [Legacy time fields](https://wiki.warthunder.com/cdk/226-mission-creation-route-flying)

## Calculate a direction in world coordinates

1. Convert game local mean solar time to UTC-like hours as `localTime - longitude / 15`. Carry any midnight rollover into the date. Use that instant for the Julian day and calculate local sidereal time at the chosen longitude. [Dagor skies sample](https://github.com/GaijinEntertainment/DagorEngine/blob/main/samples/skiesSample/prog/test_app.cpp)
2. Evaluate Dagor's `get_sun` or `get_moon` at that Julian day. Both supply right ascension and declination for the sky calculation. Use the body's coordinates at the requested instant. Moon position changes with date and phase, so calculate it independently when planning a Moon shot. [Dagor astronomical functions](https://github.com/GaijinEntertainment/DagorEngine/blob/main/prog/gameLibs/publicInclude/astronomy/astronomy.h)
3. Use `radec_2_xyz` in the same argument order as `DaSkies::setAstronomicalSunMoon` to obtain the direction from the scene toward the body. With no initial sky azimuth rotation, the result uses `+X` east, `+Y` up, and `+Z` north. The legacy `calculate_sun_dir` and `calculate_moon_dir` helpers use a different axis order and negation. Use the sky renderer's convention for framing. The renderer can rotate the result about world Y with an initial sky azimuth. Account for a confirmed offset or record the zero-offset assumption as unverified for that map. [Dagor sky renderer](https://github.com/GaijinEntertainment/DagorEngine/blob/main/prog/gameLibs/daSkies2/daSkiesAstronomy.cpp)

For an independent check, convert latitude `lat`, declination `dec`, and hour angle `H` to radians. Compute `H = LST - RA` using common angular units. If both are in hours, multiply the difference by 15° per hour before converting to radians.

```text
east  = -cos(dec) * sin(H)
up    =  sin(dec) * sin(lat) + cos(dec) * cos(lat) * cos(H)
north =  sin(dec) * cos(lat) - cos(dec) * sin(lat) * cos(H)

bearing   = atan2(east, north)    # clockwise from north, wrap to 0–360 degrees
elevation = atan2(up, hypot(east, north))
```

Inspect the elevation before choosing a time for a visible disk. For a Moon shot, also check phase and visibility against cloud cover. A modeled direction gives the location to check in-game. Apparent elevation and visibility can differ with sky rendering, weather, and the horizon.

## Apply the direction and verify

- To aim level aircraft toward the body, normalize the world direction's XZ components. For a baseline facing `+X`, use `theta = atan2(z, x)` and rotate every position around the same formation pivot. Use basis vectors `[cos(theta), 0, sin(theta)]`, `[0, 1, 0]`, and `[-sin(theta), 0, cos(theta)]` for initially level units. For an existing attitude, rotate all three basis vectors about world Y. If a relative camera follows a rotating aircraft, retain its local offsets for a rigid rotation. Recompute those offsets if the photographer moves relative to the formation.
- If the brief calls for the disk in frame, project its direction as a distant ray against the nominal camera frustum along with the aircraft. A correct heading alone gives no guarantee of an on-screen disk from an oblique camera.
- Record the sky inputs, calculated vector and bearing, map azimuth assumption, heading, and projected position in the scene manifest. In the game screenshot, compare the actual sky with the predicted disk or bright horizon. Check for cloud obstruction and preset time overrides before changing the aircraft heading. If the disk is hidden, record any alignment inferred from the bright horizon as approximate.

## Mustang Dawn v03 check

The open-water Mustang v03 mission uses `Dawn`, `cloudy`, 48° N, 44° E, 1940-01-15, and local mean solar time 08:06. With zero assumed sky rotation, the calculation gave a Sun bearing of 125.6° and an elevation of 2.0°. The vector toward the Sun is approximately `[0.8130, 0.0340, -0.5812]`. The four aircraft were aligned to its horizontal component. A nominal 16:9 projection placed the Sun in the upper-right of the image. The mission files and projection were checked with client build 2.61.0.69 installed. Alignment in the game and the Moon workflow still need screenshot verification.
