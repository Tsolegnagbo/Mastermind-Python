#Importation des librairie
import numpy as np
import time

# taille de la grille
TAILLE = 7

# Création d'une grille 7x7 avec des 0 et 1 aléatoires
frame = np.random.randint(0, 2, (TAILLE, TAILLE))

def afficher_grille(grille):
    #Affiche la grille à l'écran de manière lisible
    for ligne in grille:
        print(" ".join(str(x) for x in ligne))
    print("-" * 20)

def calcul_voisins(grille, i, j):
    #Calcule le nombre de voisins vivants autour de la cellule (i,j)
    voisins = 0
    # parcours des cases voisines
    for x in range(-1, 2):
        for y in range(-1, 2):
            if x == 0 and y == 0:
                continue
            voisins += grille[i + x, j + y]
    return voisins

def prochaine_generation(grille):
    # ajout d'une bordure de 0 autour de la grille
    pad_grille = np.pad(grille, pad_width=1, mode='constant', constant_values=0)
    nouvelle = np.zeros_like(grille)

    for i in range(1, grille.shape[0] + 1):
        for j in range(1, grille.shape[1] + 1):
            nb_voisins = calcul_voisins(pad_grille, i, j)
            cellule = pad_grille[i, j]
            
            # règles du jeu
            if cellule == 1:
                if nb_voisins == 2 or nb_voisins == 3:
                    nouvelle[i - 1, j - 1] = 1
            else:
                if nb_voisins == 3:
                    nouvelle[i - 1, j - 1] = 1
    return nouvelle

# Simulation de plusieurs étapes
print("Grille initiale :")
afficher_grille(frame)

for etape in range(5):
    frame = prochaine_generation(frame)
    print("Étape", etape + 1)
    afficher_grille(frame)
    time.sleep(1)
