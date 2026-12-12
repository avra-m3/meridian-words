// Written orders share the caption space with the PA. Only show one between recordings.
import { $ } from "../world.js";
import { choose } from "../hud.js";
import { speak } from "../narration.js";

export function slip(text) {
  const paper = $("caption"), heading = document.createElement("span");
  heading.className = "who"; heading.textContent = "[DISPATCH]";
  paper.replaceChildren(heading, text);
  paper.hidden = false;
  return paper;
}

export function opening(order, options, recording) {
  slip(order);
  choose([...options, ["Hear the briefing", async () => {
    await speak(recording);
    choose(options);
  }]]);
}

// The named stops are also announced when the slider moves by keyboard.
export function dial(paper, title, stops, initial, preview) {
  const label = document.createElement("label"), range = document.createElement("input");
  const readout = document.createElement("span");
  range.type = "range";
  range.min = 0; range.max = stops.length - 1; range.value = initial;
  range.setAttribute("aria-label", title);
  const show = () => {
    const i = range.valueAsNumber;
    range.setAttribute("aria-valuetext", stops[i]);
    readout.textContent = stops[i];
    preview?.(i);
  };
  range.addEventListener("input", show);
  label.append(title + ": ", range, " ", readout);
  paper.append(document.createElement("br"), label);
  show();
  return () => range.valueAsNumber;
}
