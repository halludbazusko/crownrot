# Crownrot

A dark fantasy, 3D pixel-art, bullet-heaven roguelite in Godot 4.8. **All four maps are built**: ten minutes each in
the Forgotten Kingdom, the Cursed Forest, the Ashen Wasteland and the Ancient Abyss, ending with the Hollow King, the
Mother of Thorns, the Ashen Colossus and the God Beneath, all in one run with one life.

![Combat in the Forgotten Kingdom](docs/screens/04_mid_run.png)
![The Mother of Thorns](docs/screens/11_mother_phase_three.png)
![The Ashen Colossus](docs/screens/16_colossus_phase_three.png)
![The God Beneath](docs/screens/19_god_phase_two.png)

## Play

Double-click `Play.bat`. It looks for Godot 4.8 on the PATH and in the winget folder; otherwise set the `GODOT`
variable to the full path of the executable. You can also open the folder in the Godot editor and press F5.
There is no exported `.exe` yet: that needs Godot's export templates.

| Action | Keyboard and mouse | Gamepad |
|---|---|---|
| Move | WASD or arrows | Left stick |
| Camera | Mouse, wheel to zoom | Right stick |
| Dodge | Space or Shift | A or RB |
| Choose a card | 1 2 3, or click | Stick and A |
| Draw new cards | R | Y |
| Show stats | Tab | Back |
| Pause | Esc | Start |

Weapons fire on their own. Red on the ground, or a red projectile, is always something that hurts you.
In the forest, red thorns hurt and green pods help: walk into a pod and its cloud harms everything but you.
In the wasteland, yellow metal always burns. The seams in the ground redden before they flood. Touch a cold bell to freeze
what is near it and put the fire out.
In the abyss, floor that is marked red is about to be gone. Lure the horde onto it. Inside the blue ring of a lit lamp the
floor holds, nothing drags you, and the Eye cannot see you, but each lamp burns down while you shelter there.

## Where things are

| Path | What |
|---|---|
| `data/*.json` | Weapons, relics, boons, synergies, enemies, waves, bosses, maps and balance numbers |
| `scripts/` | Game code, by system |
| `shaders/` | Pixel pass, characters, environment, VFX, UI grade |
| `tools/` | Scripts that generate every model, texture, font, icon and sound |
| `docs/DESIGN.md` | Design and technical direction |
| `docs/DEVLOG.md` | What works, how it was tested, known issues |
| `docs/TODO.md` | What comes next |
| `docs/ASSETS.md` | Where every asset comes from |
