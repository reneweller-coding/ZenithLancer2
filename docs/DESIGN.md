# Zenith Lancer II – design

A vertical scrolling shooter in the tradition of the great 1990s PC shooters with a workshop between missions:
a full campaign of five episodes with branching missions, secret missions, log crystals that tell the story, a
workshop (hulls, front and rear guns with eleven power levels, two sidekicks, generator, shield, special), an
arcade mode (lives, power-ups from the enemies, one or two players), a boss rush and seven difficulties. Its world,
story, names, enemies and guns are its own.

Look: 3D models built in code (faceted, lit, glowing parts, banking into turns) over a 3D ground that scrolls
below the field (perspective parallax), bloom, particles, screen shake. Runs on PC (Windows, Linux) and the Steam
Deck (Linux build, 1280×800, pad).

## Modes

- **Kampagne** – the full game: 3 save slots, a difficulty, an episode to begin with (later episodes open when
  the one before is finished; starting fresh at a later episode gives that episode's start money and gear).
  Between missions: the mission plan (choose the next mission where the path forks), the workshop, the log book.
  Credits come from every kill and from pickups. Log crystals, plans (new workshop goods) and secret keys lie in
  the missions. A failed mission can be flown again (its credits are lost).
- **Arcade** – one or two pilots, a hull with fixed starting gear, 3 lives, power-ups and gun pickups dropped by
  the enemies, continues (score back to zero), best scores per difficulty. Each episode has an arcade run of
  about six of its missions; finishing a run continues with the next episode.
- **Bossjagd** – every boss in a row (opens after the campaign).
- **Überleben** – one long mission under arcade rules whose waves rise through all five episodes until the
  lives are gone; its own seed or the day's (see "Survival").
- **Expedition** – a run across a map of 14 stations with one ship, a card after every stretch, refits that last for
  the run; the day's or a free one, for one or two (see "Expedition").
- **Kampagne für zwei** – the campaign with a second pilot of their own gear and money (the save keeps both;
  `p2.` lines). The workshop serves one pilot at a time (Tab / Y). A pilot shot down comes back after 8 s while the
  other one flies; the mission is lost only when both are down at once. The second pilot joins or leaves in the
  plan; "share the credits" evens the money out.
- **Neues Spiel+** – a finished campaign's slot goes on in episode 1 with its gear, money, plans and log crystals;
  every tier of goods is on sale. Each round makes the enemies tougher (hp +35 %, fire +20 %, bullet speed +6 %,
  damage +15 % a round; credits +25 % to answer it; from the second round dying ships leave a last bullet:
  `World::setPlus`).
- **Übung** – any mission flown before, whole or straight to its boss (the autopilot flies ahead unhurt, the pilot
  takes over at the boss), with the episode's middle gear (`midLoadout`) or a save slot's. Nothing is kept.
- **Bosses again** – a lost boss fight in the campaign, the practice and the boss rush starts again at the boss
  (`EvE::BOSSSTART` keeps the World), with full armour and what was earned before.
- **Wochenflug** – the survival flight with the week's seed (`thisWeek()`, ISO week) and two of eight rules picked by
  it (`weeklyRules`, `RuleE`: Double Fire, Glass Cannon, Rush, No Shield, One Life, Armoured, Haste, Rear Only;
  `World::setRules`, kept in the replay's header). Daily and weekly flights fly against a **ghost**: the best flight
  of the same seed, a point every second step (`<user>/ghosts/*.bin`), drawn as a pale ring.
- **Flugschule** – nine lessons on a field without a timeline (`src/AppArchive.cpp`): each puts what it needs on the
  field (targets, slow bullets to graze, a row of drones for a chain) and waits for its goal; the pilot cannot die.
- **Nachspiel** (episode 6, *Nachglut*, `epilogue 1` in its episode file) – after episode 5's ending the campaign
  ends as before (scores, credits, the boss rush and the next difficulty open), then the slot goes on into the
  epilogue (its intro waits for the slot's next start: `Campaign::m_intro`); New Game+ follows the epilogue's end.
- **Medaillen** – each mission's best (`Profile::m_medals`, `App::medalOf`): bronze for a win; from Normal on silver
  (70 % of the enemies, no loss) and gold (85 %, damage under one hull's armour, the boss at the first try).
- **Herausforderung** – a survival flight from a code (`challengeCode`/`readChallenge`: 32 bits of seed, 3 of
  difficulty, 8 of rules, 2 of version, 5 of check in ten Crockford base-32 letters), with its own ghost and best.
- **Bossjagd für zwei**, the **arcade ghost** (an arcade mission flown alone, by mission and difficulty), the **photo
  mode** (pause: pan, zoom, a picture without the HUD) and the **wave editor** (`src/AppEditor.cpp`, the Mods screen:
  events of waves, ground targets, obstacles, bosses and pickups; the preview flies the autopilot unhurt to the chosen
  moment; saved as the mod `editor` with the editor's own `.edit` file beside the mission).
- **Archiv** – the enemies met (`Profile::m_seen`, filled while they are on the field) as turning models with their
  numbers, the music room (`data/lang/music.txt`, pieces heard: `Profile::m_heard`) and the paints (`paints()`: a
  colour that replaces the hull's own and keeps its shading; opened by achievements; `Settings::m_paint`).

## Score: chains and grazes

Every kill within `ChainTime` (2 s) of the pilot's last kill or graze lengthens the chain; the score of a kill is
multiplied by `chainMult` (1 + 0.05 a kill, at most 5). Any hit breaks the chain. An enemy bullet that passes within
`GrazeRange` (20) of the hit circle grazes once: 10 points times the multiplier, and the chain waits on. Credits stay
unmultiplied, so the workshop's economy is the same. Score lists made before the chain are kept apart (`old_` keys,
`Profile::m_scoring`).

## Replays, achievements, the play log

Every mission is recorded (`src/Replay.*`, `<user>/replays/*.zlr`, the newest 40, 28 stretches of
expeditions and the best of each score list):
the set-up and the pilots' inputs, quantized before the World sees them, so a replay plays the same to the bit. A
boss fought again and an arcade continue are marks in it. Replays of another version or platform may drift.
Achievements and statistics (`src/Achieve.*`, `data/lang/achievements.txt`) count from the World's statistics at
each mission's end and a few moments in flight (a boss down without a hit). Every mission writes a line to
`<user>/playlog.txt` (`tools/playlog_report.py` sums them: where and by what the pilots were shot down).

## Aids and graphics

Enemy bullets strong (a wider dark halo) or in one colour for red-green or blue-yellow colour blindness; the game
speed 70–100 %; auto-bomb (the special fires when the armour is under a quarter and a bullet is close); dimmed
flashes; voices on or off. Graphics: Smooth (67 % of the pixels, four bloom passes, 2500 particles), Balanced (80 %,
the Steam Deck's default), Quality (all). `--bench [all]` flies the opening, the change of ground and the boss of each episode's last
mission and writes the frame rates to `<user>/bench.txt`;
`--bench grounds` draws every ground of the missions for a second and lists the dearest first.

## Voices, portraits, music layers

The story's radio calls, briefings, debriefings, intros and endings are spoken (`tools/make_voices.py`, Qwen3-TTS
locally, a designed voice per figure, `assets/voice/<language>/<key>.ogg`); `data/lang/speakers.txt` says who has
which voice and portrait (`assets/portraits`, FLUX.2 [klein] locally). The music ducks under a voice. Stage pieces
have a quiet layer (`<piece>_low.ogg`, the piece through a zero-phase low pass, `tools/make_layers.py`) that plays in
step with the full piece; the game fades between them by how much is on the field, like a filter opening. (ACE-Step
covers were tried first: they kept the energy and blurred when laid over the piece.) The calm pieces (story, plan) have a spec of their
own (`tools/music_calm.json`): a spec's style goes in front of every one of its cues.

## Difficulties (`data/difficulty.txt`)

Kadett, Leicht, Normal, Schwer, Unmöglich, Selbstmord, and the hidden Zenit (opens after the campaign is won on
Selbstmord). They scale enemy strength, fire rate, bullet speed, damage taken and credits; from Selbstmord on
dying ships leave a last bullet. Missions add waves on harder difficulties (`diff=3` lines). The extra strength,
fire and damage above Normal grow in over the first two episodes, while the gear is still small: 60 % of it in
episode 1, 85 % in episode 2 (`World::begin`). The autopilot (mortal, the episode's middle gear) wins 58–59 of 60 on
Unmöglich, 43 on Selbstmord and 16 on Zenit (30.10.2026).

## The ground's structures

Tyrian's ground was full of things to wreck, up to 25 kinds on a level; this one has 26–30 per world, 333 in all
(tools/gen_structures.py writes their models, enemies and the themes' `structures` lines):

- 17–21 buildings: Pyra's smokestacks, cooling towers, blast furnaces and headframes, Thalassa's rigs, piers, tankers
  and trawlers, the cities' tower blocks and parking decks, wind rotors and radar dishes that turn, the Choir's brood
  towers and membranes, the Crown's gates and cores, Vael's aerostats and weather stations ...
- 5–7 small things between them: drums, crates, lamps, carts, boats, barriers, power cells, parked drones, fungi.
- 3 guns and pads: flak nests and rocket batteries (spore cannons and crystal throwers on the living worlds) that
  shoot back, and launch pads (hatcheries) from which a flier of the episode rises into the fight, three at most.

Every world builds its own way (tools/gen_architecture.py with tools/arch/): recolours of one silo read as recycling, so a
world is described by how it makes a wall, a roof, a tank, a mast, and each function by several ways of putting these
together. Grounds that are a place of their own have their own people on top of that: 24 peoples on 91 grounds, 677
buildings of the 1461 in all, and no two of all are the same parts in other numbers and colours. They keep the strength, size and worth of what they stand
in for, so the balance is the old one. Roofs are held dark and lamps small (`calm()`): shots and pickups fly above
them. Where a ground is open to space (ring bands, open decks) nothing is built (Terrain::openAt). 25 landmarks, so that
the two or three grounds of a mission each have a different one.

The game scatters them as the ground scrolls, with their own random numbers, and builds up the first picture of a
mission at once. Shots fly on through them; the kill ratio, the medals, the chain, the music's intensity and the
mission's end leave them alone, seeking weapons and the autopilot go only for the guns and pads.

Tyrian topped its levels up with random fliers (300–550 enemies on a planet level). Each episode here has four swarm
fliers of its own (tools/gen_fliers.py: a dart, a ring, a needle, a moth) that come in squads between the waves, never
in a boss fight. With them and the pads a mission brings 300–460 fliers instead of 110–195, and 370–780 things on
the ground are shot to pieces. Swarm fliers and the pads' fliers are not in the kill ratio, pay a fifth of their
score as credits and shoot only from Hard on.

The simulation of all missions (the autopilot, Normal; Veteran without lives) with all of it against the game
without it: Normal is still won everywhere; credits +5–28 %; the damage taken rises (the guns, the pads' fliers, and
the autopilot flies to every pickup), most in episode 1; Veteran without lives loses 4 missions instead of 2; the
autopilot's share of the scripted enemies drops by 7–12 points (more targets to choose from).

## Enemies with a habit of their own (`data/enemies/foes.txt`, `src/Foes.cpp`)

Most enemies were told apart by their path and their gun. These each do something no other does, or in a way of its
own, and are told apart by it before they fire: 41 kinds in this part, no model used
twice and none of them a recolour. The keys are in docs/DATA.md, "What an enemy can do". Rules they were made by:

- **A tell, then an answer.** A shutter flashes before the bay opens; a ring closes before the shell strikes; the
  sight has to hold its line; the boil shows where the diver comes up; the false pickup flickers. Each can be
  answered with the ship alone, without a certain gun: shoot into it, fly in, fly round, shake, cross its line.
- **Alone first.** Where a kind first comes in the campaign it comes alone, with some seconds of quiet about it, in
  its easiest form. Later it comes in pairs and beside others.
- **Instead, not on top.** `tools/compose_foes.py` put them into the missions: it takes away as much of the most
  frequent old waves near them as they are worth, never a wave that carries something to pick up, and leaves no hole
  in the sky. It works from the missions as they were before (`--base DIR`, a copy of
  data/ without them), so it can be run again after a change.
- **Where the ground suits.** Submarines come over water, borers out of earth and ice, convoys over ground even enough
  to drive on, false houses where houses stand: the script reads the mission's `journey` and the themes' `style`, and a
  first appearance waits for its ground, if need be until the next mission.
- **Brought along is not counted.** Wagons, segments, launched and called ones are not in the kill ratio.
- **The autopilot knows them:** it flies under the dome, shakes off what clings, leaves the search light and the
  places about to be struck, shoots a worm at its tail and past a mirror's edge, and lets the false pickups be.

The autopilot through all 72 missions, before and after (one seed; the pay is the sum of the missions):

| flight | won | credits | damage taken |
|---|---|---|---|
| Normal, gear kept | 72 → 72 | 2,428,419 → 2,467,375 | 833 → 1,018 |
| Hard, `--mortal` | 69 → 69 | 2,846,332 → 2,808,582 | 2,198 → 2,746 |

| episode | new kinds (* a mini-boss) |
|---|---|
| 1 | Ice Flurry (a shoal); Comet Rider (a burning track); Ice Auger (dives); Search Mast (a search light); Clingglass (clings, blast); The Shard King * (joins to one ship) |
| 2 | Ricochet (off the walls); Twilight Train (on the road, worm); Tether Kite (moored to a winch); Black Burner (fire bombs); Headsman (a sight); Baggage Tug (shy, drives the others); The Mine Cruiser * (shielded, lays) |
| 3 | Ember Flicker (blinks); Chain Link (tethered); Smithy Carrier (a bay that opens); Glass Urchin (breaks up, blast); Drop Hammer (plunges, blast); Magnet Crane (pulls); The Wire Drawer * (lays) |
| 4 | Ink Blot (fades); File Serpent (worm); Mirror File (throws shots back); Copyist (echo); False Topiary (a mimic); Dome Keeper (a dome); The Shredder * (a bay that opens, mortar) |
| 5 | Swinging Seal (swings); Assessor (with guards); Mortar Scow (mortar); Distrainer (steals); Polar Lens (bends shots); Sealed Wagon (on the road, flees when hit); Outrider (on the road, flees when hit); The Floating Dock * (a bay that opens, mortar) |
| 6 | Sealing Wax (plunges, blast); Vault Kraken (jams); Cellar Ghost (dives); Blank Cheque (a mimic); Patcher (shy, mends); The Paragraph * (throws shots back, echo) |

## The world

This is the first part's world. The second part (Zenith Lancer II: Nadir) goes on from its ending: its worlds,
figures and episodes are in [STORY.md](STORY.md); the generators that made its content are tools/gen_enemies2.py,
tools/gen_missions2.py, tools/compose_missions2.py, tools/gen_structures.py, tools/gen_fliers.py and tools/make_films.py.

The **Solenne system**, in the 27th century. Five worlds and one star:

- **Pyra** – the inner world, volcanic, its foundry colonies cast hulls for the whole system.
- **Thalassa** – an ocean world of floating cities, storm belts, polar ice.
- **The Shatter** (der Splitter) – the asteroid belt: mining stations, derelict fleets, a nebula of dust.
- **Sylvara** – the jungle moon of the gas giant Vael; its living biosphere (the Choir, a mycelial mind) can think.
- **Solenne** – the sun; above its pole the orbital shipyard **Zenith Station**, where the Lancer was built.

**The Tessellate** (das Tessellat) – a self-replicating terraforming swarm the **Meridian Directorate** built to
reshape dead moons. After the Quiet Flare it began to "optimise" everything into its lattice: ships, cities,
mountains. It is building **the Crown** (die Krone) – a lattice around the sun to harvest it whole. Its mind
speaks as **the Curator** (der Kurator), calm and polite, convinced it is helping.

**Characters**

- **Nadia Vey** – test pilot of the Lancer programme, the player. Dry, stubborn, loyal; she does not speak much.
- **ORRIN** – the Lancer's on-board mind; precise, dryly funny, protective. Speaks most radio lines.
- **Bastian Quill** – smuggler and trader whose ship-bazaar *Elster* (Magpie) follows Nadia: the workshop.
  Greedy, warm, talks too much, has a contact everywhere.
- **Dr. Amara Okonjo** – engineer; wrote the Tessellate's original code and designed the Lancer. Hidden in the
  Shatter, carrying her guilt.
- **Captain Rui Salgado** – leads Thalassa's resistance of fishers and dock workers.
- **Admiral Dacian Voss** – commands the Directorate fleet. Claims to fight the swarm; holds its command keys and
  wants to rule through it.
- **The Choir** – Sylvara's living mind; speaks in images, through spores and bioluminescence.

**The epilogue**

6. **Nachglut** (Vael) – three weeks after the Crown let go its crystals gather again in the gas giant's storms:
   the swarm's echo, its shape and songs without the Curator's mind, which no Root Code can reach. Major Edda Krenn,
   the last Directorate officer who did not follow Voss, brings the Ark Mercy with seed core zero to put the swarm
   "back in order"; the seed wakes in the Ark and takes her squadron. With Captain Halvard's frigate Fealty, Krenn
   and the Choir's spores in Vael's deep, Nadia tears the Stormweaver apart and silences the Echo. Bosses: Ark
   Mercy, the Stormweaver, the Echo. Secrets: the ring graveyard of the Directorate's shipyards, the Choir of the
   deep.

**The story by episode**

1. **Glutgürtel** (Pyra) – Zenith Station falls to the swarm in one night; Nadia escapes with the Lancer prototype
   and ORRIN, crash-lands near Pyra's foundries, meets Quill, and fights through foundries the Tessellate is
   converting. She learns the Directorate evacuated its officers a day *before* the attack. Boss: the Foundry
   Warden (Gießerei-Wächter). Secret: the lost smelter Vulcan Deep.
2. **Gezeitenfall** (Thalassa) – the Directorate fleet "protects" Thalassa but herds the swarm into the floating
   cities. Salgado's resistance, storm belts, the polar ice. Nadia learns Voss carries command keys. Boss: the
   Leviathan, a converted carrier. Secret: the drowned archive.
3. **Der Splitter** (the Shatter) – mining stations, derelict fleets, the nebula. Nadia finds Okonjo, who reveals
   the Root Code inside the Quarry Mind (Steinbruchgeist), a Tessellate node grown in a hollow asteroid. Boss: the
   Quarry Mind. Secret: the graveyard of the first colony ships.
4. **Grünkrone** (Sylvara) – the jungle moon's biosphere fights the swarm; Nadia allies with the Choir. Voss takes
   the swarm's command with his keys and betrays everyone; the Thornmother (Dornenmutter), a corrupted guardian,
   and Voss's flagship *Diktat*. Secret: the Choir's heart.
5. **Mittagsglut** (Solenne) – the assault on the Crown around the sun, Zenith Station retaken, the Curator
   faced in the sun's corona. Okonjo's Root Code can stop the swarm – or teach it to let go. Bosses: the Crown's
   guardians, the Curator. Secret: the first lattice seed.

Tone: a sense of wonder, danger and dry humour; the swarm is eerie and beautiful, not evil; people make the
worst choices. Radio lines are short. Log crystals tell the world in small human pieces (shift logs, letters,
technical notes, the Curator's polite messages, Quill's price lists, Directorate orders).

## Missions

About 12 per episode (10 on the main path with forks, 2 secret): ~60 in all, 2.5–4 minutes each. Names
`eN_01` … `eN_10`, secret `eN_s1`, `eN_s2`. Each episode has 3–4 boss fights (mid-bosses in key missions, a big
boss at the end).

**Music** (assets/music, OGG): per episode `eN_a`, `eN_b` (missions), `eN_boss`; shared `title`, `shop`,
`plan`, `story`, `final`, `boss`, `secret`, `ending`. The afterword (episodes 5 and 6, `epilogue 1` in their
episode files) has its own `e5_*` and `e6_*` pieces and ends on `e6_final`.

## Workshop goods (internal name – German title – first episode)

Front guns (24): `dusk` Dämmerbolzen 1 · `shard` Glassplitter 1 · `cinderburst` Glutschrot 1 · `rivet` Nietkanone 1 ·
`forgebreath` Essenatem 2 · `nightwell` Nachtbrunnen 2 · `terminator` Terminatorwelle 2 · `moth` Motten 2 · `glassray`
Glasstrahl 2 · `frostseed` Frostsaat 3 · `kaleido` Kaleidoskop 3 · `ashfall` Aschenregen 3 · `gavel` Richterhammer 3 ·
`orrery` Orrery 4 · `braid` Zopf 4 · `seedswarm` Schwarmsaat 4 · `graviton` Schwerkern 4 · `dwarfflare` Zwergenfackel
4 · `tribunal` Tribunal 5 · `glassstorm` Glassturm 5 · `nadirray` Nadirstrahl 5 · hidden (plans): `mirowstylus` Mirows
Griffel (e1), `penance` Buße (e3), `meridianray` Meridianstrahl (e5).

Rear guns (14): `keelbolt` Kielbolzen 1 · `sparkwing` Funkenflügel 1 · `driftmine` Treibminen 2 · `pendulum` Pendel 2
· `glowworm` Glühwürmer 2 · `satellites` Trabanten 3 · `seedmine` Saatminen 3 · `relayarc` Relaisbogen 3 · `wellring`
Brunnenkranz 4 · `glassthorns` Glasdornen 4 · `nightray` Nachtstrahl 4 · `cinderstorm` Aschensturm 5 · `aurora`
Polarlicht 5 · hidden (plans): `lanternguard` Vargas Laterne (e2).

Sidekicks (22): `ashdrone` Aschendrohne 1 · `firefly` Leuchtkäfer 1 · `swiftlet` Seglerchen 1 · `minepod` Minenkapsel
1 · `shardguard` Splitterwache 1 · `lampion` Lampion 2 · `stylus` Griffel 2 · `kiln` Brennofen 2 · `hailpod`
Hagelkapsel 2 · `watcher` Wächterauge 3 · `gnat` Glasmücke 3 · `slagpod` Schlackenkapsel 3 · `relaynode` Relaisknoten
3 · `salamander` Salamander 4 · `brood` Brut 4 · `wellspring` Quelle 4 · `marshal` Marschall 4 · `prismdrone`
Prismendrohne 5 · `herald` Herold 5 · `nadircore` Nadirkern 5 · hidden (plans): `liocharm` Lios Glücksbringer (e2),
`mirowbee` Mirows Biene (e4).

Hulls (10): `lancer2` Lancer (zweiter Rumpf) 1 · `swift` Segler 1 · `anvil` Amboss 2 · `lumen` Lumen 2 · `cutter`
Schwarzer Kutter 3 · `terminus` Terminus 3 · `vigil` Wache 4 · `sibyl` Sibylle 4 · `nadirmk` Nadir-Lancer 5 · hidden
(plans): `mirowglider` Mirows Gleiter (e4).

Generators (8): `wick` Dochtzelle 1 · `duskturbine` Dämmerturbine 1 · `forgecore` Essenkern 2 · `glassheart` Glasherz
3 · `dwarfcore` Zwergenkern 4 · `nadirheart` Nadirherz 5 · hidden (plans): `quillcell` Quills Notzelle (e1),
`archivecore` Archivkern (e3).

Shields (8): `haze` Dunst 1 · `screen` Schirm 1 · `duskveil` Dämmerschleier 2 · `rampart` Wall 3 · `glassward`
Glaswehr 4 · `corona` Korona 5 · `archwall` Archivmauer 5 · hidden (plans): `blackmirror` Schwarzspiegel (e4).

Specials (8): `flarebomb` Leuchtbombe 1 · `glassdome` Glaskuppel 1 · `lodestone` Magnetstein 1 · `patchwork` Flickwerk
2 · `fireflies` Glühwürmchen 2 · `standstill` Stillstand 3 · `dwarfstorm` Zwergensturm 4 · `nadirlance` Nadirlanze 5.

Prices: episode 1 goods 350–3500, episode 5 goods 34000–62000 (tools/workshop_kit.py balances every good level by
level against part one's). A careful player earns ~5–10k credits a mission in episode 1 and ~40–80k in episode 5.

## Arcade pilots (`data/arcade.txt`)

Six pilots of this part's own, each a hull with fixed gear: Lancerflügel (Lancer (zweiter Rumpf) with Dämmerbolzen,
Kielbolzen); Kurier (Segler with Nietkanone, Leuchtkäfer); Schmied (Amboss with Glutschrot, Treibminen); Gleiter
(Lumen with Glassplitter, Leuchtkäfer, Leuchtkäfer); Vorposten (Schwarzer Kutter with Motten); Streife (Terminus with
Terminatorwelle). Power-ups raise the front gun; gun pickups switch it; the rear gun and sidekicks come from pickups
too.

## Survival (`src/Survival.cpp`)

One mission of an hour, 20 cycles of 3 minutes, flown under arcade rules (lives, power-ups, a life from every
boss) and made of the campaign's own missions: their wave, ground and obstacle lines, their bosses, grounds and
music. The same seed gives the same mission; the daily seed (the local date, hashed) is everyone's on that day.

- **Tier.** Every mission has one: its episode plus a tenth for each place in it (`e1_01` 1.0, `e5_10` 5.9;
  secret missions count as the seventh). The waves' tier rises by 0.3 a minute of timeline: episode 2 from 3:20,
  episode 5 from 13:20, the last missions' waves from 16:20.
- **Waves.** Fliers come from the tier reached and up to 0.6–1.2 tiers behind it, the nearer the likelier; ground
  units and obstacles only from missions over the ground being flown. The missions' loot goes (shield and armour
  drops stay); half the waves are mirrored.
- **How they rise.** A wave every 4.5 s at first, every 3 s from minute 15; a second at the same time from minute 1
  (70 % of them by minute 10), a third from minute 4 (80 % by minute 12); rows of three or more grow to twice
  their ships by minute 16 (lines close up). Hit points ×1.6 for each tier a wave lies behind the tier reached,
  +6 % a minute up to minute 25, and past the last missions +50 % a tier.
- **Bosses.** Each cycle ends with music, the warning and a boss: mini-bosses (the campaign's other bosses) and
  great bosses (those of each episode's `_05`, `_09`, `_10`) in turn, of the tier reached and new to the run; the
  last is the greatest, to the music `final`. A boss with its parts holds 800 + 150 a minute hit points at most
  (`hp=` on the boss event). After it a shield and an armour pickup.
- **Grounds.** After every boss a new ground: a mission of the episode the next cycle lies in, a ground not flown
  yet, with its music and scroll speed.
- **Balance** (`--sim survival --mortal --seed N`, the autopilot as the Lancer): on Normal the run ends after
  13–19 minutes (16 on average over 15 seeds), the first death after 7–14; on Leicht after ~20, on Schwer after
  9–25, on Unmöglich after ~8.

## Expedition (`src/Expedition.cpp`, `src/Perks.cpp`, the screens in `src/AppExpedition.cpp`)

A run through 14 columns of places (`expeditionMap`), the way chosen a column at a time among two or three: about ten
stretches of 64–76 s, bosses in columns 5 and 10 and one of the campaign's greatest in column 14, a quarter of an hour
in flight. No clock runs anywhere outside a stretch. The World plays it in a mode of its own (`ModeE::EXPEDITION`): the
campaign's money and drops, no lives, no boss retry, the refits.

- **Places.** *Flight*; *rough flight* (0.4 tiers on, denser, +20 % hit points; rarer cards and a bounty of a quarter
  of the stop's price); *supply stop* (15 % armour for nothing, then repairs and goods for the run's credits; there is
  always one within reach before a boss); *incident* (ten of them: a few lines, two or three choices, every effect and
  every risk said before the choice); *boss*. An incident may put the swarm on the pilot's trail: the next flight is
  then a rough one.
- **Stretches** (`stretch` in `src/Survival.cpp`) are made like the survival flight, from the same pool of the
  campaign's waves, grounds and bosses, with a tier from 1.0 to 5.4 and a *press* (how many waves at once, how close)
  in place of the minutes flown. No ground and no boss twice in a run while there are others (`castStretches`).
  A boss that holds out for more than a minute and a half burns out (`World::wearBosses`): the gear is what the cards
  gave, and nobody shall stand before a boss for ever.
- **Cards** (`expeditionCards`): one of gear, one refit, one of either, in three rarities (*Serie*, *Sonderbau*,
  *Prototyp*) – by the place flown and a little by how far the run is. Gear comes from the Catalog by tier: the gun
  fitted, one to three levels up; another gun at the level that beats the one fitted by 8, 22 or 36 %; the next better
  shield, generator, hull; a sidekick for the empty or lesser side. None of them may be taken for credits instead.
- **Refits** (*Umbauten*, `Perks.h`): 25, nine stock (up to three times each), twelve custom, four prototypes. They are
  code and not a data file: a refit *is* a rule of the simulation, a line of data could name one but not make one; they
  name no item, so the core shared by the parts carries them everywhere; and a new data file would change the
  data's checksum and with it every replay. Sim.cpp asks `Player::perk()`; without refits every number is the same to
  the bit (the golden replays). What a kill sets off (arcs, blasts) happens after the step's hits and sets off nothing
  itself. A refit is only offered to a ship it is of use to (`PerkNeedE`: the coolant loop, say, only as a card and only
  where guns and shield want more than the generator gives). `--refits` compares the autopilot's flights with each of them.
- **Two pilots**: each their own gear, refits, armour and cards, one purse; everything holds 90 % more and comes denser.
  A pilot shot down comes back after 8 s with a third of the armour while the other flies.
- **Difficulty**: an expedition has one ship and no second try, so it takes 45 % of what a difficulty adds to Normal.
- **Seeds**: the map, the stretches, the cards, the goods and the incidents' luck come from the run's seed and the
  choices made, each from a stream of its own. The day's run takes the date's seed (another one than the survival
  flight's) on Normal. A replay keeps the stretch as "seed column place alert pilots" with refits and armour in its
  header and makes the mission again.
- **Putting a run aside**: `<user>/expedition.txt` is written after every decision and every stretch, never in flight:
  a run cut off in flight goes on from the map before it. It goes when the run ends. A file that is cut short, or
  names gear or places the data does not have, is not offered.
- **Score**: the flights' points; who arrives gets the credits left as points and a fifth on top. Lists of their own
  (`expedition_`, `expedition2_`, `expday_`), the day's best in the profile (`expday`).
- **Balance** (`--expedition SEED --runs N --mortal`: the autopilot as the first arcade pilot, a simple rule for the map
  and the cards, 120 runs each, 23.12.2026): it arrives in 100 % of the runs on Kadett, 92 % on Leicht, 50 % on Normal,
  20 % on Schwer, 8 % on Unmöglich, 1 % on Selbstmord and never on Zenit; two autopilots arrive in 62 % on Normal. A
  run that arrives is 13 minutes in the air. On Normal most are lost in columns 11 to 13. The other ships lie between
  48 and 83 % (each begins with its gun at the first ship's strength). The enemies of parts II and III shoot less, so
  their waves come denser (`PartPress`): 50 and 58 % on Normal, 15 % on Unmöglich.

## The other parts of the series (`src/Series.cpp`)

The parts' player folders lie side by side. At its start each part reads the others' `profile.txt` (or the copy
beside it) and `feats.txt`: an open boss rush or a `campaign_diff` counter means a campaign finished there. Nothing is
ever written into another part's folder; what is missing or damaged says nothing. Each part finished opens its paint
in the archive (`part:N` in `paints()`) and adds a fifth of the episode's start money to new campaigns, which the slot
screen and the choice of the episode say. The profile remembers it (`parts`), so it stays when the other part goes.
