# areebajaved.github.io

Areeba Javed's portfolio. A static page with no build step: open `index.html` through any web server, or let GitHub Pages serve it.

## How it is made

One scroll moves one place forward. Nothing scrolls over a scene: a paper sign says where you are, paper tags name the things you can tap, and each thing opens in its own way.

| Place | Scene | What opens |
| --- | --- | --- |
| Main page | Old tree in a daisy meadow. Her name is on a paper banner that unrolls, scrolling turns the day into a golden evening, and the signpost is the menu | |
| About | Bookshop at dusk | Chalkboard, book, four volumes, letterbox |
| GigBid | Desk and letter cabinet | Letter, results in the cabinet, screens, how it works, what was wrong and how it was fixed |
| TrajectoryCoach | Desk under a tree, with an owl | Books, computer screen, hourglass, owl |
| Travel Itinerary Agent | Suitcases, balloons and a signpost | Suitcase, balloons, map, paper plane with the screens |
| Digital Mohalla | Mohalla lane | Truck, window with the screens, charpai |
| More projects | Shelf with nine objects | A card for each object, and a catalogue with a filter |
| Experience and skills | Autumn avenue | Letters from work, tray of tools |
| Education and leadership | Blossom path | Diploma, clapperboard, poster |
| Contact | Lake with lanterns | Three lanterns with painted logos: email opens the letter, LinkedIn and GitHub are links |

- **Areeba stands in front of every scene.** Her eyes follow the cursor and she blinks. Click her and she smiles.
- **`js/stage.js`** draws the scene in one WebGL shader. Next to each picture (`img/film/s1.webp`) there is a small grey map (`s1-a.webp`) with depth, plants, water, floating things and the grass in front of her, so leaves sway and the view shifts with the cursor.
- **`js/places.js`** moves from place to place, hangs the signs, places the tags, and opens and closes things.
- **`js/site.js`** runs the menu, screens, project cards, filter and copy button.
- **`css/tokens.css`** holds type and colours, **`css/site.css`** the top bar and basics, **`css/places.css`** the banner, signs, tags and bookshop, **`css/things.css`** everything that opens after the bookshop. Paper, book and object pictures are in `img/art/`.

Without WebGL the page shows a still of each scene (`img/film/still-*.webp`). With "reduce motion" switched on, nothing sways and scenes change at once.

## Changing things

- Words, links and projects: `index.html`.
- Where the things and their tags are: `THINGS` in `js/places.js`, and `SIGNS` for the paper signs. `wide` is for the normal picture, `tall` for the upright one that phones get (`s2p`, `s3p` and so on). Positions are pixels in the 1920 x 1080 picture.
- Scenes: `film/scenes.py`. Needs Python 3.13, `pip install bpy==5.3.1 opencv-python-headless pillow`, and `mkdir film/out film/web` first.

```
cd film
export PYTHONHASHSEED=0
python logos.py                      # only for s9: the logos painted on the lanterns
python rest.py draft s4 s4p          # quick look, out/s4-d.png (p is the upright picture)
python rest.py final s4 s4p          # full size, with the maps of what moves
python finish.py s4 s4p              # painted finish; writes web/s4.webp, s4-a.webp, still-s4.webp
python art2.py && python finish.py things   # the objects that open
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
