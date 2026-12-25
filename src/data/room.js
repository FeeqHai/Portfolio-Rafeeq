/** Everything in the room. Positions are fractions of the room picture: left, top, right, bottom. */
export const ROOM = { width: 1920, height: 1080 };
/** The rendered crops that are laid over the picture, by the first part of their name. */
export const CROPS = { // whole pixels of the picture, or they jog when they are swapped
  him: [576 / 1920, 357 / 1080, 1344 / 1920, 994 / 1080], wide: [499 / 1920, 324 / 1080, 1344 / 1920, 994 / 1080], bell: [1257 / 1920, 713 / 1080, 1536 / 1920, 1021 / 1080], cert: [1228 / 1920, 493 / 1080, 1655 / 1920, 665 / 1080], door: [1574 / 1920, 227 / 1080, 1920 / 1920, 918 / 1080],
};
/** Drawings that need the wide crop, because his hair reaches further out. */
export const WIDE = ["tv", "w2"];
/** `look` is the drawing he shows while someone points at the object; `frames` are the object's own moving pictures, null being the room as it is. */
export const OBJECTS = [
  { id: "playground", label: "Playground", to: "/playground", area: [0.17, 0.535, 0.325, 0.82], tag: [0.252, 0.532], look: "tv" },
  { id: "projects", label: "Projects", to: "/projects", area: [0.5, 0.515, 0.688, 0.83], tag: [0.645, 0.828], below: true, look: "type" },
  { id: "journey", label: "Experience & Education", to: "/journey", area: [0.655, 0.462, 0.845, 0.6], tag: [0.75, 0.597], below: true, look: "cert", frames: ["cert1", "cert2", "cert2", "cert1", null, "cert3", "cert4", "cert4", "cert3", null] },
  { id: "about", label: "About me", to: "/about", area: [0.655, 0.62, 0.87, 0.935], tag: [0.818, 0.845], look: "gym", frames: ["bell1", "bell2", "bell2", "bell1"] },
  { id: "outside", label: "Go outside", area: [0.842, 0.225, 0.985, 0.83], tag: [0.897, 0.25], look: "door", frames: ["door1", "door2"], hold: true },
];
export const HIM = [0.325, 0.37, 0.5, 0.88];
/** The middle of the loading circle: his sleeping face. */
export const ASLEEP = [0.425, 0.565];
/** What a phone looks at while he types. */
export const DESK_VIEW = 0.545;
/** Both switch the lights. He hides the lamp until he is at the desk. */
export const LAMP = [0.385, 0.5, 0.445, 0.69];
export const WINDOW = [0.03, 0.25, 0.148, 0.52];
/** The dark glass of the LED sign, and what runs across it. */
export const SIGN = [0.6126, 0.3898, 0.815, 0.4474];
export const WORDS = ["nerd", "gymrat", "learner"];
export const TV = [345 / 1920, 591 / 1080, 625 / 1920, 755.5 / 1080];
export const FACES = ["idle", "blink", "s0", "s2", "s4", "w0", "w1", "w2", "w4", "tv", "cert", "gym", "door", "r1", "r2", "r3", "t2", "t3"];
/** Drawings at the desk, with his back to the visitor. He rolls there through r1, r2 and r3, and back the same way. */
export const AT_DESK = ["type", "t2", "t3"];
export const ROLL_TICKS = 2;

/** What he does: [drawing, how many ticks it is held]. Drawings at the desk make him roll there first. */
export const FPS = 12;
export const CLIPS = {
  sleep: [["s0", 5], ["s2", 4], ["s4", 6], ["s2", 4]],
  wake: [["w0", 3], ["w1", 2], ["w2", 9], ["w4", 6], ["blink", 2], ["idle", 14]],
  idle: [["idle", 34], ["blink", 2], ["idle", 26], ["blink", 2], ["idle", 14],
    ["t2", 6], ["t3", 2], ["t2", 2], ["t3", 2], ["t2", 2], ["t3", 2], ["t2", 7], ["t3", 2], ["t2", 2], ["t3", 2], ["t2", 2], ["t3", 2], ["t2", 10], ["t3", 2], ["t2", 2], ["t3", 2], ["t2", 6]],
  poke: [["w2", 8], ["blink", 2], ["idle", 16]],
  doze: [["blink", 8], ["idle", 4], ["blink", 10], ["w1", 5]],
};
