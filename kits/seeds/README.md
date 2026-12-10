# kits/seeds: the seeds of the exam, encrypted

Issue #57; docs/decisions/ADR-041.md; docs/exam.md; `specfirst.exam.seeds`.

The seed of a dev, test or sealed kit is a secret, because gold can be rebuilt
from it (PLAN.md section 6.7). Here each seed is a file `<name>.age`: the seed
file encrypted in the age format (age-encryption.org/v1, ASCII armored) to the
public key `recipient` of `seeds.yaml`. `seeds.yaml` also gives each seed's
split, the SHA-256 of the plaintext seed, which a decrypted seed must match,
the kits of its set that the exam runs, and for a sealed seed the one freeze
it serves. All of it is written once: every exam of a seed runs the same
kits, and a sealed seed's kits run once; a sealed seed is no other seed of
the index.

The private key lives in the Actions secret `SPECFIRST_SEED_KEY` of the
protected environment `exam`, and in one copy the owner keeps away from the
machine the agents use; no plaintext seed is kept anywhere (`specfirst exam
encrypt --new`). The workflow `.github/workflows/exam.yml` opens a seed, in
its runner; its log gives counts only and its one artifact holds the round
records of the exam (docs/rounds/, issue #47). A contributor or an agent sees
scores, never a seed, a kit or gold.

Until the owner has made the key pair, `seeds.yaml` has `recipient: null` and
no seed, and the job says so and writes no kit (docs/exam.md, the owner's
steps).

This folder holds `README.md`, `seeds.yaml` and the `.age` files that
`seeds.yaml` lists, nothing else (`specfirst exam check`). No maintained file of
the repository holds a seed in plaintext or a private key: the same check, and
a unit test, read every one of them; `specfirst exam check --history`, the
job's first step, reads every blob of the history too.

The limit: the owner holds the key, so this keeps gold from agents and
contributors, not from the owner; a key file or a plaintext seed on the
machine the agents use would be theirs too, and so would the key on the
clipboard or in its history, an editor's files or a browser's saved session
(docs/exam.md, step 3, leaves none); and it trusts GitHub's hosted
runner, and the owner's own Windows session while steps 2 and 3 run
(docs/exam.md, "The limit, stated").
