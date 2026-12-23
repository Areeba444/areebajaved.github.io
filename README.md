# areebajaved.github.io

Areeba Javed's portfolio. A static page with no build step: open `index.html` through any web server, or let GitHub Pages serve it.

## How it is made

- **Nine scenes rendered in Blender.** One valley from morning to evening. The opening and the contact section share the lake; each main project has its own scene.
- **Areeba stands in front of every scene.** Her eyes follow the cursor and she blinks. Click her and she smiles.
- **`js/stage.js`** draws the scene in one WebGL shader. Next to each picture (`img/film/s1.webp`) there is a small grey map (`s1-a.webp`) with depth, plants, water, floating things and the grass in front of her, so leaves sway and the view shifts with the cursor.
- **`js/site.js`** decides which scene belongs to the section on screen, places the labels in the scene, and runs the menu, screens, project filter and copy button.
- **`css/tokens.css`** holds type, spacing, radii and the accent colour of each scene. **`css/site.css`** is the layout.

Without WebGL the page shows a still of each scene (`img/film/still-*.webp`). With "reduce motion" switched on, nothing sways and scenes change at once.

## Changing things

- Words, links and projects: `index.html`.
- Labels on objects in the scenes: `SPOTS` in `js/site.js` (positions are pixels in the 1920 x 1080 picture).
- Scenes: `film/scenes.py`. Needs Python 3.13 and `pip install bpy==5.3.1`; `mkdir film/out film/web` first.

```
cd film
python scenes.py draft s4            # quick look, out/s4-d.png
python scenes.py final s4            # full size, out/s4.png
python masks.py s4                   # what moves
python pack.py s4 && python towebp.py s4   # needs Pillow; writes web/s4.webp, s4-a.webp, still-s4.webp
```
