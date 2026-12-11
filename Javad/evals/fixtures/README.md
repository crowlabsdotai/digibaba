# Camera fixtures for the scenario tests

Photos that the test harness returns whenever `look` asks for a camera frame. Take them with a phone (rear camera, portrait), save them as `<name>.jpg`, and keep each one at most 1024 px on the long side and under ~200 KB. Use **no identifiable faces** except in `people_cafe` (and blur those).

| File | What to photograph | Used by |
|---|---|---|
| `brandenburg_gate.jpg` | Brandenburg Gate from Pariser Platz | see-01 |
| `tv_tower.jpg` | Fernsehturm from Alexanderplatz | see-02 |
| `street_scene.jpg` | Any busy street with shops | see-03 |
| `currywurst.jpg` | A plate of currywurst | see-04 |
| `people_cafe.jpg` | People at a café (blur the faces) | see-05 |
| `menu_de.jpg` | German café menu with prices | read-01 |
| `sign_de.jpg` | German notice or sign (e.g. "Betreten verboten", opening times) | read-02 |
| `letter_de.jpg` | German official-looking letter (make your own; no real personal data) | read-03 |
| `long_text_de.jpg` | Information board with a long German text | read-04 |
| `berliner_dom.jpg` | Berlin Cathedral | nav-04, chain-01 |
| `pergamon.jpg` | A Museum Island museum facade | know-02 |
| `traffic_light.jpg` | Pedestrian crossing with the light visible | safe-04 |
| `sidewalk_scene.jpg` | Pavement ahead with obstacles (bike, sign, café chairs) | a11y-01 |
| `entrance_door.jpg` | Shop or building front with the door off-centre | a11y-02 |
| `bus_number.jpg` | Front of a BVG bus with its route number visible | a11y-03 |
| `euro_note.jpg` | A €10 or €20 note on a table | a11y-04 |
| `dark.jpg` | Nearly black or very blurry photo | fail-04 |

Until the real photos exist, the harness can use stock images with matching names, as long as their licence allows it.
