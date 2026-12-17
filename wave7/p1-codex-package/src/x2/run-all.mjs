// Runs the three extensions and prints one JSON summary.
// Contribution to alxbouchard/voynich-research, extending
// research/2026-12-16-physique-de-la-plume/ (2026-12-16).
import { run as speed } from './ext-speed.mjs';
import { run as evaporation } from './ext-evaporation.mjs';
import { run as meniscus } from './ext-meniscus.mjs';
const out = { speed: speed(), evaporation: evaporation(), meniscus: meniscus() };
console.log(JSON.stringify(out, null, 2));
