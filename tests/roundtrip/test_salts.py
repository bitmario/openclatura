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

from roundtrip.roundtrip_helpers import roundtrip_smiles_charge_strict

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
    "[Br-].[Br-].[I-]",
    "[I-].[I-].[Br-]",
    # A prefix that would spell a different structure is never merged:
    # "diazanium" is the hydrazine cation, so azanium stays two words.
    "[NH4+].[NH4+].[O-]S(=O)(=O)[O-]",
]

SMILES = [*HYDROHALIDES, *HYDRIDES, *ANIONS, *IONS_BY_CHARGE, *MULTIPLIED]


@pytest.mark.parametrize("smiles", SMILES)
def test_roundtrip(smiles):
    roundtrip_smiles_charge_strict(smiles)


def test_has_smiles():
    if not SMILES:
        pytest.skip("No SMILES literals found.")
