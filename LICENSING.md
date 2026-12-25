# Чиє що тут · Which licence covers what

Цей репозиторій - копія [juv4uk/rattle](https://github.com/juv4uk/rattle), форка
[anthropics/rattle](https://github.com/anthropics/rattle). Кожен матеріал лишається
під власною ліцензією.

**Під [ВОЛЬНОСТЯМИ](LICENSE-VOLNOSTI)** (`LicenseRef-VOLNOSTI`) - лише ці файли,
автор - [AHAPXICT](https://github.com/juv4uk):

- `.github/workflows/rattle-experiments.yml`
- `.github/workflows/rattle-release.yml`
- `.github/workflows/anu-check.yml`
- `.github/workflows/upstream-watch.yml`
- `.github/workflows/release-draft.yml`
- `.github/workflows/ataky.yml`
- усе в теці `ataky/`
- `experiments/proofs/addten/BUILD.bazel`
- `experiments/proofs/addten/src/lib.rt`
- `experiments/proofs/addten/proofs/Lib.antt`
- цей файл

**Під Apache License 2.0** ([LICENSE](LICENSE), [NOTICE](NOTICE)) - усе інше, зокрема:

- весь код Rattle, Copyright 2026 Anthropic PBC;
- `experiments/proofs/maxproof/` - зроблено за `tests/programs/separate/a`,
  Copyright 2026 Anthropic PBC, і `experiments/proofs/lie/`, що повторює ту саму
  функцію;
- `.github/scripts/bootstrap_half.py` - перероблено з
  [Open Rattle](https://github.com/openrattleorg/rattle), і
  `.github/workflows/rattle-bootstrap.yml`;
- `.github/workflows/rattle-quick.yml` - швидка збірка: кроки підготовки взято з
  `rattle-bootstrap.yml`, тому теж Apache-2.0.

## Звідки взято · Provenance

| що | джерело | ревізія |
|---|---|---|
| код Rattle | <https://github.com/anthropics/rattle>, Copyright 2026 Anthropic PBC, Apache-2.0 | [`3237c1496`](https://github.com/anthropics/rattle/commit/3237c1496bb7566637d2bacf51c67d8c984d4e56) |
| усе, що додано у форку | <https://github.com/juv4uk/rattle> | до [`964c98a00`](https://github.com/juv4uk/rattle/commit/964c98a009c6a0d360878e6400a96a7dd45be063) |
| `bootstrap_half.py` | <https://github.com/openrattleorg/rattle>, файл `.github/scripts/bootstrap_half.py`, Apache-2.0 | ревізію, з якої перероблено, у файлі не записано |

`rattle-bootstrap.yml` має близько третини спільних рядків з
`.github/workflows/bootstrap.yml` того самого Open Rattle, тому теж лишається під
Apache-2.0.

---

This repository is a copy of juv4uk/rattle, a fork of anthropics/rattle. Only the
files listed above are under VOLNOSTI; everything else stays under the Apache
License 2.0 with its original notices, including the material from Anthropic PBC
and from Open Rattle.
