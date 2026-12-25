# The playable room: a guide to the code

**Work in progress.** The room is not on the live site yet, and the street outside the door is not built yet.

## The big idea

The room looks 3D, but the page does not run any 3D. It works in two steps:

1. **Python scripts in Blender** build the room and the character, then save pictures of them: one empty room, plus small cut-outs of the character in 18 poses and of the things that move.
2. **The website** puts those pictures on top of each other and swaps them 12 times a second, like a flip book. When you point at something, it picks a different picture.

## Tech stack

| Part | Tools |
| --- | --- |
| Website | React 19, Vite 7, React Router 7, Tailwind CSS 4, plain CSS, JavaScript |
| 3D pictures | Python 3.13, Blender 5.3 as a Python library (`bpy`), NumPy, Pillow |
| Page checks | Playwright (opens the page like a visitor would) |
| Hosting of the live site | GitHub Pages, published by GitHub Actions |

## Run the website

1. Install [Node.js 24](https://nodejs.org).
2. Open this project's main folder (the one with `package.json`) in VS Code.
3. Choose **Terminal > New Terminal** and type:

```sh
npm ci
npm run dev
```

`npm ci` downloads the libraries and is only needed the first time. Open the address that `npm run dev` prints. Press `Ctrl+C` in the terminal to stop.

You do **not** need Python or Blender for this. The finished pictures are already in `src/assets/room`.

## Website files (in `src/`)

Start with `data/room.js`, then read `components/Room.jsx`.

| File | What it does |
| --- | --- |
| `data/room.js` | The settings: where each clickable thing is, which page it opens, which pictures it uses, the words on the LED sign, and how long each picture is held |
| `components/Room.jsx` | The room itself: loads the pictures, shows the loading circle, plays the character, and reacts to pointing and clicking |
| `components/LedSign.jsx` | The green LED sign. Every letter is drawn as small lights on a canvas |
| `components/PopCat.jsx` | The face on the TV that opens its mouth |
| `styles/home.css` | The look of the room, name tags, lights off, loading circle and phone layout |
| `pages/Home.jsx` | The home page: shows the room and the "street isn't open yet" card |
| `pages/Playground.jsx` | The popcat counter and the character's clips |
| `pages/Journey.jsx`, `data/education.jsx` | The Experience & Education page and its content |
| `App.jsx` | Which web address shows which page |

`components/DeskBuddy.jsx`, `data/deskTimeline.js` and `assets/buddy/desk.*` belong to an earlier home page idea. The room doesn't use them.

### Easy things to try

- Change the words on the sign: edit `WORDS` in `src/data/room.js`. A new letter must also be added to `LETTERS` in `LedSign.jsx`.
- Change how fast the character moves: edit `FPS` in the same file.

## 3D files (in `room-art/3d-room/`)

| File | What it does |
| --- | --- |
| `roomfilm2.py` | The main one: builds the whole room and saves every picture |
| `furniture.py` | Desk, lamp, ergonomic chair, monitor, keyboard and more |
| `props.py` | Laptop stand, microphone, speakers and other small things, and where they stand on the desk |
| `seatpose.py` | The character's 18 poses on the chair |
| `kit.py` | Small helpers the others use, such as "make a box", "make a light" and "take a picture" |
| `pack2.py` | Improves the colours and turns the pictures into small WebP files for the website |
| `street.py` | An early picture of the street outside the door |
| `parts.py`, `propsheet.py` | Test pictures of the furniture on its own |
| `tex.html`, `sky.py` and the `.png` files | The flat pictures inside the room, such as the certificates and the view from the window |

## Character files (in `room-art/character/`)

| File | What it does |
| --- | --- |
| `chibi.py` | The character: body, head, hair, face, and how it bends |
| `outfits/` | One file for each outfit. The room uses `grey_hoodie.py` |
| `clips/` | One file for each animation, such as `happy.py` and `sulk.py` |
| `anim.py` | Plays a clip and saves it as a GIF and a video |
| `toon.py` | The 2D cartoon look |

The other files there are helpers for older clips.

## Make the 3D pictures again (optional)

This is slow, and it is only needed after changing the 3D files. It was run on Linux with Python 3.13. From the main folder:

```sh
pip install bpy==5.3.1 numpy pillow
mkdir -p room-art/renders
python room-art/3d-room/roomfilm2.py room-art/renders 15 4 base,idle
```

This makes two small, rough test pictures. The numbers are the size in percent and the quality. For the real ones, use `100`, a higher quality number and `all`, then run `python room-art/3d-room/pack2.py room-art/renders src/assets/room`.

## Check the page (optional)

With Playwright installed (`npm install -g playwright`, then `npx playwright install chromium`), run `npm run build` and `npm run preview`. In a second terminal, run `node room-art/page-checks/check-room.cjs`. It points at everything in the room, clicks the links, and saves screenshots in `room-art/page-checks/pictures`.
