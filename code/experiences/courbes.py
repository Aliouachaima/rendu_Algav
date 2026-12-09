
import csv
import os

import matplotlib
matplotlib.use("Agg")                    
import matplotlib.pyplot as plt          
import matplotlib.ticker                

ICI = os.path.dirname(os.path.abspath(__file__))
DOSSIER_RESULTATS = os.path.join(ICI, "resultats")
DOSSIER_FIGURES = os.path.join(ICI, "figures")


STYLE = {
    "fib41": ("#2a78d6", "o"), "tm29": ("#eb6834", "s"), "rs.13": ("#1baf7a", "^"),
    "dblp.xml.0001.1": ("#eda100", "D"), "dblp.xml.0001.2": ("#e87ba4", "v"),
    "dna.001.1": ("#008300", "P"), "Escherichia_Coli": ("#6250d6", "X"),
    "einstein.en.txt": ("#e34948", "*"),
    "influenza": ("#8a5a2b", "h"),
}
TAILLES = [2 ** e for e in range(10, 25, 2)]  


def nom_taille(n):
    """1024 -> '1 Kio', 1048576 -> '1 Mio'."""
    if n >= 2 ** 20:
        return f"{n // 2 ** 20} Mio"
    return f"{n // 2 ** 10} Kio"


def lire(nom_fichier):
    """Lit un CSV de resultats/ et renvoie {fichier: [lignes triées par n]}, ou None."""
    chemin = os.path.join(DOSSIER_RESULTATS, nom_fichier)
    if not os.path.isfile(chemin):
        return None
    donnees = {}
    with open(chemin) as f:
        for ligne in csv.DictReader(f, delimiter=";"):
            donnees.setdefault(ligne["fichier"], []).append(ligne)
    for lignes in donnees.values():
        lignes.sort(key=lambda l: int(l["n"]))
    return donnees


def axe_des_tailles(ax):
    """Échelle logarithmique (base 2) pour la taille des préfixes, avec des graduations lisibles."""
    ax.set_xscale("log", base=2)
    ax.set_xticks(TAILLES)
    ax.set_xticklabels([nom_taille(n) for n in TAILLES])
    ax.set_xlabel("taille n du préfixe (échelle logarithmique)")
    ax.grid(True, color="#e4e3df", linewidth=0.6)


def enregistrer(fig, nom):
    os.makedirs(DOSSIER_FIGURES, exist_ok=True)
    fig.savefig(os.path.join(DOSSIER_FIGURES, f"{nom}.png"), bbox_inches="tight", dpi=160)
    plt.close(fig)
    print("figure écrite :", nom)


def courbes_q13():
    donnees = lire("q13_artificiels.csv")
    if donnees is None:
        return

    # Figure 1 : nombre de phrases k, comparé à la borne log_phi(n) de la question 4
    fig, ax = plt.subplots(figsize=(6.4, 4))
    for fichier, lignes in donnees.items():
        couleur, marqueur = STYLE.get(fichier, ("#555555", "o"))
        ax.plot([int(l["n"]) for l in lignes], [int(l["k"]) for l in lignes],
                color=couleur, marker=marqueur, markersize=4, linewidth=1.6, label=fichier)
    lignes = next(iter(donnees.values()))
    ax.plot([int(l["n"]) for l in lignes], [float(l["log_phi_n"]) for l in lignes],
            color="black", linestyle="--", linewidth=1.2, label="log_φ n (borne de la question 4)")
    axe_des_tailles(ax)
    ax.set_ylabel("nombre de phrases k")
    ax.set_title("Textes artificiels : nombre de phrases (b = 24)")
    ax.legend(frameon=False)
    enregistrer(fig, "q13_phrases")

    # Figure 2 : nombre de nœuds du trie rapporté à la borne n + 257 de la question 3
    fig, ax = plt.subplots(figsize=(6.4, 4))
    for fichier, lignes in donnees.items():
        couleur, marqueur = STYLE.get(fichier, ("#555555", "o"))
        ax.plot([int(l["n"]) for l in lignes],
                [int(l["noeuds"]) / (int(l["n"]) + 257) for l in lignes],
                color=couleur, marker=marqueur, markersize=4, linewidth=1.6, label=fichier)
    ax.axhline(1, color="black", linestyle="--", linewidth=1.2, label="borne de la question 3")
    axe_des_tailles(ax)
    ax.set_ylim(0.7, 1.05)
    ax.set_ylabel("nœuds du trie / (n + 257)")
    ax.set_title("Textes artificiels : taille du trie (b = 24)")
    ax.legend(frameon=False, loc="lower right")
    enregistrer(fig, "q13_noeuds")


def courbes_q14():
    donnees = lire("q14_taux.csv")
    if donnees is None:
        return
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for fichier, lignes in donnees.items():
        couleur, marqueur = STYLE.get(fichier, ("#555555", "o"))
        ax.plot([int(l["n"]) for l in lignes], [float(l["taux"]) for l in lignes],
                color=couleur, marker=marqueur, markersize=4, linewidth=1.6, label=fichier)
    # repère : fin de la première copie (1 Mio) des textes pseudo-réels
    ax.axvline(2 ** 20, color="#888784", linestyle=":", linewidth=1.2)
    ax.text(2 ** 20 * 1.08, 0.012, "fin de la 1re copie\n(pseudo-réels)", fontsize=7.5, color="#555555")
    axe_des_tailles(ax)
    ax.set_xlim(2 ** 16 / 1.3, 2 ** 24 * 1.3)
    ax.set_xticks([2 ** e for e in range(16, 25, 2)])
    ax.set_xticklabels([nom_taille(2 ** e) for e in range(16, 25, 2)])
    ax.set_yscale("log")
    ax.set_yticks([0.01, 0.02, 0.05, 0.1, 0.2, 0.5])
    ax.set_yticklabels(["0,01", "0,02", "0,05", "0,1", "0,2", "0,5"])
    ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())  
    ax.set_ylabel("taux de compression\n(taille compressée / taille du préfixe)")
    ax.set_title("Textes réels et pseudo-réels : taux de compression (b = 24)")
    ax.legend(frameon=False, fontsize=8, loc="lower left")
    enregistrer(fig, "q14_taux")

def courbes_q15():
    donnees = lire("q15_corpus.csv")
    if donnees is None:
        return
    tailles = sorted({int(l["n"]) for lignes in donnees.values() for l in lignes})
    valeurs_b = sorted({int(l["b"]) for lignes in donnees.values() for l in lignes})
    nb_tailles = len(tailles)
    fig, axes = plt.subplots(1, nb_tailles, figsize=(4.2 * nb_tailles, 4.0), sharey=True, squeeze=False)
    for ax, n in zip(axes[0], tailles):
        for fichier, lignes in donnees.items():
            sous_lignes = sorted(
                (l for l in lignes if int(l["n"]) == n),key=lambda l: int(l["b"]),
                )
            if not sous_lignes:
                continue
            xs = [int(l["b"]) for l in sous_lignes]
            ys = [float(l["taux"]) for l in sous_lignes]
            couleur, marqueur = STYLE.get(fichier, ("#555555", "o"))
            ax.plot(xs,ys, color=couleur,marker=marqueur, markersize=4,linewidth=1.6,label=fichier,)
        ax.set_title(f"Préfixe {nom_taille(n)}")
        ax.set_xlabel("b (taille max dico = 2^b)")
        ax.set_xticks(valeurs_b)
        ax.set_yscale("log")
        ax.grid(True, color="#e4e3df", linewidth=0.6)
    axes[0][0].set_ylabel("taux de compression\n(taille compressée / taille du préfixe)")
    axes[0][0].legend(frameon=False, fontsize=8)
    enregistrer(fig, "q15_taux_b")

def courbes_q15_gel():
    donnees = lire("q15_corpus.csv")
    if donnees is None:
        return
    n_max = 0
    for lignes in donnees.values():
        for l in lignes:
            if int(l["n"]) > n_max:
                n_max = int(l["n"])
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for fichier, lignes in donnees.items():
        xs = []
        ys = []
        for l in lignes:
            if int(l["n"]) == n_max and int(l["pos_gel"]) >= 0:
                xs.append(int(l["b"]))
                ys.append(int(l["pos_gel"]))
        couleur, marqueur = STYLE.get(fichier, ("#555555", "o"))
        ax.plot(xs, ys, color=couleur, marker=marqueur, markersize=4, linewidth=1.6, label=fichier)
    ax.axhline(n_max, color="black", linestyle="--", linewidth=1.2,
               label=f"fin du préfixe ({nom_taille(n_max)})")
    ax.set_yscale("log")
    ax.set_xticks(sorted({int(l["b"]) for lignes in donnees.values() for l in lignes}))
    ax.set_xlabel("b (taille max dico = 2^b)")
    ax.set_ylabel("position de gel (octets)")
    ax.set_title(f"Position où le dictionnaire devient plein (préfixe {nom_taille(n_max)})")
    ax.grid(True, color="#e4e3df", linewidth=0.6)
    ax.legend(frameon=False, fontsize=8)
    enregistrer(fig, "q15_gel")

# Question 16 : axe du bas pour les préfixes de 1, 2, 4, 8, 16 Mio
def axe_des_mio(ax):
    tailles = [2 ** e for e in range(20, 25)]          # 1 Mio, 2 Mio, 4 Mio, 8 Mio, 16 Mio
    ax.set_xscale("log", base=2)
    ax.set_xticks(tailles)
    ax.set_xticklabels([nom_taille(n) for n in tailles])
    ax.set_xlabel("taille n du préfixe (échelle logarithmique)")
    ax.grid(True, color="#e4e3df", linewidth=0.6)


# Question 16 : une courbe par fichier, avec la colonne `colonne` du CSV, divisée par `diviseur`
def courbe_par_fichier(ax, donnees, colonne, diviseur):
    for fichier, lignes in donnees.items():
        xs = []
        ys = []
        for l in lignes:
            xs.append(int(l["n"]))
            ys.append(float(l[colonne]) / diviseur)
        couleur, marqueur = STYLE.get(fichier, ("#555555", "o"))
        ax.plot(xs, ys, color=couleur, marker=marqueur, markersize=4, linewidth=1.6, label=fichier)


def courbes_q16():
    donnees = lire("q16_perf.csv")
    if donnees is None:
        return

    # Figure 1 : temps de compression et de décompression (en secondes)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    courbe_par_fichier(axes[0], donnees, "t_comp_ms", 1000)
    axes[0].set_title("Compression")
    courbe_par_fichier(axes[1], donnees, "t_decomp_ms", 1000)
    axes[1].set_title("Décompression")
    for ax in axes:
        axe_des_mio(ax)
        ax.set_yscale("log")
        ax.set_ylabel("temps (secondes, échelle logarithmique)")
    axes[0].legend(frameon=False, fontsize=8)
    enregistrer(fig, "q16_temps")

    # Figure 2 : mémoire maximale utilisée par la compression et la décompression (en Mo)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    courbe_par_fichier(axes[0], donnees, "mem_comp_mo", 1)
    axes[0].set_title("Compression")
    courbe_par_fichier(axes[1], donnees, "mem_decomp_mo", 1)
    axes[1].set_title("Décompression")
    for ax in axes:
        axe_des_mio(ax)
        ax.set_yscale("log")
    axes[0].set_ylabel("mémoire maximale (Mo, échelle logarithmique)")
    axes[0].legend(frameon=False, fontsize=8)
    enregistrer(fig, "q16_memoire")

    # Figure 3 : nombre moyen de nœuds du trie visités par octet
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    courbe_par_fichier(ax, donnees, "visites_par_octet", 1)
    ax.axhline(1, color="black", linestyle="--", linewidth=1.2, label="1 nœud par octet")
    axe_des_mio(ax)
    ax.set_ylabel("nœuds visités par octet")
    ax.set_title("Recherche des phrases dans le trie (b = 24)")
    ax.legend(frameon=False, fontsize=8)
    enregistrer(fig, "q16_visites")

def courbes_q18():
    donnees = lire("q18_adn.csv")
    if donnees is None:
        return
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for fichier, lignes in donnees.items():
        xs = []
        ys = []
        for l in lignes:
            xs.append(int(l["n"]))
            ys.append(float(l["taux"]))
        couleur, marqueur = STYLE.get(fichier, ("#555555", "o"))
        ax.plot(xs, ys, color=couleur, marker=marqueur, markersize=4, linewidth=1.6, label=fichier)
    ax.axhline(0.25, color="black", linestyle="--", linewidth=1.2, label="codage trivial : 2 bits par base")
    axe_des_tailles(ax)
    ax.set_xlim(2 ** 16 * 0.8, 2 ** 24 * 1.25)
    ax.set_ylabel("taux de compression")
    ax.set_title("ADN : LZMW contre le codage sur 2 bits (b = 24)")
    ax.legend(frameon=False, fontsize=8)
    enregistrer(fig, "q18_adn")

# Question 19 : taux de compression des collections fabriquées par generateur.py
def courbes_q19():
    mutations = lire_lignes("q19_mutations.csv")
    copies = lire_lignes("q19_copies.csv")
    if mutations is None or copies is None:
        return
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))

    # À gauche : taux en fonction du taux de mutation p (c = 8 copies), schémas 1 et 2
    ax = axes[0]
    valeurs_p = []
    for l in mutations:
        if float(l["p"]) not in valeurs_p:
            valeurs_p.append(float(l["p"]))
    for schema, couleur, marqueur in (("1", "#eda100", "D"), ("2", "#e87ba4", "v")):
        xs = []
        ys = []
        for l in mutations:
            if l["schema"] == schema:
                xs.append(valeurs_p.index(float(l["p"])))     # position 0, 1, 2, ... sur l'axe
                ys.append(float(l["taux"]))
        ax.plot(xs, ys, color=couleur, marker=marqueur, markersize=5, linewidth=1.6,
                label=f"notre générateur, schéma {schema}")
    # repères : les fichiers du corpus (p = 0,01 %), au même n (8 Mio), lus dans q14_taux.csv
    n_corpus = int(mutations[0]["n"])
    taux_14 = lire("q14_taux.csv")
    if taux_14 is not None:
        position = valeurs_p.index(0.0001)
        for fichier, marqueur in (("dblp.xml.0001.1", "o"), ("dblp.xml.0001.2", "s")):
            for l in taux_14.get(fichier, []):
                if int(l["n"]) == n_corpus:
                    ax.plot([position], [float(l["taux"])], linestyle="none", marker=marqueur,
                            markersize=10, markerfacecolor="none", markeredgecolor="black",
                            label=f"{fichier} du corpus")
    ax.set_xticks(range(len(valeurs_p)))
    ax.set_xticklabels([f"{p * 100:g} %" for p in valeurs_p])
    ax.set_xlabel("taux de mutation p")
    ax.set_yscale("log")
    ax.set_ylabel("taux de compression (échelle logarithmique)")
    ax.set_title(f"c = 8 copies de 1 Mio (n = {nom_taille(n_corpus)})")
    ax.grid(True, color="#e4e3df", linewidth=0.6)
    ax.legend(frameon=False, fontsize=8)

    # À droite : taux en fonction du nombre de copies c (p = 0,1 %, schéma 1)
    ax = axes[1]
    xs = []
    ys = []
    for l in copies:
        xs.append(int(l["c"]))
        ys.append(float(l["taux"]))
    ax.plot(xs, ys, color="#eda100", marker="D", markersize=5, linewidth=1.6, label="schéma 1, p = 0,1 %")
    ax.set_xscale("log", base=2)
    ax.set_xticks(xs)
    ax.set_xticklabels([str(c) for c in xs])
    ax.set_xlabel("nombre de copies c (échelle logarithmique)")
    ax.set_ylabel("taux de compression")
    ax.set_title("Influence du nombre de copies")
    ax.grid(True, color="#e4e3df", linewidth=0.6)
    ax.legend(frameon=False, fontsize=8)
    enregistrer(fig, "q19_repetitivite")


# Question 19 : lit un CSV de resultats/ et renvoie la liste de ses lignes (ou None)
def lire_lignes(nom_fichier):
    chemin = os.path.join(DOSSIER_RESULTATS, nom_fichier)
    if not os.path.isfile(chemin):
        return None
    lignes = []
    with open(chemin) as f:
        for ligne in csv.DictReader(f, delimiter=";"):
            lignes.append(ligne)
    return lignes


if __name__ == "__main__":
    courbes_q13()
    courbes_q14()
    courbes_q15()
    courbes_q15_gel()
    courbes_q16()
    courbes_q18()
    courbes_q19()