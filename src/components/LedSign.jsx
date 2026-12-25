import { useEffect, useRef } from "react";

/** The letters the sign needs, nine lights high with strokes two lights wide. */
const LETTERS = {
  A: ["..##..", ".####.", "##..##", "##..##", "######", "######", "##..##", "##..##", "##..##"],
  D: ["#####.", "######", "##..##", "##..##", "##..##", "##..##", "##..##", "######", "#####."],
  E: ["######", "######", "##....", "#####.", "#####.", "##....", "##....", "######", "######"],
  G: [".#####", "######", "##....", "##....", "##.###", "##.###", "##..##", "######", ".####."],
  L: ["##....", "##....", "##....", "##....", "##....", "##....", "##....", "######", "######"],
  M: ["##...##", "###.###", "#######", "#######", "##.#.##", "##...##", "##...##", "##...##", "##...##"],
  N: ["##...##", "###..##", "###..##", "####.##", "##.####", "##..###", "##..###", "##...##", "##...##"],
  R: ["#####.", "######", "##..##", "##..##", "#####.", "#####.", "##.##.", "##..##", "##..##"],
  T: ["######", "######", "..##..", "..##..", "..##..", "..##..", "..##..", "..##..", "..##.."],
  Y: ["##..##", "##..##", "##..##", ".####.", ".####.", "..##..", "..##..", "..##..", "..##.."],
  "*": ["......", "......", "..##..", ".####.", ".####.", "..##..", "......", "......", "......"],
  " ": Array(9).fill("..."),
};
const COLUMNS = 94, ROWS = 15, TOP = 3, SIZE = 12; // SIZE: canvas pixels for one light
const COLUMNS_PER_SECOND = 24;
const lettering = (text) => Array.from({ length: 9 }, (_, row) => [...text].map((letter) => LETTERS[letter][row]).join("."));
const strip = (words) => lettering(words.map((word) => `A ${word.toUpperCase()}  *  `).join(""));

/** One light, drawn once and then stamped. */
function light(color, core) {
  const dot = document.createElement("canvas"); dot.width = dot.height = SIZE;
  const context = dot.getContext("2d");
  context.fillStyle = color; context.beginPath(); context.arc(SIZE / 2, SIZE / 2, SIZE * 0.43, 0, 7); context.fill();
  if (core) { context.fillStyle = core; context.beginPath(); context.arc(SIZE / 2, SIZE / 2, SIZE * 0.2, 0, 7); context.fill(); }
  return dot;
}

/** A green LED sign with the words running through it and a chasing border. */
export default function LedSign({ words, running, style }) {
  const canvas = useRef(null);
  useEffect(() => {
    const context = canvas.current.getContext("2d");
    const lit = light("#35e85a", "#c9ffd0"), dim = light("#0f3b1c"), off = light("#12201a");
    const moving = strip(words), still = lettering(`A ${words[0].toUpperCase()}`);
    const edge = (column, row) => (row === 0 ? column : column === COLUMNS - 1 ? COLUMNS + row : row === ROWS - 1 ? 2 * COLUMNS + ROWS - column : 2 * COLUMNS + 2 * ROWS - row);
    function draw(step) {
      const text = running ? moving : still, wide = text[0].length, start = running ? step - 8 : -Math.floor((COLUMNS - wide) / 2);
      context.clearRect(0, 0, COLUMNS * SIZE, ROWS * SIZE);
      for (let row = 0; row < ROWS; row += 1) for (let column = 0; column < COLUMNS; column += 1) {
        const border = row === 0 || row === ROWS - 1 || column === 0 || column === COLUMNS - 1;
        let image = off;
        if (border) image = (((edge(column, row) - (step >> 1)) % 6) + 6) % 6 < 3 ? lit : dim;
        else if (row >= TOP && row < TOP + 9 && column > 1 && column < COLUMNS - 2) {
          const at = column + start;
          if (text[row - TOP][running ? ((at % wide) + wide) % wide : at] === "#") image = lit;
        }
        context.drawImage(image, column * SIZE, row * SIZE);
      }
    }
    draw(0);
    if (!running) return;
    let frame = 0, last = 0;
    const began = performance.now();
    function tick(now) {
      frame = requestAnimationFrame(tick);
      const step = Math.floor((Math.max(0, now - began) / 1000) * COLUMNS_PER_SECOND);
      if (step !== last) { last = step; draw(step); }
    }
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [words, running]);
  return <canvas ref={canvas} className="room-led" width={COLUMNS * SIZE} height={ROWS * SIZE} style={style} aria-hidden="true" />;
}
