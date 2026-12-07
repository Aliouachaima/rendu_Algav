"""Question 19 : générateur de collections de copies modifiées.

Comme les textes pseudo-réels du corpus : à partir d'un texte de base, on produit
c copies, et dans chaque copie on remplace au hasard une proportion p des caractères
par un autre caractère de l'alphabet du texte de base.
  - schéma 1 : chaque copie est obtenue en modifiant le texte de base ;
  - schéma 2 : chaque copie est obtenue en modifiant la copie précédente.
La première copie est le texte de base lui-même.

Usage : python generateur.py <base> <c> <p> <schema> <sortie>
        (p est une proportion : 0.001 = 0,1 %)
"""
import random
import sys


def copies_mutees(base, c, p, schema, graine=0):
    """Renvoie (en octets) la concaténation de c copies modifiées de `base`."""
    hasard = random.Random(graine)                  # graine fixée : mêmes résultats à chaque fois
    alphabet = sorted(set(base))
    nb_mutations = round(p * len(base))             # nombre de caractères modifiés par copie
    copies = [bytes(base)]
    precedente = bytearray(base)
    for _ in range(c - 1):
        if schema == 1:
            copie = bytearray(base)                 # schéma 1 : on part du texte de base
        else:
            copie = bytearray(precedente)           # schéma 2 : on part de la copie précédente
        for position in hasard.sample(range(len(copie)), nb_mutations):
            ancien = copie[position]
            nouveau = ancien
            while nouveau == ancien:                # on remplace par un caractère différent
                nouveau = hasard.choice(alphabet)
            copie[position] = nouveau
        copies.append(bytes(copie))
        precedente = copie
    return b"".join(copies)


if __name__ == "__main__":
    if len(sys.argv) != 6:
        print(__doc__)
        sys.exit(1)
    with open(sys.argv[1], "rb") as f:
        base = f.read()
    texte = copies_mutees(base, int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]))
    with open(sys.argv[5], "wb") as f:
        f.write(texte)
