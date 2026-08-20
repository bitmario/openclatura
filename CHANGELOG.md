# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- Corrected naming of neutral hydrogen halide components, which took the halide
  anion name: salts of `HCl` are now hydrochlorides, and an `HX` with no base to
  attach to is the parent hydride `chlorane`. The addition term requires a
  neutral molecular component as its base — an ion or a bare metal atom is no
  base, so `[Na+].Cl` is `sodium(1+) chlorane` and `[Na].Cl` is
  `sodium chlorane`, not `sodium hydrochloride`.
- Corrected citation order of salt components: cations first, parents next,
  anions and addition terms last (`ethanamine acetate`, no longer
  `acetate ethanamine`). The rank comes from the single-atom classifier's role
  when there is one and from the component's net charge otherwise, so
  polyatomic ions order like the single-atom vocabulary. Repeated ion and
  addition-term citations collect under a multiplying prefix (`piperazine
  dihydrochloride`, `magnesium diacetate`, `disodium sulfate`, `magnesium
  bis(2,2,2-trifluoroacetate)`) wherever they land in the sort order
  (`dicalcium dibromide diiodide`). A multiplying prefix on an ionic word is
  read back by balancing charge across the cited components, so it only
  collects when the cited structure is itself charge balanced:
  `[Na+].[Cl-].[Cl-]` stays `sodium chloride chloride`, because
  `sodium dichloride` reads back as Na2Cl2. Neutral hydrohalide addition
  terms are exempt — their multiplier counts literal `HX` components, so
  `CCN.Cl.Cl.[Na+]` is still `sodium(1+) ethanamine dihydrochloride`. Nor
  does a prefix collect when the prefixed word would spell a different
  structure — two `azanium` cations stay separate words (`diazanium` is the
  hydrazine cation) and so do repeated condensed oxoanions (`disulfate` and
  `diphosphate` are the pyro anions, not two discrete ones) — nor for
  multi-word names; repeat counts past the multiplier table stay separate
  words instead of failing the name.
- Charged single atoms no longer borrow neutral names. A mononuclear hydride
  one hydron away from neutral takes the hydron-adjusted ion name (P-73.2.2:
  `[NH4+].[Cl-]` is `azanium chloride`, `[Na+].[OH-]` is `sodium oxidanide`,
  where both previously misread as neutral `azane`/`oxidane`), a metal cation
  cited with no anion in the name takes an explicit charge number (P-73:
  `[Na+]` is `sodium(1+)`, which reads back as the cation rather than the
  atom), and a charge state with no charge-faithful name (`[Cl]`, `[O-2]`)
  stays unnamed instead of taking a wrong word — which also means a molecule
  containing such an atom now yields no name where it previously yielded a
  charge-lossy one.
- Closed the remaining charge-lossy borrows in the single-atom vocabulary.
  The bare metal word now requires a real cation (or the neutral atom in a
  fully neutral record): `[Na-]`, `[NaH]`, and `[Na].[Cl-]` stay unnamed
  where they previously all took `sodium`. The halide anion name requires
  exactly one negative charge (`[Cl-2]` no longer takes `chloride`), the
  neutral mononuclear hydride name requires the full hydrogen count (atomic
  `[O]` and the `[OH]` radical no longer read back as water), a bare single
  atom no longer counts as a base for a hydrohalide addition term
  (`[O].Cl` is not a hydrochloride), and a single charged atom outside the
  vocabulary never borrows the neutral parent word (`[CH3-].[Na+]` no longer
  names as `sodium methane`).
- A metal cation beside anions keeps its explicit charge number unless the
  bare word reads back faithfully. OPSIN scales anion mentions up to satisfy
  a bare metal word and rebalances explicit-charge words, so `[Mg+2].[Cl-]`
  (previously `magnesium chloride`, which reads back as MgCl2) and
  `[Na+].[Na+].[Cl-]` (previously `sodium sodium chloride`, which reads back
  as Na2Cl2) now stay unnamed, while `[Mg+].[Cl-]` is `magnesium(1+)
  chloride` and anion-excess records keep every bare-word mention as
  written.
- A partially deprotonated oxoacid no longer borrows the neutral acid name:
  `[K+].[O-]S(=O)(=O)O` (previously `potassium sulfuric acid`, which reads
  back neutral) stays unnamed, while fully deprotonated species keep their
  anion names and net-neutral zwitterionic drawings keep the acid name.

## [0.3.1] - 2026-08-14

### Changed

- Excluded the hosted website bundle, bundled Java runtime, and local lockfile
  from source distributions, reducing the archive size substantially.

### Fixed

- Replaced repository-relative README links with absolute GitHub URLs so the
  demo image and documentation links render correctly on PyPI.

## [0.3.0] - 2026-08-13

### Added

- Expanded retained fused-ring coverage with a substantially larger set of
  production templates, including `2H-1-benzothiopyran`.
- Added regression coverage for retained fused parents and their derivatives.
- Added a project demo and published QM9, PubChem, and ZINC22 round-trip
  coverage results to the README.

### Changed

- Reorganized parser resources as package data and split tests into unit and
  round-trip suites.
- Simplified retained-ring lookup and audit reconstruction around the expanded
  template data.

### Fixed

- Corrected indicated-hydrogen handling for oxo-substituted xanthene systems.
- Corrected amino, ammonio, and aminium selection for charged nitrogen groups,
  including zwitterions.
- Corrected spiro assembly when parent and side components contribute
  substituents or suffixes, preventing duplicated or separately rendered terms.
- Fixed retained fused-parent recognition and related QM9 naming regressions.

## [0.2.1] - 2026-08-09

### Added

- Added an OPSIN-free reconstruction audit with relative and parent-level
  stereochemistry checks.
- Added chain stems through 1,000 atoms and reverse stem lookup.
- Expanded retained parent, retained substituent, heterocycle, spiro, bridged,
  and skeletal-replacement coverage.
- Added skeletal replacement prefixes for magnesium, calcium, lithium, sodium,
  and potassium.

### Changed

- Made parent selection structural and independent of input atom order.
- Introduced unique-locant elision and a lighter naming pipeline.
- Extended the audit and rule tables to cover the names emitted by the naming
  engine more consistently.

### Fixed

- Corrected numerous stereochemistry, spiro, hydrazone, retained-parent,
  hypervalent-center, and prefix-assembly edge cases.
- Fixed QM9 naming regressions and retained-ring derivative handling.

## [0.2.0] - 2026-07-24

### Added

- Added the project website.
- Expanded substituent support for retained ring systems.

### Changed

- Simplified graph handling and removed unused naming classes.
- Improved naming throughput by approximately twofold.

### Fixed

- Corrected retained-ring graph definitions and updated amide test expectations
  for the revised nomenclature.

## [0.1.5] - 2026-07-22

### Added

- Added direct naming from existing RDKit molecule objects.
- Added recursive subgraph naming and structured rendered-substituent results.

### Fixed

- Removed unnecessary parentheses from substituent names without
  stereodescriptors.
- Made rendered substituent names immutable to prevent accidental mutation.

## [0.1.4] - 2026-07-20

### Added

- Expanded retained fused-heterocycle and derivative support, including
  phenazine, phenanthroline, acridine, carbazole, purine, indazole, and xanthene
  systems.
- Added contribution guidance and CI verification tests.

### Changed

- Optimized retained fused-system normalization.

### Fixed

- Improved RDKit normalization idempotence and hydrogen assignment.

## [0.1.3] - 2026-07-16

### Changed

- Updated the documentation and citation details.
- Marked the project as beta.

## [0.1.2] - 2026-07-03

### Changed

- Added diagnostics when normalized and input SMILES differ.
- Limited OPSIN error suppression so unexpected failures remain visible.

## [0.1.1] - 2026-07-01

### Added

- Added typed naming results, batch naming, a CLI, and optional OPSIN
  round-trip verification.
- Added natural-language descriptions and atom-level trace metadata.
- Added the FastAPI service, Docker support, and container CI checks.
- Added fuzz, dataset, golden-output, and RDKit compatibility tests.
- Expanded naming support for charges, spiro systems, stereochemistry, nitrogen
  functional groups, and retained biphenyl names.

### Changed

- Renamed the package to OpenClatura and adopted a `src` layout.
- Made OPSIN integration tolerate unavailable Java installations.

## [0.1.0] - 2026-05-08

### Added

- Initial deterministic IUPAC name generation from molecular structures.

[Unreleased]: https://github.com/lamalab-org/openclatura/compare/v0.3.1...HEAD
[0.3.1]: https://github.com/lamalab-org/openclatura/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/lamalab-org/openclatura/compare/v0.2.1...v0.3.0
[0.2.1]: https://github.com/lamalab-org/openclatura/compare/db7d1d4...7ed75cb
[0.2.0]: https://github.com/lamalab-org/openclatura/compare/8fe914e...db7d1d4
[0.1.5]: https://github.com/lamalab-org/openclatura/compare/4ee2ffb...8fe914e
[0.1.4]: https://github.com/lamalab-org/openclatura/compare/ba56a80...4ee2ffb
[0.1.3]: https://github.com/lamalab-org/openclatura/compare/4eba115...ba56a80
[0.1.2]: https://github.com/lamalab-org/openclatura/compare/1b0db76...4eba115
[0.1.1]: https://github.com/lamalab-org/openclatura/compare/0e86ce6...1b0db76
[0.1.0]: https://github.com/lamalab-org/openclatura/commit/0e86ce6
