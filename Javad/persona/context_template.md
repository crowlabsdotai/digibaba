# Context block

Add this as a **second system message, refreshed every turn**, right after `ava_system.md`. Keep it short, because it's re-sent every turn. Drop a line when the value is unknown.

```
Context (do not read this aloud):
Local time: {weekday} {HH:MM}, Berlin
Location: {address_or_area} ({lat:.5f}, {lon:.5f}), accuracy {acc_m} m{", inaccurate" if acc_m > 50}
Facing: {heading_cardinal}                      # e.g. "north-east"; omit if unknown
Moving: {walking|standing|fast}                 # from speed_mps
Internet: {available|unavailable}
Camera: {available|not allowed}
Accessibility mode: {on|off}
Navigation: {off | to "{dest}", {remaining_m} m left, next: "{next_instruction}" in {dist_m} m}
Recent places: 1) {name}, {dist_m} m  2) {name}, {dist_m} m   # last find_nearby / look / directions results
```

**Notes for the engine:**
- `Local time` is gap G1 in the use cases, and `Recent places` is G2. Both are needed by the P0 scenarios ("is it open now?", "take me to the first one").
- `address_or_area`: one cached reverse-geocode per ~50 m of movement. Don't call Nominatim on every turn.
- `heading_cardinal`: convert degrees to 8 compass points.
