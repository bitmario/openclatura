"""Helpers for SMILES round-trip testing."""

from __future__ import annotations

import ast
import shutil
import subprocess
import tempfile
import warnings
from collections.abc import Iterable, Sequence
from functools import cache
from pathlib import Path

import pytest
from rdkit import Chem
from rdkit.Chem.MolStandardize import rdMolStandardize

from openclatura.namer import name_smiles
from openclatura.opsin_verify import verify_with_opsin
from openclatura.resonance_compare import canonical_smiles, equivalent_smiles

try:
    import py2opsin
except Exception:  # pragma: no cover - optional dependency
    py2opsin = None


def _java_available() -> bool:
    if shutil.which("java") is None:
        return False
    try:
        subprocess.run(
            ["java", "-version"],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except (subprocess.CalledProcessError, OSError):
        return False
    return True


_JAVA_AVAILABLE = _java_available()


normalizer = rdMolStandardize.Normalizer()
reionizer = rdMolStandardize.Reionizer()
uncharger = rdMolStandardize.Uncharger()
tautomer_enum = rdMolStandardize.TautomerEnumerator()


def standardize_and_canonicalize_tautomer(smi: str) -> str | None:
    mol = Chem.MolFromSmiles(smi)
    if mol is None:
        return None

    mol = rdMolStandardize.Cleanup(mol)
    mol = normalizer.normalize(mol)
    mol = reionizer.reionize(mol)
    mol = uncharger.uncharge(mol)
    mol = tautomer_enum.Canonicalize(mol)

    return Chem.MolToSmiles(mol, canonical=True)


def repo_root() -> Path:
    """Return the repository root by walking up to the directory containing pyproject.toml."""

    current = Path(__file__).resolve()
    for parent in current.parents:
        if (parent / "pyproject.toml").exists():
            return parent
    raise RuntimeError("Unable to locate repository root (no pyproject.toml found).")


ORIGINAL_TESTS_DIR = repo_root() / "tests"


def _string_literals_from_file(path: Path) -> Iterable[str]:
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(path))
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            yield node.value


def _is_candidate_smiles(text: str) -> bool:
    if not text or any(ch.isspace() for ch in text):
        return False
    if ":" in text or ";" in text or "$" in text:
        return False
    if text.startswith("http"):
        return False
    return True


def is_valid_smiles(text: str) -> bool:
    if not _is_candidate_smiles(text):
        return False
    mol = Chem.MolFromSmiles(text)
    return mol is not None


def extract_smiles_from_test_file(path: Path) -> list[str]:
    smiles_set: set[str] = set()
    for literal in _string_literals_from_file(path):
        if not is_valid_smiles(literal):
            continue
        canon = standardize_and_canonicalize_tautomer(literal)
        if canon:
            smiles_set.add(canon)
    return sorted(smiles_set)


def _opsin_smiles(name: str) -> str:
    """Return the SMILES OPSIN reads back from ``name``.

    py2opsin writes its input to a fixed file unless told otherwise, so each
    call gets its own directory — the same pattern as
    :func:`openclatura.opsin_verify.verify_with_opsin` — to keep parallel test
    runs from reading back each other's structures.
    """

    with tempfile.TemporaryDirectory(prefix="openclatura_opsin_") as tmpdir:
        result = py2opsin.py2opsin([name], tmp_fpath=str(Path(tmpdir) / "input.txt"))
    assert result and result[0]
    return result[0]


def _opsin_smiles_batch(names: Sequence[str]) -> list[str]:
    """Read many names back through one OPSIN launch, one SMILES per name.

    A batch pays the JVM start-up cost once instead of once per name;
    unparseable names come back as empty strings.
    """

    if not names:
        return []
    with tempfile.TemporaryDirectory(prefix="openclatura_opsin_") as tmpdir:
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message=r".*OPSIN raised the following error.*", category=RuntimeWarning)
            decoded = py2opsin.py2opsin(list(names), tmp_fpath=str(Path(tmpdir) / "input.txt"))
    return [smi if smi else "" for smi in decoded]


def _require_opsin() -> None:
    if py2opsin is None:
        pytest.skip("py2opsin is not available")
    if not _JAVA_AVAILABLE:
        pytest.skip("Java runtime not found (OPSIN requires Java)")


def roundtrip_smiles(smiles: str) -> None:
    _require_opsin()

    original = standardize_and_canonicalize_tautomer(smiles)
    assert original is not None

    name = name_smiles(original)
    assert name

    back = standardize_and_canonicalize_tautomer(_opsin_smiles(name))
    assert back == original


def roundtrip_smiles_charge_strict(smiles: str) -> None:
    """Round-trip ``smiles`` through OPSIN comparing charges as written.

    :func:`roundtrip_smiles` standardizes both sides, and that includes
    ``Uncharger``, so it reads ``[Cl-]`` and neutral ``HCl`` as the same
    structure.  Salt naming turns on exactly that difference, so these cases
    go through :func:`verify_with_opsin`, whose verdict compares charges as
    written (``standardize_smiles=False`` keeps the recorded comparison
    fields in plain canonical form too) — the same check ``OpsinCheck``
    consumers get, so the tests exercise the library's own code path.  Use
    this helper only where charge is the point; it has no tautomer tolerance,
    so ordinary parents belong in :func:`roundtrip_smiles`.
    """

    original = canonical_smiles(smiles)
    assert original is not None

    name = name_smiles(original)
    assert name

    check = verify_with_opsin(name, original, standardize_smiles=False)
    if check.status in ("skipped_no_opsin", "skipped_no_java"):
        pytest.skip(f"OPSIN unavailable: {check.status}")
    assert check.ok, (
        f"{check.status}: {name!r} for {original!r} read back as {check.opsin_smiles!r} ({check.canonical_roundtrip!r})"
    )


@cache
def _charge_strict_readbacks(smiles_tuple: tuple[str, ...]) -> dict[str, tuple[str, str, str]]:
    """Name every SMILES, then read every name back in one OPSIN launch.

    Returns ``{smiles: (canonical_original, name, opsin_readback)}``, with
    empty strings where a step produced nothing.  Cached so a parametrized
    suite pays the JVM start-up cost once instead of once per case.
    """

    rows = []
    for smiles in smiles_tuple:
        original = canonical_smiles(smiles) or ""
        rows.append((smiles, original, name_smiles(original) if original else ""))
    readbacks = iter(_opsin_smiles_batch([name for _, _, name in rows if name]))
    return {smiles: (original, name, next(readbacks) if name else "") for smiles, original, name in rows}


def roundtrip_smiles_charge_strict_batched(all_smiles: Sequence[str], smiles: str) -> None:
    """Charge-strict round-trip for one case of a parametrized suite.

    ``all_smiles`` is the suite's full list: every generated name is read
    back in a single OPSIN launch shared by the whole suite, and the
    assertions then check just ``smiles``.  Comparison semantics match
    :func:`roundtrip_smiles_charge_strict`.
    """

    _require_opsin()
    original, name, readback = _charge_strict_readbacks(tuple(all_smiles))[smiles]
    assert original, f"could not canonicalize {smiles!r}"
    assert name, f"no name generated for {original!r}"
    assert readback, f"OPSIN could not parse {name!r} (named for {original!r})"
    assert equivalent_smiles(original, readback), f"{name!r} for {original!r} read back as {readback!r}"


__all__ = [
    "ORIGINAL_TESTS_DIR",
    "extract_smiles_from_test_file",
    "roundtrip_smiles",
    "roundtrip_smiles_charge_strict",
    "roundtrip_smiles_charge_strict_batched",
]
