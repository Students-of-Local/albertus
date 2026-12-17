# Albertus

Open-source frontier scientific research, verified chemistry and biology modeling, autonomous `10x` hill-climbing, and algorithmic discovery skill suite for AI agents.

Named after **St. Albert the Great (Albertus Magnus)**, teacher of St. Thomas Aquinas and Patron Saint of Natural Scientists. Part of the [Students of Local](https://github.com/Students-of-Local) saint skill suite alongside [Hildegard (Creative)](https://github.com/Students-of-Local/hildegard), [Kolbe (Software & AI)](https://github.com/Students-of-Local/kolbe), [Dunstan (Physical & Hardware)](https://github.com/Students-of-Local/dunstan), [Ivo (Business & Law)](https://github.com/Students-of-Local/ivo), and [Aquinas (Academic)](https://github.com/Students-of-Local/aquinas).


## 1-Minute Install & Default Tooling (LSS / LSB / LSC)

```sh
npx skills add Students-of-Local/albertus
```

Or clone and verify offline:

```sh
git clone https://github.com/Students-of-Local/albertus.git && cd albertus && python3 tests/test_albertus.py
```

- **Model floor:** `DeepSeek-V4.1-Flash-1214` through frontier models (`<=3B` local models live in [project-90-public](https://github.com/Students-of-Local/project-90-public)).
- **Default tooling stack:** Use **LSS** ([local-studio-search](https://github.com/Students-of-Local/local-studio-search) / `lss`) for primary literature and dataset search, and **LSB / LSC** ([local-studio-use](https://github.com/Students-of-Local/local-studio-use)) for rendered figure/molecule inspection.
- **Cross-saint hops:** Software packaging/perf/ML pipelines -> [Kolbe (Software & AI)](https://github.com/Students-of-Local/kolbe); lab hardware/CAD -> [Dunstan (Physical & Hardware)](https://github.com/Students-of-Local/dunstan); scientific illustration/film -> [Hildegard (Creative)](https://github.com/Students-of-Local/hildegard); academic coursework/citations -> [Aquinas (Academic)](https://github.com/Students-of-Local/aquinas).

## Included Skills

| Skill | Purpose |
| --- | --- |
| [`albertus`](skills/albertus/SKILL.md) | Master frontier science router, empirical discipline, and zero-regression standards |
| [`albertus-chem`](skills/albertus-chem/SKILL.md) | Verified 2D arrow-pushing mechanisms and 3D CPK ball-and-stick molecular modeling |
| [`albertus-bio`](skills/albertus-bio/SKILL.md) | Verified biology, biochemistry, macromolecular, and anatomical modeling |
| [`albertus-hillclimb`](skills/albertus-hillclimb/SKILL.md) | Ceiling-first autonomous `10x` performance and inference hill-climbing |
| [`albertus-discovery`](skills/albertus-discovery/SKILL.md) | Frontier math, P-vs-NP / algorithmic research, formal verifiers, and zero-regression AARSI loops |
| [`albertus-tutor-pack`](skills/albertus-tutor-pack/SKILL.md) | Course slide/outline to offline HTML practice final, flashcards, Quizlet TSV, and 144-DPI verified PDF |

## Quick Verification

```bash
python3 tests/test_albertus.py
```

`scripts/verify_chem_step.py` checks elementary reaction atom balance, net charge balance, and valence sanity before any 2D mechanism diagram or 3D molecular render is generated.

## License

Apache-2.0. See [LICENSE](LICENSE).
