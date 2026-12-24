# Чиє що тут · Which licence covers what

Цей репозиторій - копія [juv4uk/rattle](https://github.com/juv4uk/rattle), форка
[anthropics/rattle](https://github.com/anthropics/rattle). Кожен матеріал лишається
під власною ліцензією.

**Під [ВОЛЬНОСТЯМИ](LICENSE-VOLNOSTI)** (`LicenseRef-VOLNOSTI`) - лише ці файли,
автор - [AHAPXICT](https://github.com/juv4uk):

- `.github/workflows/rattle-experiments.yml`
- `.github/workflows/rattle-release.yml`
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
  `.github/workflows/rattle-bootstrap.yml`.

---

This repository is a copy of juv4uk/rattle, a fork of anthropics/rattle. Only the
files listed above are under VOLNOSTI; everything else stays under the Apache
License 2.0 with its original notices, including the material from Anthropic PBC
and from Open Rattle.
