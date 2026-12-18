# Big Data – Ingénierie de données : analyse de commentaires sur l'allaitement

Examen de l'UE **Big Data – Ingénierie de données**, ESMT  
**Auteur :** BOSSEBA Rholde Josgni

Le projet explore des commentaires issus des réseaux sociaux (20 juin – 20 septembre 2022), nettoie leur texte, puis entraîne un modèle qui prédit leur étiquette : `allaitement_maternel`, `lait_maternise` ou `mixte`.

## Sommaire

- [Contenu du dépôt](#contenu-du-dépôt)
- [Résultats](#résultats)
- [Installation](#installation)
- [Exécution](#exécution)
- [Limites](#limites)

## Contenu du dépôt

| Élément | Rôle |
|---|---|
| `BOSSEBA_Rholde_Josgni.ipynb` | Notebook complet, commenté et déjà exécuté |
| `Rapport_Big_Data_BOSSEBA.pdf` | Rapport de synthèse |
| `src/traitement_texte.py` | Fonctions de nettoyage, de tokenisation et de masquage |
| `tests/test_traitement.py` | 10 tests automatiques de ces fonctions |
| `figures/` | Graphiques produits par le notebook |
| `resultats/` | Tableaux CSV et chiffres clés (`metriques.json`) |
| `requirements.txt` | Bibliothèques nécessaires |
| `Examen_Big_Data.pdf` | Énoncé |

Le fichier de données n'est pas publié, car il contient des pseudonymes d'utilisateurs.

## Résultats

### Données et texte

| Indicateur | Valeur |
|---|---|
| Dimensions du jeu de données | 238 045 lignes × 7 colonnes |
| Textes manquants | 9 987 (4,2 %) |
| Textes répétés | 63,0 % |
| Documents distincts après nettoyage | 75 202, dont 96,5 % en anglais |
| Tokens uniques (corpus anglais) | 53 898 |
| Tokens vus une seule fois | 27 097 (50,3 % du vocabulaire) |
| Vocabulaire final (lemmes présents dans au moins 5 documents) | 10 265 |

![Réduction du vocabulaire](figures/03_reduction_vocabulaire.png)

### Classification

Les mots-clés qui ont servi à créer les étiquettes sont masqués et les doublons éliminés avant la séparation apprentissage / test. Modèle retenu : **SVM linéaire** sur TF-IDF.

| Classe | Précision | Rappel | F1 | Effectif de test |
|---|---|---|---|---|
| `allaitement_maternel` | 0,992 | 0,998 | 0,995 | 15 538 |
| `lait_maternise` | 0,333 | 0,125 | 0,182 | 8 |
| `mixte` | 0,451 | 0,165 | 0,242 | 139 |
| **Macro** | **0,592** | **0,430** | **0,473** | 15 685 |

Le F1 macro dépasse celui d'une référence naïve (environ 0,332), mais le modèle n'est **pas fiable sur les classes rares**. Sans masquage, le score monterait à 0,691, en partie grâce à la fuite de cible.

![Effet du masquage](figures/10_fuite_cible.png)

## Installation

Python 3.11 à 3.13 est recommandé (testé avec Python 3.13).

```bash
git clone https://github.com/rholde-bosseba/Big-Data-Ingenierie-de-donnees.git
cd Big-Data-Ingenierie-de-donnees
python -m venv .venv
.venv\Scripts\activate          # Windows ; sous Linux/macOS : source .venv/bin/activate
pip install -r requirements.txt
```

Placez ensuite `Allaitement_3mois_corrige.xlsx` à la racine du dépôt (ou dans un dossier `data/`).

## Exécution

```bash
jupyter notebook BOSSEBA_Rholde_Josgni.ipynb    # puis "Run All" (environ 6 à 10 minutes)
python -m pytest                                # tests des fonctions
```

Les graines aléatoires sont fixées. De légers écarts restent possibles avec d'autres versions des bibliothèques.

## Limites

- Les étiquettes viennent de mots-clés, sans validation humaine : elles n'expriment ni une opinion ni une vérité terrain.
- Les classes sont très déséquilibrées : 33 documents `lait_maternise` sur 62 740 dans le jeu supervisé.
- Seuls les textes anglais sont modélisés.
