import assert from "node:assert/strict";
import test from "node:test";
import { withCover } from "../js/floors/desk-times.js";

const costs = { SWAP: 1, ROUND: 0.1 };

test("without a move the entire night costs the same", () => {
  const night = { mov: 4.2, th: 9, swaps: 0 };
  assert.deepEqual(withCover(night, costs), { fetch: 4.2, think: 9, saved: 0 });
});

test("cover replaces only the move wait; faxes and thinking still count", () => {
  const night = { mov: 7, th: 12, swaps: 2 };
  assert.deepEqual(withCover(night, costs), { fetch: 5.2, think: 12, saved: 1.8 });
});

test("a move still stops the office for a hand-off even with no faxes", () => {
  const night = { mov: 1, th: 12, swaps: 1 };
  const covered = withCover(night, costs);
  assert.equal(covered.fetch.toFixed(1), "0.1");
  assert.equal(covered.saved, 0.9);
});
