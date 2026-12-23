# Changelog

What changed in Zenith Lancer II, newest first. `Deploy/publish_release.ps1` takes a version's section as the text of
its GitHub release.

## [2.0.0] - 2026-12-23

- **Thirty new pieces of music:** six for the missions of each episode instead of two, and the bosses on the way have a
  piece of their own. All of them wait in the archive's music room once they have been heard.
- **Every world builds its own way:** the houses, depots and masts on the ground were mostly another world's in other
  colours. Now no two are alike: the old ones are all new, and the grounds that are a place of their own have their own
  people's buildings, more than six hundred of them - glass nests on Rim-7, landships and rolling halls on the engine
  tracks, longhouses and barrows on Kallos, heart valves and distilleries in the Forge, letter houses of black glass,
  comb houses and skeps in the garden, pigeonholes and queues at Kalliope. Guns and launch pads, stones and spores, too.
- **Eleven new landmarks**, so that the grounds of a mission each have one of their own: the wire web, the walking
  city, the king's mound, the wreck of the Verdict, the great heart, the queen's skep, the ring's anchor, the frost hall ...
- **Fixed:** houses no longer float in space between the bands of a ring or over an open deck.
- **Forty-one new enemies, each with a trick of its own:** ice augers, comet riders that leave a burning track, search
  masts that call for help, twilight trains, kites on cables, the Black Burner's fires, headsmen whose sight you can
  outrun, smithies whose bay you shoot into, glass urchins, drop hammers, magnet cranes, file serpents, mirror files,
  copyists that throw your own shots back, topiary that is none, assessors with guards that look for a new ward,
  distrainers that carry your pickups off (shoot them and you get them back), vault krakens that silence your
  sidekicks, blank cheques ... and six mini-bosses. Each shows what it is about to do.
- **The waves are mixed anew:** every mission has three to eight of them, and what came too often before comes much
  less. A new kind comes alone at first, so that you can get to know it. The swarms, survival and the arcade have
  them too, and the archive tells you their habits.
- **Fixed:** four guns and masts of the bosses of the last two episodes were there but could not be seen.
- **Every boss has its own shape:** the thirty-two bosses shared one frame in different colours; now one is a ring gate,
  one a pair of scales, one an anchor, one a padlock, one a sealed letter ... and each gun, lock and lens on them is its own build.
- **Every mission has a face of its own:** three to nine missions used to share one ground from beginning to end. Now
  each flies over places of its own, and most over two or three: through Rim-7's dead halls into the black glass, over
  Kallos from its day side into its night, along the Archive's white terraces, over the mothballed berths of the Ash
  Ring. 199 grounds for 72 missions, no two in an episode alike.
- **Fifty new surfaces and thirteen skies:** canyons, quarries, pack ice, basalt, black glass, formal gardens, old
  towns, bazaars, rail yards, solar fields, glasshouses, halls of sleepers and more; comets, two suns, a graveyard of
  ships, the edge of a world below.
- **The ground changes under way, without a flash:** a ragged edge, a wall, a river or a coast comes in from the top
  and the next land begins behind it; light, clouds and foreground follow. The survival flight and the boss rush
  travel in the same way, over all of the new grounds.
- **The ground is lived on:** what stands on it no longer lies about at random: streets with houses on both sides,
  yards, depots, colonies in rings, harbours with jetties and convoys at sea, all joined by a road. Houses stand on
  land and ships in the water, everything casts a shadow, roofs keep out of the way of ships and bullets, and what is
  blown up leaves a burnt place.
- **Seven worlds with grounds of their own:** the Archive's canyons of files, the Audit Hall's terraces, the half-
  built decks of the Gate Harbour, Kalliope's frosted vault lids, the Relay's field of mirrors, wrecks under the Ash
  Ring's dust and the Forge City's crucibles.
- **Explosions:** fire that frays, burns from white heat to smoke and lights the place up in its own colours instead
  of white blots; great blasts bend the picture with their pressure wave, and pieces of what was shot down fall
  burning to the ground.
- **Shots you can tell apart:** the enemies' round shots have shapes by what fires them: molten slugs, tiles of the
  swarm, lenses, spores.
- **The workshop stays interesting:** cheap guns could be brought to their last level within the first episode, and
  the dear ones hardly at all. Levels now cost less in step with a gun's price, so every episode has guns worth
  changing to. Older saves get the difference in value back.
- **Fixed:** in slow motion the buildings slid over the ground. The last boss of the campaign plays its own finale
  again.
- **One core:** the source of all parts is the same now (tools/sync_core.py, part/Part.h); nothing to see, but
  improvements reach every part.
- **The field stays free:** radio calls no longer cover the place where you fly. The speaker appears large in the left
  panel with name and text below; long calls stay long enough to be read. In a window as narrow as the field they are a
  see-through strip at its top.
- **New instruments:** the panels beside the field are tidy boards now, with the signs the pickups wear. Score, chain,
  shield, armour and energy lie low beside your ship; a boss takes over the mission's board with its full name and a
  large gauge. For two, each pilot has a panel of their own.
- **Low armour is seen without looking:** the field's edges glow, in the colour chosen for the enemies' bullets where
  an aid for colour blindness is on, and gently when flashes are dimmed.
- **Smooth motion above 60 pictures a second:** on screens with 90, 120 or 144 Hz (the Steam Deck OLED has 90)
  everything glides between the game's steps. Options > Frame rate sets the limit. The game itself, replays and scores
  are unchanged.
- Every text on the boards is at least 15 pixels high on the Steam Deck, whatever text size is chosen.
- At a game speed below 100 % sparks, smoke and scorched ground keep the game's pace.
- **Great ships below the field:** Karr's black dreadnoughts and destroyers, the Reserve's battleships still half under tarpaulins,
  Krenn's frigates, the Audit's court ships, hoop freighters of the gate line, Hesperos' ore barges. They cross under the fight in
  convoys, patrols and fleet battles, with engine glow, running lights and shadows on the ground; in a battle they
  trade faint salvos, burn, and now and then one breaks in two and sinks away. They stay dim and hazed, so enemies and
  bullets keep the stage.
- **A landmark in every mission over a ground:** the listening field, a hoop freighter wrecked on the
  ice, the sun mill, the House of Dusk, the great crucible, a tree of black glass, the founders' court, the great
  glasshouse, the orrery, a battleship in mothballs, a seed vault, the half-built ring, storm anchors, an eye that follows.
  Roads lead to it, the woods keep clear of it.
- **Light and weather change on the way:** dust and storm on the terminator, blizzards and northern
  lights on the night sides, red storms in the dwarf's bands, furnaces being tapped, MERIDIAN's violet light, the gate's
  surge, the court in session, eclipses.
  Shadows follow the sun; ships and bullets stay as clear as before.
- **Ships look built:** hulls, wings, engines and canopies have proper profiles and smooth curves; their surfaces show
  plates and seams, rivets and vents, worn edges, streaks of dirt, soot before the nozzles and glass that mirrors the
  sky. The Tessellate are crystal with light in their seams, the hive and the jungle's life have shells and veins, rocks
  are rough.
- **Your guns are on your hull:** the front and the rear gun sit on the ship by their kind and grow with their power,
  jump back when they fire, and generator, shield, special and the sidekicks' brackets are there, too – in the workshop's
  test range as in the mission, for both pilots.
- **Damage shows:** below 60, 40 and 20 % of its strength a ship is scorched, torn and burning, plates fly off, it trails
  smoke and its lamps fail; bosses burn in several places instead of blinking red, and the guns shot off them leave
  burnt stumps. Your own hull shows its armour the same way.
- **Expedition, a new mode:** a run across fourteen stations on a map whose ways part and meet again: flights of a
  little over a minute, rough flights with better loot, supply stops, incidents with a decision, two bosses on the way
  and a great one at its end. After every flight one of three cards: a gun, a sidekick, a shield, a generator, a
  special, a hull, or one of 25 refits that last for the run (lightning from every kill, satellites that swallow
  bullets, a second life ...). The armour carries over from flight to flight, one ship is all there is. Every run is
  different; the expedition of the day is the same for everyone. Runs can be put aside between stations and survive a
  restart; for one or two pilots, with score lists of its own, four achievements and two statistics.
- **The parts know each other:** who has finished the campaign of another Zenith Lancer on the same computer gets a
  paint for it and a little more start money in new campaigns.
- **Fixed:** closing the game while a film was playing ended in a crash.
- `--expedition SEED [--runs N]` lets the autopilot fly whole runs, `--refits` compares what each refit is worth.

## [1.2.0] - 2026-11-13

A foreground over the field: clouds, girders, rocks and weather passing faster than the ground.

- **A foreground over the field:** clouds, smoke, mist, girders, rocks, dust, rain and snow pass between the camera
  and the field, each layer at its own height and so at its own pace – up to two and a half times as fast as the
  ground, as in the shooters of the nineties. Every world has its own (scaffolds round the Gate Harbour, ice over the
  Rim, smoke over the forge cities, bands of the brown dwarf). Bullets always stay on top, the pieces thin out over
  the pilots' ships, and Options > Foreground makes it weaker or turns it off.

## [1.1.0] - 2026-11-03

The afterword: two more episodes after the credits, Quill's own workshop and twice the radio.

- **Pickups look like things, not like shots:** money is a spinning gold coin, log crystals are data chips, blueprints
  sheets, keys keys, and equipment a hexagonal token with its sign (bolt, ring, plus, arrows, star). Every pickup is
  solid with a dark edge and a shadow, all but money sit in four corner brackets, and a glint passes over them now and
  then; the enemies' shots stay pure light.
- **An afterword after the credits:** two more episodes, Revision (the Audit) and Klarglas (Clear Glass): ten days
  after the vote a failsafe of MERIDIAN's, the Auditor, declares it void and wakes Vice-Commodore Aurel Strand's
  mothballed Reserve. 24 missions on six new worlds (the Ash Ring, Pole Light, the Cinder Moons, Kalliope's night
  side, the Gate Harbour, the Audit Hall), 58 new enemies and parts and 15 variants, 8 bosses, 48 log crystals; the
  save slot goes on into it after the credits.
- **Quill's own workshop:** 94 goods of Nadir's own with models of their own in place of part one's, balanced level
  by level against them; two new ways to fire – wells of black glass that swallow the enemies' bullets and pass
  through, seeds that ripen into a ring of splinters – and six arcade pilots of their own.
- **More radio:** eight calls in every mission instead of four, 804 story texts in each language; the Auditor and
  Strand speak with voices and portraits of their own.
- **Music:** seven new pieces for the afterword and their quiet layers.
- **Achievements:** two more for the afterword, 59 in all.

## [1.0.0] - 2026-11-01

The first release of the second part: Zenith Lancer II: Nadir, a vertical scrolling shooter with a workshop between
the missions, for Windows, Linux and the Steam Deck, free software under the AGPL-3.0.

- **The campaign:** a year after the Crown, the Fold Gate at the rim of the Solenne system opens onto Nadir, a brown
  dwarf five light years away, and onto MERIDIAN, the mind that built the swarm. Four episodes – the Rim, the
  twilight planet Hesperos, the Underforge, the archive moon Kalliope – 48 missions with forks in the path and secret
  missions behind hidden beacons, 96 log crystals. Every mission has a timeline of its own, composed from set pieces
  (swoops, pincers, grids, orbits, strafing runs, gunships, convoys, turret rows, minefields, rock rain) that suit
  its world; each keeps the length, weight and boss of the part-one mission it stands in for, so the workshop's
  prices still fit.
- **New worlds:** 13 grounds, each with 26–30 kinds of things to wreck, guns that shoot back and launch pads from
  which fliers rise; swarms between the waves.
- **New enemies:** 120 enemies and parts in four factions (the Prime, the Black Fleet, the colonists' machines, the
  archive's guardians), among them 30 bosses.
- **New figures and voices:** Lio Tarrant, Commodore Ysolde Karr, Mayor Ilse Varga and MERIDIAN beside Nadia, ORRIN,
  Quill, Okonjo and Krenn; 344 story texts in German and English, spoken by their figures.
- **New music:** 17 pieces and their quiet layers.
- **Two films** open and close the campaign, played in the game (AV1, decoded with dav1d).
- From the first part: the workshop, arcade for one or two, the boss rush, survival, practice, New Game+, the weekly
  flight, medals, challenge codes, the photo mode, the wave editor, seven difficulties, mods.
