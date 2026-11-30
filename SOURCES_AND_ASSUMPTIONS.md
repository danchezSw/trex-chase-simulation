# Fact sheet: I Simulated 100 People Running From a T. Rex

All outcome numbers come from [sim.py](sim.py) (results in `sim_results.json`).
Run it again with `python sim.py`.

## Published facts used in the script

| Script | Fact | Source |
|---|---|---|
| T04, T43 | Sue: 40.5 ft (12.3 m) long, 13 ft (~4 m) tall at the hip | [Field Museum, "How well do you know SUE?"](https://www.fieldmuseum.org/blog/how-well-do-you-know-sue) |
| T05 | Adult T. rex ~6,000–8,000 kg; Sue perhaps ~9,500 kg | Hutchinson et al. 2011, PLoS ONE ([PMC3192160](https://pmc.ncbi.nlm.nih.gov/articles/PMC3192160)) |
| T06, T37 | Tyrannosaur skulls gave binocular fields of 45–60°, the tyrannosaurid trend reaching broader overlap than a modern hawk; Stevens was prompted by doubting the "stand still" movie scene | Stevens 2006, J. Vertebrate Paleontology 26:321 ([BioOne](https://complete.bioone.org/journals/journal-of-vertebrate-paleontology/volume-26/issue-2/0272-4634(2006)26[321:BVITD]2.0.CO;2/BINOCULAR-VISION-IN-THEROPOD-DINOSAURS/10.1671/0272-4634(2006)26[321:BVITD]2.0.CO;2.full)); [Science News Explores](https://www.snexplores.org/article/supersight-dino-king) |
| T07 | Tyrannosaurid olfactory bulbs significantly larger than predicted from body mass | Zelenitsky et al. 2009, Proc. R. Soc. B 276:667 ([PMC2660930](https://pmc.ncbi.nlm.nih.gov/articles/PMC2660930)) |
| T12 | Published top-speed estimates range ~5–15 m/s | Sellers et al. 2017, PeerJ 5:e3420 (introduction) ([PMC5518979](https://pmc.ncbi.nlm.nih.gov/articles/PMC5518979/)) |
| T13 | Their model "peaks at a speed of 7.7 m/s" (27.7 km/h) for the high stress limit; conclusion: T. rex "was not mechanically capable of true running gaits"; model mass 7,207 kg | Sellers et al. 2017 (same) |
| T14 | Hutchinson: "Speeds of 11 m/s [25 mph] would be pushing it" | Coverage of Hutchinson & Garcia 2002, Nature 415:1018 ([Nature](https://www.nature.com/articles/415971a); [Physics Today](https://physicstoday.aip.org/news/how-fast-could-tyrannosaurus-rex-run)) |
| T15 | Preferred walking speed 1.28 m/s (range 0.80–1.64), i.e. ~4.6 km/h; the 2021 correction only fixed a figure reference | van Bijlert et al. 2021, R. Soc. Open Sci. 8:201441 ([PMC8059583](https://pmc.ncbi.nlm.nih.gov/articles/PMC8059583)); correction [PMC8292778](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8292778/) |
| T23 | The largest theropods' long legs reflect energy-efficient walking, not top speed | Dececchi et al. 2020, PLoS ONE ([PMC7220109](https://pmc.ncbi.nlm.nih.gov/articles/PMC7220109)) |
| T31 | Dilution effect: a predator can attack one prey at a time, so each individual's risk falls with group size | [Britannica: animal social behaviour](https://www.britannica.com/topic/animal-social-behaviour/Aggregation-and-individual-protection); Lehtonen & Jaatinen 2016 ([Springer](https://link.springer.com/10.1007/s00265-016-2075-5)) |
| T40 | A 2007 model: a 45° turn would take T. rex one or two seconds | Hutchinson et al. 2007, J. Theoretical Biology, via [Live Science (2008)](https://www.livescience.com/1574-terrible-rex-slowpoke.html) |
| T41 | Tyrannosaurids: agility index about twice that of allosauroids of similar mass | Snively et al. 2019, PeerJ 7:e6432 ([PeerJ](https://peerj.com/articles/6432)) |
| T43 | A standard doorway is about 2 m tall | general building standard (US 80 in = 2.03 m) |
| T10 | 24 km/h starting sprint for an ordinary adult | same scenario assumption as the last video |

### Bonus round: more than one T. rex

| Script | Fact | Source |
|---|---|---|
| B02 | In Utah, at least four tyrannosaurs of one kind (*Teratophoneus*, a close relative of T. rex), from juvenile to adult, appear to have died together | Titus et al. 2021, PeerJ 9:e11013 ([PMC8061582](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8061582/)); [BLM press release](https://www.blm.gov/press-release/evidence-indicates-tyrannosaurs-may-not-have-been-solitary-species-after-all) |
| B03 | Some researchers read such bonebeds as social groups; others say the animals may only have gathered around dwindling resources, or the bones were washed together | [National Geographic, 2021](https://www.nationalgeographic.com/science/article/did-tyrannosaurs-live-in-groups-experts-discuss-new-fossil-clues) (Currie; Curry Rogers); Titus et al. 2021 taphonomy |
| B04 | There is no direct evidence of a T. rex pack | [National Geographic, 2021](https://www.nationalgeographic.com/science/article/did-tyrannosaurs-live-in-groups-experts-discuss-new-fossil-clues); [AMNH](https://www.amnh.org/explore/news-blogs/fossils-t-rex-hunting-habits) |

Bonus-round model: [sim_pack.py](sim_pack.py) (results in `pack_results.json`). Same crowd and rules; the T. rexes arrive together, each chases the nearest person on its own, or, in the "split up" variant, never the person another T. rex is already chasing.

## Model assumptions (labelled [ASSUME] in the script)

- Open, flat plain; no obstacles; time step 0.05 s; the hunt lasts 5 minutes.
- T. rex: top speed 5.0 / 7.7 / 11.0 m/s (18 / 28 / 40 km/h); reaches it with a 2.5 s time constant; turns at most 30°/s (sensitivity: 60°/s); senses everyone within 300 m, moving or not; goes after the nearest person; a tag happens within 2.5 m, then a 3 s pause and a standing restart.
- 100 adults: top speed Normal(6.0, 0.9) m/s clipped 3.5–9.0; reaction 0.8–3.0 s; hold top speed 6–14 s, then slow to a jog (45% of top speed, 1.8–4.0 m/s); start 25–200 m away.
- YOU: 60 m away, 6.67 m/s (24 km/h) for 8 s, then a 3 m/s (~11 km/h) jog; reaction 1.5 s.
- Getting away = more than 300 m from the T. rex (out of sight), reaching a doorway, or lasting 5 minutes.
- Doorway strategy: each person's door is 10–60 m away in a random direction; the T. rex cannot follow inside.
- Zigzag: when the T. rex is within 12 m, cut 75° for 0.8 s, alternating sides (also tested at 6 m and 4 m: no difference).
- Speculative variant: the T. rex chases for 30 s, then walks at 1.3 m/s for 30 s.
- 400 runs per configuration with different random crowds.

## Results (from sim_results.json)

One on one, 60 m head start:

| T. rex top speed | Caught after | You ran |
|---|---|---|
| 40 km/h | 14.8 s | 78 m |
| 28 km/h | 27.4 s | 134 m |
| 18 km/h | 65.7 s | 259 m |
| 18 km/h, tires after 30 s | never | — |

100 people, 5 minutes, share who got away (you in brackets):

| Strategy | 18 km/h | 28 km/h | 40 km/h |
|---|---|---|---|
| Run straight away | 95.6% (97.2) | 92.5% (92.2) | 90.1% (90.2) |
| Zigzag | 95.4% (98.2) | 92.4% (94.2) | 89.9% (90.8) |
| Get indoors | 99.5% (100) | 99.1% (100) | 98.8% (100) |
| Freeze | 67.5% (51.2) | 61.1% (41.2) | 55.8% (34.5) |

- Turning at 60°/s instead of 30°/s: no change in crowd survival.
- By top speed (28 km/h T. rex, running): slowest runners (<5 m/s) 89.5%, fastest (>7 m/s) 95.7%.
- Tagged people's average top speed 5.8 m/s vs 6.0 m/s for the whole crowd.

Bonus round (from pack_results.json), share who got away (you in brackets):

| T. rexes | 18 km/h, run | 28 km/h, run | 40 km/h, run | 28 km/h, teamwork | 28 km/h, doorways | 28 km/h, freeze |
|---|---|---|---|---|---|---|
| 1 | 95.6% (97.2) | 92.5% (92.2) | 90.1% (90.2) | — | 99.1% (100) | 61.1% (41.2) |
| 2 | 90.8% (94.2) | 83.7% (84.5) | 79.3% (76.8) | 82.6% (82.5) | 98.1% (100) | 28.8% (10.8) |
| 3 | 86.6% (88.0) | 76.6% (77.8) | 70.1% (66.0) | — | — | — |
| 5 | 82.0% (84.5) | 66.0% (67.8) | 55.7% (51.7) | 55.9% (53.8) | 95.8% (100) | 0.8% (0) |

- Tags per T. rex at 28 km/h: 7.5 / 8.1 / 7.8 / 6.8 for 1 / 2 / 3 / 5 T. rexes.
- Doorways, worst case (5 T. rexes at 40 km/h): 94.1% (you 97.2%).

## Honest limits

- The T. rex's real top speed and stamina are unknown; we bracket the published range instead of picking one number.
- No terrain, obstacles, crowds blocking each other, or panic behaviour; everyone uses the same strategy in a run.
- "Getting away" at 300 m is a rule we chose; a different sight range changes the numbers, not the ranking of strategies.
- The bonus round's group behaviour is invented for the experiment: nothing is known about how, or whether, tyrannosaurs hunted together.
- The simulation is a game of tag; nothing in the video shows violence.
