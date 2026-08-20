"""Round-trip tests for salts and addition compounds.

A neutral ``Cl`` component is hydrogen chloride, not the chloride anion, so a
hydrochloride must be named ``... hydrochloride`` and not ``... chloride``.
The distinction only shows up on the way back: OPSIN reads ``chloride`` as
``[Cl-]``, which no longer matches the structure that was named.  These cases
therefore use :func:`roundtrip_smiles_charge_strict`, which compares charges as
written rather than standardizing them away.

Salt names are also multi-word and their words carry multiplying prefixes, so
the round-trip doubles as a check that the assembled name parses at all: a bare
``dihydrochloride`` does not.
"""

import pytest

from roundtrip.roundtrip_helpers import roundtrip_smiles_charge_strict, roundtrip_smiles_charge_strict_batched

# Neutral HX beside a base: the addition-compound term.
HYDROHALIDES = [
    "CCN.Cl",
    "CCN.Br",
    "CCN.I",
    "CCN.F",
    "CCN.Cl.Br",
    "C1CCNCC1.Cl",
    "c1ccccc1N.Cl",
    "CN(C)CCc1ccccc1.Cl",
    "CC(=O)O.Cl",
    "O.Cl",
]

# Neutral HX with no base to attach to: the parent hydride.  An ion is no
# base, and neither is a bare metal atom; a metal cation beside no anion takes
# its explicit charge so the name reads back as the cation, not the atom.
HYDRIDES = [
    "Cl",
    "Br",
    "F",
    "I",
    "Cl.Cl",
    "Cl.Cl.Cl",
    "[Na+].Cl",
    "[Na].Cl",
    "[Ca].Cl.Cl",
]

# Anions keep the anion name and must not become hydrohalides; an ion is no
# base, so an HX beside one stays the hydride.  Polyatomic anions rank and
# order exactly like the single-atom ones.
ANIONS = [
    "[Cl-]",
    "[Br-]",
    "[Cl-].[Cl-]",
    "[Cl-].Cl",
    "CCN.[Cl-]",
    "CC[NH3+].[Cl-]",
    "[Na+].[Cl-]",
    "[K+].[Br-]",
    "CC(=O)[O-].[Na+]",
    "CC[NH3+].CC(=O)[O-]",
]

# Charged hydride atoms take the hydron-adjusted ion name (P-73.2.2), never
# the neutral hydride word, and cations cited with no anion in the name take
# an explicit charge number (P-73).
IONS_BY_CHARGE = [
    "[NH4+]",
    "[NH2-]",
    "[OH-]",
    "[NH4+].[Cl-]",
    "[Na+].[OH-]",
    "[Na+]",
    "[Ca+2]",
    "[Na+].[Na+]",
    "[K+].[K+].[Na+]",
    # A balanced record with an unconventional cation charge keeps the
    # explicit number: the bare word "magnesium" would read back as Mg(2+).
    "[Mg+].[Cl-]",
]

# Repeated components collected under a multiplying prefix.
MULTIPLIED = [
    "CCN.Cl.Cl",
    "CCN.Cl.Cl.Cl",
    "C1CNCCN1.Cl.Cl",
    "OC(=O)c1ccccc1N.Cl.Cl",
    "[Ca+2].[Cl-].[Cl-]",
    "[Mg+2].[Cl-].[Cl-]",
    "[Mg+2].CC(=O)[O-].CC(=O)[O-]",
    "[Na+].[Na+].[O-]S(=O)(=O)[O-]",
    "[Ca+2].CS(=O)(=O)[O-].CS(=O)(=O)[O-]",
    "[Mg+2].FC(F)(F)C(=O)[O-].FC(F)(F)C(=O)[O-]",
    # Anion citations merge wherever they land in the sort order.
    "[Ca+2].[Ca+2].[Br-].[Br-].[I-].[I-]",
    "[Na+].[Na+].[Na+].[Br-].[Br-].[Br-]",
    # A multiplied word is read back by balancing charge across the cited
    # components, so an unbalanced record must cite each one separately:
    # "sodium dichloride" reads back as Na2Cl2, not NaCl2.  With the anions
    # in excess every bare-word mention is kept as written.
    "[Na+].[Cl-].[Cl-]",
    "[Na+].[Na+].[Cl-].[Cl-].[Cl-]",
    "[Br-].[Br-].[I-]",
    "[I-].[I-].[Br-]",
    # Neutral HX terms still merge in an unbalanced record: their multiplier
    # counts literal HCl components, which charge balancing cannot skew.
    "CCN.Cl.Cl.[Na+]",
    # "dinitrate" reads back as two discrete nitrates, not a condensed anion.
    "[Mg+2].[O-][N+](=O)[O-].[O-][N+](=O)[O-]",
    # Nor may a condensed-anion name take a multiplier: "disulfate" is the
    # pyro anion and "diphosphate" the pyrophosphate, not two discrete ones.
    "[Ca+2].[Ca+2].[O-]S(=O)(=O)[O-].[O-]S(=O)(=O)[O-]",
    "[Na+].[Na+].[Na+].[Na+].[Na+].[Na+].[O-]P(=O)([O-])[O-].[O-]P(=O)([O-])[O-]",
    "[Na+].[Na+].[Na+].[Na+].[O-]C(=O)[O-].[O-]C(=O)[O-]",
    # A prefix that would spell a different structure is never merged:
    # "diazanium" is the hydrazine cation, so azanium stays two words.
    "[NH4+].[NH4+].[O-]S(=O)(=O)[O-]",
]

# Polycarboxylate salts: a multiply charged anion repeated beside a multiply
# charged cation, which is where the multiplying prefix and the enclosing-mark
# form have to agree with each other and with the real stoichiometry.
POLYCARBOXYLATES = [
    # Citrate, 3-, against every supported cation charge.
    "[Na+].[Na+].[Na+].C(C(=O)[O-])C(CC(=O)[O-])(C(=O)[O-])O",
    "[K+].[K+].[K+].C(C(=O)[O-])C(CC(=O)[O-])(C(=O)[O-])O",
    "[Ca+2].[Ca+2].[Ca+2].C(C(=O)[O-])C(CC(=O)[O-])(C(=O)[O-])O.C(C(=O)[O-])C(CC(=O)[O-])(C(=O)[O-])O",
    "C(C(=O)[O-])C(CC(=O)[O-])(C(=O)[O-])O.C(C(=O)[O-])C(CC(=O)[O-])(C(=O)[O-])O.[Mg+2].[Mg+2].[Mg+2]",
    # Partly neutralised citrate, and a balanced mix of both charge states.
    "[Na+].[Na+].C(C(=O)O)C(CC(=O)[O-])(C(=O)[O-])O",
    "[Ca+2].[Ca+2].[Ca+2].[Ca+2].[Ca+2].C(C(=O)[O-])C(CC(=O)[O-])(C(=O)[O-])O.C(C(=O)[O-])C(CC(=O)[O-])(C(=O)[O-])O.C(C(=O)O)C(CC(=O)[O-])(C(=O)[O-])O.C(C(=O)O)C(CC(=O)[O-])(C(=O)[O-])O",
    # Hydrates and a second salt beside the citrate: water is a parent
    # hydride, so it stays separate words ("dioxidane" is hydrogen peroxide).
    "[Na+].[Na+].[Na+].C(C(=O)[O-])C(CC(=O)[O-])(C(=O)[O-])O.O.O",
    "[Ca+2].[Ca+2].[Ca+2].C(C(=O)[O-])C(CC(=O)[O-])(C(=O)[O-])O.C(C(=O)[O-])C(CC(=O)[O-])(C(=O)[O-])O.O.O.O.O",
    "[Na+].[Na+].[Na+].C(C(=O)[O-])C(CC(=O)[O-])(C(=O)[O-])O.[Na+].[Cl-]",
    "C(C(=O)[O-])C(CC(=O)[O-])(C(=O)[O-])O.C(C(=O)[O-])C(CC(=O)[O-])(C(=O)[O-])O.[Mg+2].[Mg+2].[Mg+2].Cl.Cl",
    # Other polycarboxylates.
    "[Ca+2].OC(C(O)C(=O)[O-])C(=O)[O-]",
    "[K+].[K+].OC(C(O)C(=O)[O-])C(=O)[O-]",
    "[Ca+2].[O-]C(=O)C(=O)[O-]",
    "[Mg+2].[Mg+2].[O-]C(=O)CN(CC(=O)[O-])CCN(CC(=O)[O-])CC(=O)[O-]",
]

SMILES = [*HYDROHALIDES, *HYDRIDES, *ANIONS, *IONS_BY_CHARGE, *MULTIPLIED, *POLYCARBOXYLATES]


@pytest.mark.parametrize("smiles", SMILES)
def test_roundtrip(smiles):
    # Batched: the whole suite shares one OPSIN launch instead of paying a
    # JVM start-up per case.
    roundtrip_smiles_charge_strict_batched(SMILES, smiles)


def test_verify_with_opsin_code_path():
    # One case through the library's own OpsinCheck consumer path, which the
    # batched round-trip above intentionally bypasses.
    roundtrip_smiles_charge_strict("[Na+].[Cl-]")
