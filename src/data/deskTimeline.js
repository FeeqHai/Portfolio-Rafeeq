/** Which drawing shows when: [name, how many ticks it is held]. Drawings: s = asleep, w = waking up, t = typing. */
export const FPS = 18;
export const SLEEP = [["s0", 6], ["s1", 3], ["s2", 3], ["s3", 3], ["s4", 3], ["s5", 6], ["s4", 3], ["s3", 3], ["s2", 3], ["s1", 3]];
export const WAKE = [["w0", 3], ["w1", 2], ["w2", 2], ["w3", 9], ["w4", 6], ["w5", 2], ["w6", 2], ["w5", 2], ["w6", 2], ["w7", 5], ["w8", 4]];
export const DRAG_AT = 3; // the step of WAKE at which the page starts dragging the character away
/** Nobody is looking any more: heavy eyes, a nod, and down on the keyboard. */
export const DOZE = [["t6", 5], ["w8", 9], ["w7", 7], ["w8", 6], ["w7", 9], ["w1", 4]];
export const HELLO = [["t8", 4], ["t9", 5], ["t10", 18], ["t9", 3], ["t8", 3]];
const pair = (a, b, times) => Array.from({ length: times }, () => [[a, 3], [b, 3]]).flat();
export const TYPE = [
  ...pair("t0", "t1", 3), ...pair("t2", "t3", 3), ...pair("t4", "t5", 3), ["t6", 3], ...pair("t1", "t0", 3),
  ...pair("t3", "t2", 2), ["t7", 3], ...pair("t2", "t3", 2), ...pair("t4", "t5", 4), ["t8", 14], ...pair("t0", "t1", 4), ["t6", 3], ...pair("t3", "t2", 3), ...HELLO,
];
export const STILL = "t10";
/** Size of the sleep bubble for each drawing. It pops as soon as he stirs. */
export const breath = (name) => (name[0] === "s" ? 0.35 + 0.13 * Number(name[1]) : 0);
