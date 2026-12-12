// The player's moves stay one at a time; only the pause for each move changes.
export function withCover({ mov, th, swaps }, { SWAP, ROUND }) {
  const saved = swaps * (SWAP - ROUND);
  return { fetch: mov - saved, think: th, saved };
}
