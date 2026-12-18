"""Fonctions de traitement du texte, identiques à celles du notebook BOSSEBA_Rholde_Josgni.ipynb."""
import html
import re

from spacy.lang.en.stop_words import STOP_WORDS as ANGLAIS
from spacy.lang.es.stop_words import STOP_WORDS as ESPAGNOL
from spacy.lang.fr.stop_words import STOP_WORDS as FRANCAIS
from spacy.lang.id.stop_words import STOP_WORDS as INDONESIEN
from spacy.lang.pt.stop_words import STOP_WORDS as PORTUGAIS

NEGATIONS = {"not", "never", "nor"}
BRUIT_RESEAUX = {"amp", "via", "http", "https", "www", "com"}
STOPWORDS = {
    "en": (set(ANGLAIS) - NEGATIONS) | BRUIT_RESEAUX,
    "fr": set(FRANCAIS) | BRUIT_RESEAUX,
    "es": set(ESPAGNOL) | BRUIT_RESEAUX,
    "pt": set(PORTUGAIS) | BRUIT_RESEAUX,
    "id": set(INDONESIEN) | BRUIT_RESEAUX,
}


def supprimer_bruit(texte):
    """Retire balises HTML, URL, mentions et préfixe RT ; développe les contractions anglaises."""
    if not isinstance(texte, str):
        return ""
    texte = html.unescape(texte).replace("’", "'")
    texte = re.sub(r"^RT @\w+:\s*", " ", texte)
    texte = re.sub(r"</?[a-zA-Z][^<>]*>", " ", texte)            # balises
    texte = re.sub(r"(?:https?:|www\.)\S*", " ", texte, flags=re.I)  # URL
    texte = re.sub(r"\bhttps?…|\bht?t?p?s?…$", " ", texte)        # URL tronquée en fin de retweet
    texte = re.sub(r"@\w+", " ", texte)                          # mentions
    texte = re.sub(r"\b(wo)n't\b", "will not", texte, flags=re.I)
    texte = re.sub(r"\bcan't\b", "can not", texte, flags=re.I)
    texte = re.sub(r"n't\b", " not", texte, flags=re.I)
    texte = re.sub(r"'(?:s|re|ve|ll|d|m)\b", " ", texte, flags=re.I)
    return re.sub(r"\s+", " ", texte.replace("#", " ")).strip()


def supprimer_delimiteurs(texte):
    """Remplace ponctuation, chiffres, emojis et soulignés par des espaces."""
    return re.sub(r"\s+", " ", re.sub(r"[\W\d_]+", " ", texte)).strip()


def tokeniser(texte, langue="en", longueur_min=3):
    """Découpe en tokens minuscules, sans stopwords ni tokens de moins de `longueur_min` lettres."""
    vides = STOPWORDS.get(langue, BRUIT_RESEAUX)
    mots = supprimer_delimiteurs(supprimer_bruit(texte)).lower().split()
    return [m for m in mots if len(m) >= longueur_min and m not in vides]


# Motifs qui semblent avoir servi à produire les étiquettes
MOTIF_ALLAITEMENT = r"breast[\s\-_]*(?:feed|fed|milk)|allait|lait maternel"
MOTIF_FORMULE = (r"(?:infant|baby)[\s\-_]*formula|formula[\s\-_]*(?:milk|feed|fed)|milk[\s\-_]*formula"
                 r"|lait (?:maternis|infantile)")


def predire_par_regle(texte):
    """Reconstitue l'étiquette automatique à partir des seuls mots-clés."""
    a = re.search(MOTIF_ALLAITEMENT, texte, flags=re.I) is not None
    f = re.search(MOTIF_FORMULE, texte, flags=re.I) is not None
    return "mixte" if a and f else "allaitement_maternel" if a else "lait_maternise" if f else None


# Masque strict : les expressions entières, hashtags collés compris
MASQUE_STRICT = re.compile(r"\w*(?:%s|%s)\w*" % (MOTIF_ALLAITEMENT, MOTIF_FORMULE), flags=re.I)
# Masque élargi : en plus, tout mot qui contient un fragment de ces expressions
MASQUE_ELARGI = re.compile(r"\w*(?:breast|formula|milk|feed|allait|maternis)\w*|\bfed\b", flags=re.I)


def masquer(texte, elargi=True):
    """Supprime les expressions d'étiquetage, sans jeton de remplacement qui trahirait la classe."""
    precedent = None
    while texte != precedent:                  # une suppression peut rapprocher deux fragments
        precedent = texte
        texte = MASQUE_STRICT.sub(" ", texte)
        if elargi:
            texte = MASQUE_ELARGI.sub(" ", texte)
        texte = re.sub(r"\s+", " ", texte).strip()
    return texte
