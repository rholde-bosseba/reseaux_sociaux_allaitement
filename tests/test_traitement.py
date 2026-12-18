"""Tests des fonctions de traitement du texte. Lancer : python -m pytest"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from traitement_texte import (MASQUE_ELARGI, masquer, predire_par_regle, supprimer_bruit,
                              supprimer_delimiteurs, tokeniser)


def test_supprime_url_balises_mentions_rt():
    t = supprimer_bruit("RT @abc: <b>Hello</b> &amp; welcome @xyz https://t.co/a1B2 #Baby")
    assert t == "Hello & welcome Baby"


def test_url_tronquee():
    assert supprimer_bruit("some text https://t…") == "some text"


def test_valeur_manquante():
    assert supprimer_bruit(None) == "" and tokeniser(float("nan")) == []


def test_delimiteurs():
    assert supprimer_delimiteurs("a_b, c! 12 😢 été") == "a b c été"


def test_tokens_courts_et_stopwords():
    assert tokeniser("The baby is at my old home") == ["baby", "old", "home"]


def test_negation_conservee():
    assert tokeniser("It isn't safe") == ["not", "safe"]
    assert "not" in tokeniser("We can't sleep")


def test_stopwords_francais():
    assert tokeniser("le bébé dort dans la chambre", "fr") == ["bébé", "dort", "chambre"]


def test_regle():
    assert predire_par_regle("Breast-feeding is hard") == "allaitement_maternel"
    assert predire_par_regle("baby formula shortage") == "lait_maternise"
    assert predire_par_regle("breast milk or infant formula") == "mixte"
    assert predire_par_regle("hello") is None


def test_masquage_complet():
    t = masquer("mother infant formula breast milk babyformulashortage feed night")
    assert t == "mother night" and not MASQUE_ELARGI.search(t)


def test_masquage_stable_apres_rapprochement():
    assert predire_par_regle(masquer("baby formula milk formula breast breastmilk milk", elargi=False)) is None
