## Maazoun, Mohamed

## Rôles et responsabilités

### Titre
Implémentation du graphique (heatmap) de l'agglomération des collisions.

### Description
Mon mandat principal consiste à concevoir et implémenter un système de visualisation analytique sous forme de Heatmap (carte de chaleur) représentant l'agglomération des collisions sur la table. Ce module devra collecter les coordonnées spatiales de chaque impact détecté par le moteur physique et les traduire en une densité de couleurs superposée à la surface de jeu.

### Limites
Ma responsabilité est strictement limitée à l'extraction, au traitement statistique et au rendu graphique des données de collisions (Heatmap). Je ne suis pas responsable de l'implémentation physique des collisions et du calcul de la réponse des boules après impact.

## Opinions Personnelles

### Partie la plus difficile à réaliser
Selon moi, la partie la plus difficile sera l'implémentation de l'algorithme de lissage de la Heatmap. Passer d'une liste de points de collision discrets à une représentation visuelle continue et esthétique risque d'être un peu plus difficile.

### Partie la plus longue à réaliser
La partie la plus longue sera la phase d'optimisation du traitement des données. Puisque la Heatmap doit s'afficher à la fin de la partie, il faudra s'assurer que le stockage et la lecture des milliers de points de collision ne ralentissent pas les performances globales du simulateur.

### Intégration des compétences aquises pendant ma formation collégiale

Probabilités et Statistiques : Récupérer et interpréter les statistiques et décider de l'intensité de la couleur selon le nombre d'impacts.

Algèbre Linéaire (Matrices) : Réussir à stocker les données de façon efficace et les afficher au bon endroit avec un bon rendu à l'image.