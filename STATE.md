# Assault state
phase: complete
lock: none
2026-12-17T03:10:00+01:00

## Queue
- A1 anchors: done (wave1/a1-anchors)
- A2 Kircher correspondence: done
- A3 marginalia philology: done
- A4 people and libraries: done
- B1 corpus and ZL/IT disagreements: done (wave1/b1-corpus)
- B2 zodiac crib: done (wave1/b2-zodiac)
- B3 label catalog: done
- B4 label-image predictive test: done
- B5 section vocabulary profiles: done
- B6 line grammar: done
- B7 paragraph structure: done
- B8 neighbor dependence vs generators: done
- C1 Naibbe control corpus: done (wave1/c1-naibbe)
- C2 solver calibration on Naibbe control: done (gate for C3)
- C3 Voynich solver run: not applicable (C2 negative calibration)
- C4 discriminative feature battery: done
- C5 known-generator replication: done
- C6 transcription robustness: done
- D1 imaging inventory: done (wave1/d1-imaging)
- D2 ink and pigment anomalies: todo
- D3 page order: done
- D4 scribe attribution: done
- D5 pen mechanics pilot: done
- E1 statistical bounds: done
- E2 literature 2024-2026: done (wave1/e2-lit)
- E3 replication of key repo findings: done
- F1 decision matrix: todo
- F2 final report: todo

- B8 neighbor dependence vs generators: done
- B9 paragraph chaining: done
- C7 cipher-family anomaly test: done
- D2 ink and pigment anomalies (computational): done
- D5 pen mechanics pilot: done
- A5 archive request packets: done

## Driver rules
- Pick the first todo item whose dependencies are done; set it in_progress with a timestamp; on completion set done and append to PROGRESS.md.
- If an item is in_progress for more than 2 hours, mark it stale and retry once with a narrower prompt.
- C3 may only run if C2 cracked its Naibbe Latin control.
- From 2026-12-18 06:00 Europe/Ljubljana, stop new analyses and switch to F1/F2: synthesis, PDF, repo packaging.
