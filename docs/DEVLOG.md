# Development log

## 2026-12-29: two heroes, jumping, shorter maps, save and continue, readability

### Implemented and run in the game

- **Heroes**: the Lamplighter and the Magpie, each with a model, animations, starting weapon and trait. The Oathless gained a
  trait too. The Gloom Sickle, the Magpie's weapon, can now evolve into the Black Moon.
- **Jump** on Space, dodge on Shift. Clears enemy shots, roots, fissures, briars, metal, missing floor and the sweeping boss
  attacks. A shadow marks the landing spot.
- **Maps** last seven minutes instead of ten. Waves, events and experience are compressed with them.
- **Save and continue**: automatic, plus "Save and leave" in the pause menu.
- **Readability**: enemy shots drawn last with a black rim, and a red ring when close. Warnings darken the ground under them. The
  hero's own effects and lights get quieter as the screen fills, most of all around the hero. Fewer damage numbers, souls that
  lie together merge. New setting "Your own effects".

### How it was tested

| Check | Result |
|---|---|
| Five new games by the bot, normal health | One Lamplighter died late on map one; the other four reached map three at levels 74 to 83 |
| Those four, carried on from their map-three builds | All won in the end: three of them finished from their own save files. This was before the synergy fix below |
| Level at the end of map one, before and after shortening | 46, now 45 to 47 |
| Standing still before a boss attack, planted against hopping blindly for a minute | Colossus sweep 13 hits against 8, God's blade 9 against 5 |
| Continue from the menu, on map one and map four | Same build, level and time |
| "Abandon the oath", and winning | The save is removed |
| Closing the window mid-run | Saved at that second |
| 1080p, last map, full build, 200 extra enemies | 42 to 102 fps; the previous version 27 to 93 in the same scene |
| Magpie in the abyss after the synergy fix, from two builds | Won with a sturdy one, died five times with a Glass Crown one, which killed the Oathless twice as well |
| Standalone `.exe` (161 MB, 64-bit), copied to an empty folder | Starts and closes normally; all four maps play without errors; save, continue and abandon work. Not signed, not tried on a second computer |

### Problems found and fixed while testing

- Eclipse, Thermal Shock and Stormfire handed on damage that had already been multiplied by a critical hit, so chains of blasts
  grew without limit: one run counted 99 billion. A blast born of a blast now never grows.
- With a complete build the lights of dozens of explosions bleached the ground white.

### Known issues

- Not played by a person yet: feel of the jump, difficulty of the shorter maps, balance between the heroes.
- No complete run from a new game has been played since the synergy fix.
- With a full build and 200 extra enemies on the last map, 1080p drops to 42 fps on an RTX 4060. The previous version did no better.

## 2026-12-29: map four, the Ancient Abyss, and more healing

### Implemented and run in the game

- **Run**: the build carries from the wasteland into the abyss. Beating the God Beneath ends the run as a win, with its own
  ending, music and closing words. There is no fifth map.
- **Map**: a broken pavement over a sky. Floor that is marked and then gone, undertows, the Eye, twelve vigil lamps, and a face
  that swims under the ground.
- **Enemies**: nulling, drowned saint, cartwheel star, ocule, folded one, cantor and orrery warden, a "hollow" elite.
- **Boss**: The God Beneath. Entrance, four phases, thirteen attacks, an arena that loses pieces, a dark phase with a gaze to hide
  from, a white final phase, death, sunrise.
- **Audio**: 28 new sounds, 7 new pieces of music. **Codex**: seven creatures and one boss added.
- **Healing, all maps**: fallen enemies leave green embers about 1.9 times as often. Every boss also leaves one half way through
  each phase, besides the one between phases.
- **Vows, all maps**: a complete build used to be offered three identical "A Moment's Rest" cards at every level. It now gets
  small upgrades without a limit.
- **Readability, all maps**: the hero's orbs, blades and arcs thin out as the screen fills. Room-crossing attacks take turns.

### How it was tested

A bot plays the real game; balance runs have no graphics, visuals were checked by eye in screenshots.

| Check | Result |
|---|---|
| Healing embers, four bot games | 204 dropped, against about 108 expected at the old rate |
| Abyss and its boss with normal health, four carried builds | Three won, one died at 8:44. The God was made tougher after this |
| God Beneath alone on the final health and damage, three builds from those runs, two fights each | Five won in three to six minutes; one was still fighting when test time ran out |
| All four phases, every attack, death, sunrise, end screen | Seen |
| Wasteland to abyss crossing | Seen; new map swapped in within 0.4 s |
| Death in the abyss, then restart | Works: a fresh level 1 run on map one |
| The three earlier bosses after the shared changes | Fought again without errors; two won, one lost to the Colossus |
| 1080p, RTX 4060 and Ryzen 5 5600, last minute of the abyss with 300 extra enemies | 72 to 132 fps |
| God Beneath, all phases, 1080p | 150 to 286 fps |
| Fresh copy without cached files | Imports in 24 s and runs; only the known `clerk.fnt` messages |
| New game to the end, normal health (3) | One won all four maps. One died at 4:28 on map one, one to the Mother of Thorns at 12% |
| New game to the end, hero made unkillable (1) | All four bosses beaten, no script errors |

### Problems found and fixed while testing

- The God had about four times too much health: a fight would have taken around twenty minutes.
- Falling through the floor could take almost all health. It now takes 28% of the maximum.
- Dodging the God's clap led straight into its bolts. It now has more warning, a narrower lane and gaps.
- Weapon shares on the end screen could add up to more than 100%.
- The mouse did nothing on the codex, character and statistics pages. Tabs, entries and Return now take clicks.

### Known issues

- **Nobody has played or listened to the abyss by hand yet.** Difficulty and sound levels are estimates.
- With five evolved weapons and a full horde the screen is clearer than before but still very busy.
- Armour is subtracted from every hit, so a build that stacks it barely notices small hits.

### New test hooks

`--set=map:3`, `phase:1` to `phase:3`, `every:<seconds>` for the log, `atk:<name>` for one of the God's attacks. A probe run writes
`boss<map>.json` when a boss wakes, and `build:<file>` loads it.

## 2026-12-29: map three, the Ashen Wasteland

### Implemented and run in the game

- **Run**: the build carries from the forest into the wasteland. After the Colossus the run ends as a win, because map
  four is not built.
- **Map**: six landmarks, seams that flood with metal, pools and runnels, falling stones, nine cold bells.
- **Enemies**: cinderling, stakebound, ash kite, ash lamprey, stoker, ladle-priest and walking crucible, a "molten" elite.
- **Boss**: The Ashen Colossus. Entrance, three phases, hands that can be hurt, the Pour, death, own music and health bar.
- **Audio**: 15 new sounds, 6 new music stems. **Codex**: seven creatures and one boss added.
- **All maps**: friendly effects thin out more when the screen is full; enemies in front of the hero go sheer; the healing
  pickup is green instead of enemy red and heals at least 14%; souls past the pickup limit are kept.

### How it was tested

A bot plays the real game; balance runs have no graphics, visuals were checked by eye in screenshots.

| Check | Result |
|---|---|
| Wasteland's ten minutes, four builds carried out of the forest | Two died, at 7:37 and 8:43. One reached the boss; one was alive at 9:01 when test time ran out |
| Colossus alone, same four builds | Two won in about three and a half minutes, two died |
| New game to the end, normal health (3) | None won: died at 8:09 on map one, to the Mother, and at 6:23 in the wasteland |
| New game to the end, hero made unkillable (1) | All three bosses beaten, victory screen, no script errors |
| Death in the wasteland and to the Colossus, then restart and return to menu | Works: a fresh level 1 run on map one, or the menu |
| Maps one and two after the shared changes | Looked over in screenshots early and late; no errors |
| Fresh copy without cached files | Imports in 20 s and runs; only the known `clerk.fnt` messages |
| Every Colossus attack in each phase, death, aftermath, end screen | Seen |
| Forest to wasteland crossing | Seen; new map swapped in within 0.5 s |
| 1080p, RTX 4060 and Ryzen 5 5600, last seconds of the wasteland with 200 extra enemies | 89 to 148 fps; 98 to 115 with the seams flooding |
| Colossus, phase three | 193 to 220 fps |

### Problems found and fixed while testing

- The crossing's text ran into the next map's title.
- Total damage counted the horde that falls when a boss wakes, so weapon shares on the end screen came out near zero.

### Known issues

- **Nobody has played or listened to any map by hand yet.**
- With five evolved weapons and a full horde the screen is clearer than before but still very busy.
- The bot has not yet won a whole three-map run with normal health, so the full thirty minutes may be too hard.

### New test hooks

`--set=map:2`, `at:x,z`, `calm`, `tide:<seconds>` and `atk:<name>`, which forces one Colossus attack.
`clear` as a `--do` action drops all `--set` hooks, so a restart behaves as it would for a player.

## 2026-12-29: map two, the Cursed Forest

### Implemented and run in the game

- **Run**: beating the Hollow King now gives a bequest (three cards, Epic or better), half the missing health, and a
  crossing to the forest. Build, level and score carry on. After the Mother the run ends, because map three is not built.
- **Map**: The Cursed Forest. Five landmarks, canopy light shafts, falling leaves. Red briars wound and slow; rolling
  tears them out and fire burns them. Green rotpods burst when touched and harm everything but the hero.
- **Enemies**: briarling, woodsman, sporecap, stag, moth, hexen and old growth, plus a "thorned" elite. Ten wave stages,
  eighteen scripted events.
- **Boss**: The Mother of Thorns, asleep on the map from the first second. Entrance, nine attacks, three phases, own
  arena, health bar, music and death.
- **Audio**: 8 new sounds and 6 new music stems. **Codex**: seven creatures and one boss added, portraits reframed.
- **Readability, both maps**: friendly effects thin out as the screen fills, constant hits no longer turn enemies solid
  white, and a gold marker shows the hero in the busiest moments.

### How it was tested

A bot plays the real game. Balance runs have no graphics, so they go faster; visuals and frame rate were checked in
separate runs with graphics, and screenshots by eye.

| Check | Result |
|---|---|
| Complete runs through both maps on the final balance (4) | All cleared map one. Two won, one died to the Mother, one died at 6:47 in the forest |
| Forest only, from four saved real builds, same balance | Two won, one died to the Mother, one ran out of test time with her at 17% |
| Map one alone, during tuning | Four runs died there, at 4:04, 5:18, 5:20 and 8:33 |
| Mother of Thorns | All three phases, death and end screen seen. About two to three minutes with a carried build |
| 1080p, RTX 4060 and Ryzen 5 5600, last minute of the forest with 240 extra enemies | 67 to 113 fps, mostly 85 to 93 |
| Crossing | New map swapped in within 0.6 s, hidden behind the curtain |
| Briars and pods | Logged in a copy: 30 patches burned, 4 torn out by rolling, pods burst |
| Death in the forest and restart | Works |
| Fresh copy without cached files | Imports in about 26 s and runs |

### Problems found and fixed while testing

- The Ring of Embers boon would have vanished at the crossing.
- Oath-Plate and Cracked Censer described themselves as extra projectiles.
- Codex portraits were drawn as white squares, and the page ran at 28 fps. It now runs at about 180.
- The forest was easier than the end of map one. Its enemies are now tougher from the start and come faster.

### Known issues

- **Nobody has played or listened to either map by hand yet.** Difficulty and sound levels are estimates.
- The bot takes little damage in the first four minutes of the forest, so that stretch may feel gentle.
- Balance beyond a build carried out of map one has not been looked at.
- Gamepad controls are untested on a real pad, and performance is known on one machine only.

### New test hooks

`--set=map:1` starts in the forest, `phase:1` or `phase:2` pushes the boss into a later phase, and `build:<file>` starts
from a build that a real run saved at the crossing (`build.json` in its `--out` folder). `--headless` works for balance runs.

## 2026-12-28: first vertical slice

### Implemented and run in the game

- **Run**: 10-minute timer, ten wave stages, seventeen scripted events, elites, a director that adds or eases pressure,
  boss at 10:00, death and victory screens, restart, return to menu.
- **Hero**: The Oathless. Movement, dodge with invulnerability, orbit camera, scenery that fades when it hides the hero.
- **Map**: The Forgotten Kingdom, with an authored landmark layout, mist, braziers, wind and dynamic light.
- **Enemies**: levy, skeleton, hound, gloamwing, chanter, knight and brute, each with its own behaviour.
- **Weapons**: 17 across sword, fire, lightning, ice, dark, holy and arcane, plus 6 evolutions.
- **Builds**: 16 relics, 11 boons, 10 synergies, six rarities, always three cards, two redraws.
- **VFX**: 10 explosion and 11 impact recipes, ribbons, beams, ground marks, telegraphs, damage numbers.
- **Boss**: The Hollow King. Entrance, ten moves, three phases, own health bar and music, death sequence.
- **Interface**: HUD, menu, character page, codex, statistics, settings, pause. Three original fonts, 63 icons.
- **Audio**: 50 sound effects and 7 looping music stems that build with the danger.

### How it was tested

All testing was automated: a bot plays the real game, and screenshots were checked by eye.

| Check | Result |
|---|---|
| Full runs on the current balance | See "Final runs" below |
| Boss fight | All three phases, death and victory seen; about two minutes with a normal build |
| 1080p on an RTX 4060 and Ryzen 5 5600 | Mostly 118 to 147 fps with about 290 enemies alive; the lowest reading was 79 |
| Menus, cards, pause, settings, restart | Driven with simulated clicks and keys |
| Saved statistics and settings | Survive a restart (tested in a separate profile) |
| Fresh copy without cached files | Imports in about 13 s and runs |

#### Final runs

Bot playthroughs of the full ten minutes and the boss, each with a different random build:

| Batch | Result |
|---|---|
| Seeds 1, 2, 4, 5 | One win; deaths at 7:41, 7:41 and 5:25 |
| Seeds 5, 6, 7 | Three wins, level 46 to 51 (seed 7 ran out of test time at first and won when repeated) |
| Boss only, one mid-strength build, three times | One win, two deaths |

So four of the seven full runs were won. No script errors in any of them.

### Problems found and fixed while testing

- The boss became permanently immune after its first phase change.
- The run was far too easy: enemy health, contact damage, XP curve and three weapons were retuned.
- A ruined wall could hide the hero completely.
- The boss's blade waves were blue, which broke the rule that everything dangerous is red.
- Grass never reacted to the hero, because the position was not sent to the shader.
- Levelling up on the killing blow opened a card choice over the victory screen and resumed the run.
- Cards said "+0.3 projectiles"; they now state the chance.

### Known issues

- **Nobody has played it by hand yet.** The bot dodges well but does not judge feel, so difficulty is an estimate.
- **Nobody has listened to it yet.** Levels, clipping and loop points were measured, not heard.
- Gamepad controls are mapped but untested on a real pad.
- Performance is only known on the one machine above.
- With five evolved weapons the screen gets very bright; Bloom, Particle density and VFX quality reduce it.
- Godot prints "resources still in use at exit" when closing. It has no effect on play.
- The first import prints two errors about `clerk.fnt`, because the default UI font loads before it is imported.

### Not built

At the time: maps two to four and their bosses, a second character, and a packaged `.exe`.

### Test hooks

    godot --path . res://scenes/game.tscn -- --probe --out=<folder> --bot --shots=5,10 --quit=12 --set=time:300 --set=horde:200

`--set` also takes `weapons`, `wlevel`, `relics`, `level`, `seed`, `god`, `bosshp`, `kill`, `win`, `draft` and
`opt.<setting>`. Probe runs never write to the player's save or settings unless `--saves` is given.
