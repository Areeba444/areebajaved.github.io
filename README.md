# areebajaved.github.io

Areeba Javed's portfolio. A static page with no build step: open `index.html` through any web server, or let GitHub Pages serve it.

## How it is made

- **The main page** is an old tree in a daisy meadow. Her name is on a paper banner that unrolls from a branch, and scrolling turns the day into a golden evening. The signpost is the menu.
- **The About page** is a bookshop at dusk. The chalkboard, the book, the four volumes and the letterbox open when tapped.
- **Eight more scenes rendered in Blender** for the projects, experience, education and contact. They still use reading cards.
- **Areeba stands in front of every scene.** Her eyes follow the cursor and she blinks. Click her and she smiles.
- **`js/stage.js`** draws the scene in one WebGL shader. Next to each picture (`img/film/s1.webp`) there is a small grey map (`s1-a.webp`) with depth, plants, water, floating things and the grass in front of her, so leaves sway and the view shifts with the cursor.
- **`js/places.js`** runs the main and About pages: banner, evening light, falling leaves, and the things that open. Styles are in `css/places.css`, paper, book and board pictures in `img/art/`.
- **`js/site.js`** decides which scene belongs to the section on screen, places the labels in the scene, and runs the menu, screens, project filter and copy button.
- **`css/tokens.css`** holds type, spacing, radii and the accent colour of each scene. **`css/site.css`** is the layout.

Without WebGL the page shows a still of each scene (`img/film/still-*.webp`). With "reduce motion" switched on, nothing sways and scenes change at once.

## Changing things

- Words, links and projects: `index.html`.
- Where the signpost boards and the bookshop things are: `BOARDS` and `THINGS` in `js/places.js`. `wide` is for the normal picture, `tall` for the upright one that phones get (`s1p`, `sap`).
- Labels on objects in the scenes: `SPOTS` in `js/site.js` (positions are pixels in the 1920 x 1080 picture).
- Scenes: `film/scenes.py`. Needs Python 3.13 and `pip install bpy==5.3.1`; `mkdir film/out film/web` first.

```
cd film
python scenes.py draft s4            # quick look, out/s4-d.png
python scenes.py final s4            # full size, out/s4.png
python masks.py s4                   # what moves
python pack.py s4 && python towebp.py s4   # needs Pillow; writes web/s4.webp, s4-a.webp, still-s4.webp
```

The tree, the bookshop and the paper art have their own files (needs `pip install opencv-python-headless` for the painted finish):

```
cd film
export PYTHONHASHSEED=0              # so the day and evening trees have the same leaves
python oak.py draft s1               # names: s1 day, s1g evening, sa bookshop, and s1p, s1gp, sap for phones
python oak.py final s1               # full size, with the maps of what moves
python parch.py && python art.py     # old paper, banner, book, covers, chalkboard, envelope
python finish.py s1 art              # painted finish and web files
```
