# Kits

One folder per kit (PLAN.md section 8).

- A kit of real data or real documents (tiers B and C) holds a manifest,
  `kit.yaml`, a README, and the files of our own that its manifest names:
  `gold/exceptions.yaml`, with the classified differences from the kit's
  references (PLAN.md section 4.8; it may be a list of files, one per part of
  a work package, ADR-044 decision 6), one layout per output that is built
  as a grid (PLAN.md section 7.4), and, where `build.own_project` names one,
  a yamaa project of our own and its specifications in `gold/adam/`, run
  after the kit's pinned project for data the reference ADaM lacks (its
  datasets have no reference ADaM; ADR-044 decision 5). The kit's
  data and documents stay in the fetch cache and are assembled into
  `build/kits/<id>/` by `specfirst kit assemble <id>`, each checked against
  its pinned SHA-256. `cdiscpilot01` is the first.
  Its manifest says which output each of its outputs is: `family` (a table
  family of the catalog, or `custom:<slug>`) and, where the output has one,
  a `variant` key on the axes `subset`, `population`, `period`, `cut` and
  `component` (`specfirst.outputid`; issue #38, ADR-033). Outputs that
  differ only in `component` are the layouts of one delivered table and
  travel together: `specfirst kit cut <id> --outputs ID...` refuses a cut
  that takes some of them. `design.features` states the features of the
  study's design, which a default of the house may depend on (`design` is
  the design record of the kit, ADR-030).
- Small generated fixtures (tier A) may be committed here with their data.
  There is none yet.
- A generated kit (tier A) is written by `specfirst gen kit` or `gen kits`
  into a folder outside the repository. Its manifest is a `kit.yaml` of
  format 1 (`specfirst.gen.kits`; docs/state/gen.md has the tree), not the
  format of a kit of real data. The seed of a dev, test or sealed kit is a
  secret, because gold can be rebuilt from it: it comes from a file outside
  every checkout, and no kit holds it. Such a seed file holds at least 128
  bits of randomness, because the repository names a seen kit by the
  SHA-256 of "<seed>/kit-<n>" (`kits/seen.yaml`, ADR-041), and a short or
  guessable seed could be found from that hash. Make one with
  `python3 -c "import secrets; print(secrets.token_hex(32))" > FILE`;
  `specfirst gen seen add` refuses a seed file of fewer than 32 characters.

A test and the gate of real-1 look for study data and study documents in
git (`specfirst.kit.tracked_data_problems`). They fail on: any file other
than `kit.yaml`, `README.md` and the named files of our own in a kit folder
of tier B or C; a file with
the suffix of a data or document format (Parquet, XPT, CSV, PDF and so on);
a Define-XML or other ODM file, which is an XML document whose root element
is `ODM`, in UTF-8 or UTF-16, under any name; and a file that is byte for
byte one a kit manifest or `third_party/sources.yaml` pins, under any name.
They cannot see a document that was retyped, compressed, or converted to
another format or encoding.
