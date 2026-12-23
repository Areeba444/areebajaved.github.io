# Areeba Javed, portfolio

Live: https://areeba444.github.io/areebajaved.github.io/

An interactive portfolio with no build step. An autumn tree turns into a jacaranda wherever the cursor passes, and three of my AI agents can be run as plants that grow in the shape of how each agent works.

## Run it

Open `index.html` through any static server, for example `python -m http.server`.

## Files

| File | What it holds |
| --- | --- |
| `index.html` | All the words, links and sections |
| `css/site.css` | Colors, type and layout |
| `js/kit.js` | Renderer, light, leaf textures, bark |
| `js/opening.js` | The tree that changes season |
| `js/branches.js` | The three agent plants |
| `js/demos.js` | The rules behind each demo and the skills filter |
| `js/avenue.js`, `js/field.js`, `js/wipe.js` | Experience road, sunflower field, flower transitions |
| `js/areeba.js`, `js/character.js` | The character and her images |
| `js/main.js` | Scrolling, cursor and drawing loop |

Built with [three.js](https://threejs.org) r128 and the fonts Kalnia and Onest. It works without WebGL and respects reduced motion.
