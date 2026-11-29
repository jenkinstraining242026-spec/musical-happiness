import pytest

from catalogue import prix_total, trouver


def test_prix_sans_remise():
    assert prix_total(1000, 2) == 2000


def test_remise_de_groupe():
    assert prix_total(1000, 3) == 2700


def test_participants_invalides():
    with pytest.raises(ValueError):
        prix_total(1000, 0)


def test_trouver():
    assert trouver("MG708")["prix"] == 1890
    assert trouver("XXX") is None
