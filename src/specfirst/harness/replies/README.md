# The store of the API reader's answers

What the reader through the public API answered, by request
(docs/decisions/ADR-037.md, decisions 8 and 9; issue #53).

    <key>.json            one answer: {cache, key, request, response, response_sha256}
    rounds/<round>.json   the ledger of a kept round (specfirst.harness.ledger)

The key is the SHA-256 of the canonical request: the adapter version, the
API version, the number of the repeat and the body (model, system prompt,
messages, answer schema, parameters).

Rules, as for the store of ADR-009, decision 5:

- Append only. An entry is written once and never changed; a kept round is
  never written again. A new answer is a new file.
- Only answers on train kits and on kits of the gate seed lie here. Answers
  on a dev, test or sealed kit hold gold: they stay in a cache outside every
  checkout and are never a workflow artifact (ADR-016, decision 4).
- Nothing here is written by hand. `specfirst run round NAME --gate-kits
  "N ..." --live --cap USD --keep` writes the entries and the ledger of a
  round; the live job of `.github/workflows/reader.yml` runs it on a copy
  of this folder (a kept answer is replayed, not paid for again; a kept
  round name is refused) and uploads that copy as an artifact. A person
  copies it back here, where the files already present are the same
  bytes, and commits the new ones.
- `specfirst run replay` gives the outputs of every kept round again from
  these files and compares them with the hashes of the ledger, byte for
  byte, and holds each kept ledger whole (entries, failures, sums). CI runs
  it on every push to main or a track branch and on every pull request. It
  sends nothing.

The store is empty: no call to the API has been made (2026-12-07). A live
round needs the owner's key and an amount (docs/reader-api.md).
