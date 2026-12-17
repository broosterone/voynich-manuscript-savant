# Q54 data manifest

All files are inside wave15/q54/. Nothing outside was modified.

## Codex sources (fetched read-only on 2026-12-16, main branch)

Base: https://raw.githubusercontent.com/alxbouchard/voynich-research/main/

| local file | upstream path |
|---|---|
| src/commun.py | research/2026-12-08-message-ou-generateur/commun.py |
| src/essai.py | research/2026-12-08-message-ou-generateur/essai.py |
| src/modele_langue.py | research/2026-12-08-message-ou-generateur/modele_langue.py |
| src/decoupages.py | research/2026-12-13-autres-decoupages/decoupages.py |
| data/solverWork/solveur.cpp | research/2026-12-08-message-ou-generateur/solveur.cpp |

Referenced documents (not copied): docs/PISTES.md,
research/2026-12-13-autres-decoupages/{RAPPORT.md,PROTOCOLE.md,RESULTATS.json,BILAN.json,lancer.py},
research/2026-12-08-message-ou-generateur/{RAPPORT.md,PROTOCOLE.md,executer.py}.

## Local inputs (read-only)

| file | role |
|---|---|
| /home/one/.openclaw/workspace/tmp/voynich-2026-12-16/ZL3b-n.txt | Voynich transcription ZL |
| /home/one/.openclaw/workspace/tmp/voynich-2026-12-16/IT2a-n.txt | Voynich transcription IT |
| wave2/e1-bounds/data/latin_pg218.txt | Caesar BG I-IV (LM) |
| wave4/b7-paragraphs/data/caesar_gallic_wars_V-VIII_latin.txt | Caesar V-VIII (LM) |
| wave1/c1-naibbe/data/nathist_book16.txt | Pliny 16 (witness plaintext) |
| wave4/b7-paragraphs/data/augustine_confessiones_latin.txt | Augustine (witness plaintext) |

## Outputs

| file | content |
|---|---|
| data/cuts_audit.json | cut statistics (kept pieces, coverage, order-5 windows, 3 vs 2 agreement) |
| data/solverWork/latin.bin | order-5 Latin LM built from Caesar I-VIII (333,083 letters) |
| data/solver_*.json | solver runs (witness / Voynich / shuffled), see REPORT.md section 5.3 |
| data/hmm_*.json | HMM smoke run (not interpreted; gate failed) |
| data/log_*.txt | run logs |
