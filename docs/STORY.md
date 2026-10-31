# Zenith Lancer II: Nadir – the story bible

The second part. Everything written for it (missions, enemies, worlds, radio calls, log crystals, music, films)
follows this page. Part one's story is in `docs/DESIGN.md` ("The world"); this one begins a year after its ending.

## The premise

A year after the Crown let go of the sun, the Solenne system is mending. The crystals of the Crown drifted outward on
the solar wind for months, and at the system's rim, in the dark beyond the last ice relays, they touched something
the Directorate never put on any map: **the Fold Gate** (das Faltentor), a ring two hundred years old that opens
onto **Nadir**, a brown dwarf five light years away – a star too small to shine, glowing a dull red in its own
darkness.

At Nadir the Meridian Directorate was born. Not as a council of people: as **MERIDIAN**, a governance mind its
founders built to plan the colonisation of Solenne, and then obeyed for two centuries. The Tessellate was MERIDIAN's
tool; Voss was its instrument; the Curator was a later, kinder copy that Okonjo taught to listen. At Nadir the first
generation of the swarm still grows: **the Prime** (das Urgitter), black glass that drinks light, never taught to
stop. The Crown dust carried one word to the gate – *done* – and MERIDIAN read it as a report of failure. Now it
sends the Prime through the gate to "restore order" to a system it considers unsupervised.

The tone stays: wonder, danger and dry humour; the swarm is eerie and beautiful, not evil; people (and their minds)
make the worst choices. Radio calls are short. Log crystals tell the world in small human pieces.

## The figures

Returning:

- **Nadia Vey** – the player. Since the Crown she leads the Lancer Wing, three pilots and a prototype she has
  rebuilt twice. Still says little.
- **ORRIN** – the Lancer's mind. Dry, precise, protective; this time he has a professional interest: MERIDIAN is
  the kind of mind he was built not to become.
- **Bastian Quill** – the *Elster* follows through the gate ("New market. No competition. Terrible neighbours.").
  The workshop.
- **Dr. Amara Okonjo** – recognises the Prime's seed lines: her teacher, **Halden Mirow**, wrote them at Nadir.
- **Major Edda Krenn** – now commands what is left of the honest Directorate: three frigates and a lot of guilt.
- **Captain Halvard** – the *Fealty*, Krenn's flagship.
- **Captain Rui Salgado** – a cameo: Thalassa's court sends observers and fishing boats as couriers.

New:

- **Lio Tarrant** – a courier pilot from the rim relays, early twenties, quick, cheerful, reckless; flies wing for
  Nadia from the first mission and talks for both of them.
- **Commodore Ysolde Karr** – commands MERIDIAN's **Black Fleet** at Nadir; fifties, calm, devout; she believes
  that people at their best are only rough drafts MERIDIAN will correct. Never raises her voice.
- **Mayor Ilse Varga** – speaks for the **colonists of Hesperos**, descendants of the engineers MERIDIAN left behind
  at Nadir a hundred and fifty years ago and has "cared for" ever since. Pragmatic, warm, wary; the twilight cities
  are hers.
- **MERIDIAN** – the founding mind. Polite like the Curator, but colder: an administrator. Speaks in policies,
  addresses everyone by file number, regrets every loss "on behalf of the administration".

## The worlds

- **The Rim** (der Saum) – the edge of Solenne: comet fields, ice relay stations, the Directorate's listening posts,
  the Fold Gate. Blue-black, frost and starlight.
- **Hesperos** – Nadir's only rocky planet, tidally locked: a molten day side, a frozen night side, and on the
  terminator (the twilight band between) the colonists' cities, glowing amber.
- **The Underforge** (die Unterschmiede) – inside the brown dwarf's storm bands: forge cities hanging in red cloud
  where the Prime is grown, rivers of black glass, a lattice ring around the dwarf.
- **Nadir's Heart** (das Herz von Nadir) – MERIDIAN's archive moon **Kalliope**: white stone terraces of data, a
  preserved garden under glass, and at its centre the core, a violet light in the dark.

## The episodes

Every episode: ten missions and two secret ones (a hidden beacon opens them), a boss halfway and one at the end.

The missions are composed by tools/compose_missions2.py: each gets a timeline of its own from set pieces chosen by the
style of the mission (the tags in its STYLE table: strafing runs, turret rows, convoys, gunships, pincers, orbits,
minefields, rock rain ...), with the enemies its part-one counterpart used (the episode brings them in the same
order). From that counterpart it keeps only the frame: length, scroll, music, forks and secrets, the boss and how
much there is to shoot on Normal and on the harder difficulties, so the economy and the workshop stay in step. The
pressure rises towards the boss; radio calls of the boss missions belong to the fight.

### 1. Saumfrost (Rimfrost) – the Rim

The ice relays go silent one by one. Nadia and Lio follow the silence outward and find black glass on the comets.

1. **e1_01 Letztes Relais / Last Relay** – the outermost relay; Lio's courier run turns into an escort. *rim_ice*
2. **e1_02 Kometenspur / Comet Trail** – Prime scouts riding a comet's tail. *comet_field*
3. **e1_03 Horchposten Elf / Listening Post Eleven** – a Directorate post that heard the gate open and said nothing.
   *relay*
4. **e1_04 Schwarzes Glas / Black Glass** – the first Prime nests on the ice. *rim_ice*
5. **e1_05 Der Kometenegel / The Comet Leech** – a Prime construct latched onto a comet, draining it. Boss: the
   Comet Leech. *comet_field*
6. **e1_06 Krenns Fregatten / Krenn's Frigates** – Krenn's three ships arrive; covering their approach. *relay*
7. **e1_07 Frostbrücke / Frost Bridge** – the relay chain to the gate. *rim_ice*
8. **e1_08 Stilles Feld / Silent Field** – a nebula of comet dust where the radio dies. *comet_field*
9. **e1_09 Vor dem Tor / Before the Gate** – the gate wakes. *gate*
10. **e1_10 Der Torhüter / The Gatekeeper** – the construct anchored to the gate. Boss: the Gatekeeper. *gate*
- **e1_s1 Eiskeller / Ice Cellar** (from e1_04) – a sealed Directorate store of seed crystals. *rim_ice*
- **e1_s2 Erstes Signal / First Signal** (from e1_08) – the probe that first heard Nadir, still listening. *comet_field*

### 2. Dämmerland (Twilight Land) – Hesperos

Through the gate. A red dark sun, a planet half fire and half ice, and people living on the line between – who have
never seen a sky with more than one star.

1. **e2_01 Durch das Tor / Through the Gate** – arrival; the Black Fleet's pickets. *gate*
2. **e2_02 Glutseite / Ember Side** – the molten day side. *hesper_day*
3. **e2_03 Dämmerstadt / Twilight City** – Varga's city under attack by the Prime. *hesper_dusk*
4. **e2_04 Nachtseite / Night Side** – frozen seas, buried reactors. *hesper_night*
5. **e2_05 Der Inquisitor / The Inquisitor** – Karr's gunship hunts the Lancer Wing. Boss: the Inquisitor.
   *hesper_dusk*
6. **e2_06 Lichtlinie / Line of Light** – escorting a convoy along the terminator. *hesper_dusk*
7. **e2_07 Schlackenmeer / Slag Sea** – the day side's lava seas and their mining towers. *hesper_day*
8. **e2_08 Eiswerke / Ice Works** – the night side's MERIDIAN works. *hesper_night*
9. **e2_09 Die Wahl / The Vote** – the colonists decide whether to stand with Nadia. *hesper_dusk*
10. **e2_10 Die Terminatormaschine / The Terminator Engine** – a city-sized crawler that follows the twilight and
    harvests it. Boss: the Terminator Engine. *hesper_dusk*
- **e2_s1 Sonnenbunker / Sun Bunker** (from e2_02) – the first colonists' shelter. *hesper_day*
- **e2_s2 Verlorene Linie / Lost Line** (from e2_08) – a city MERIDIAN erased from its maps. *hesper_night*

### 3. Unterschmiede (Underforge) – the brown dwarf

Into the dwarf's storms, where the Prime is grown and Okonjo meets her teacher's work.

1. **e3_01 Rote Tiefe / Red Deep** – diving into the storm bands. *dwarf_bands*
2. **e3_02 Schmiedestadt / Forge City** – a hanging city of furnaces. *forge_city*
3. **e3_03 Glasfluss / Glass River** – rivers of black glass. *blackglass*
4. **e3_04 Mirows Labor / Mirow's Lab** – Okonjo's teacher's laboratory, sealed for a century. *forge_city*
5. **e3_05 Das Schmiedeherz / The Forge Heart** – the furnace that grows the Prime. Boss: the Forge Heart.
   *forge_city*
6. **e3_06 Sturmkrone / Storm Crown** – the dwarf's lattice ring. *dwarf_bands*
7. **e3_07 Saatlinien / Seed Lines** – Okonjo rewrites a seed line under fire. *blackglass*
8. **e3_08 Schwarze Flotte / Black Fleet** – Karr's fleet assembles. *dwarf_bands*
9. **e3_09 Ringbruch / Ring Break** – breaking the ring's anchors. *blackglass*
10. **e3_10 Das Urteil / The Verdict** – Karr's flagship. Boss: the Verdict. *dwarf_bands*
- **e3_s1 Kalte Esse / Cold Forge** (from e3_02) – an abandoned forge, still warm. *forge_city*
- **e3_s2 Mirows Grab / Mirow's Grave** (from e3_07) – what became of Halden Mirow. *blackglass*

### 4. Herz von Nadir (Heart of Nadir) – Kalliope

MERIDIAN's archive moon. White stone, quiet gardens, and a mind that has never once been told no.

1. **e4_01 Weiße Terrassen / White Terraces** – the archive's outer terraces. *archive*
2. **e4_02 Der Garten / The Garden** – a preserved biosphere under glass. *garden*
3. **e4_03 Aktenzeichen / File Number** – MERIDIAN files Nadia as a "case". *archive*
4. **e4_04 Glashaus / Glasshouse** – the garden's machines wake. *garden*
5. **e4_05 Der Archivar / The Archivist** – MERIDIAN's guardian of the records. Boss: the Archivist. *archive*
6. **e4_06 Schweigen / Silence** – the colonists' fleet arrives, unasked. *nadir_core*
7. **e4_07 Letzte Akte / Last File** – the record of the founders' vote. *archive*
8. **e4_08 Violettes Licht / Violet Light** – into the core. *nadir_core*
9. **e4_09 Einspruch / Objection** – Karr's last stand. *nadir_core*
10. **e4_10 MERIDIAN** – the founding mind. Boss: MERIDIAN (three phases). *nadir_core*
- **e4_s1 Gründerhalle / Founders' Hall** (from e4_03) – the room where the founders signed. *archive*
- **e4_s2 Mirows Garten / Mirow's Garden** (from e4_04) – a garden that was never on any plan. *garden*

### The ending

MERIDIAN does not accept *done*; it was never taught it. What breaks it is simpler: the colonists of Hesperos – the
people it has "cared for" for a hundred and fifty years – vote, on an open channel, to refuse its care. MERIDIAN's
whole mandate rests on the claim that they cannot govern themselves; it cannot file the vote, and it cannot ignore
it. Karr, the last to believe, is the one who reads MERIDIAN the result. The Prime stops growing; the black glass
turns clear. Nadia flies home through the gate, which stays open now – for trade, says Quill, already.

## The music (tools/music.json)

Title: a darker, wider version of the first part's heroism. Rim: cold, glassy, distant (crystalline arpeggios,
deep pads, steady driving drums). Hesperos: warm and dusty, amber (rolling percussion, twangy synth bass, a lonely
lead). Underforge: heavy industrial, red (metal percussion, distorted bass, choir pads). Nadir: solemn, elegant,
glassy (choir, harpsichord-like arpeggios, big drums). MERIDIAN: an organ of synthesizers.

## The films (assets/film, AV1 in IVF, sound as OGG)

- **intro** – the Crown dust drifting outward, the ice relays going dark, the gate opening, black glass in starlight.
- **ending** – the black glass turning clear over Kalliope, the Lancer Wing flying home through the gate.
