# Conception logicielle

> #### 420-SF4-RE | Projet d’intégration en sciences, informatique et mathématique


## Choix technologiques

### Technologies imposées
* **Langage de programmation :** Python
* **Calcul numérique :** NumPy, JIT, JAX
* **Interface graphique (GUI) :** Qt (PySide6)

### Bibliothèques utilitaires
Certaines parties du modèle, comme les calculs des collisions, seront écrites en C++ et complilées par la suite avec Python. Ceci permettra d'optimiser la performance si nécessaire

## Architecture logicielle (UML)

Vous devez produire un diagramme de classes UML complet, professionnel et détaillé. Ce diagramme doit représenter la structure logique de votre programme, en mettant l'accent sur les classes du **modèle**. 

> **Attention** : Les classes liées à l'interface utilisateur (fenêtres, boutons, widgets) ne **doivent pas** être incluses dans le diagramme de classes. 
>
> L'objectif est de mettre en lumière la logique applicative, les structures de données et les algorithmes de calcul, indépendamment de l'interaction avec l'utilisateur.

Votre diagramme doit être professionnel et inclure :
- Les attributs (avec types) ainsi que les opérations (avec paramètres et types de retour).
- L'identification claire des propriétés Python (avec la notation enseignée).
- L'affichage clair des concepts supplémentaires comme les méthodes et classes abstraites ainsi que les membres statiques, etc. 
- Les relations de dépendance, d'agrégation, de composition, d'héritage et autres.
- Une organisation visuelle facilitant la lecture des flux de données.

## Interface utilisateur (GUI)

![Menu Principal](<Screenshot 2026-03-04 020906.png>)
![Nouvelle Partie - Étape 1](<Screenshot 2026-03-04 020914.png>)
![Nouvelle Partie - Étape 2](image-1.png)
![Charger une Partie](<Screenshot 2026-03-04 020949.png>)
![Créer un Profil](<Screenshot 2026-03-04 074401.png>)
![Déroulement de la Partie](<Screenshot 2026-03-04 021007.png>)
![Menu Pause](<Screenshot 2026-03-04 021015.png>)
![Menu Réglages](<Screenshot 2026-03-04 070056.png>)
![Sauvegarder une Partie](<Screenshot 2026-03-04 021413.png>)
![Fin de la Partie](<Screenshot 2026-03-04 021232.png>)
![FlowChart](<Screenshot 2026-03-05 153911.png>)

Votre interface doit minimalement inclure et démontrer :
- **Saisie de champs :** Une zone de saisie pour au moins chacun de ces types de données :
    - Nombre entier : Nombre de joueurs dans la partie (Entiers pairs)
  
    - Nombre réel : Argent misé par les joueurs

    - Champ de texte : Choix du nom durant la création du profil

    - Liste déroulante : Choix du profil parmi une sélection de profils créés
  
- **Affichage :** Une zone dédiée à l'affichage de résultats ou d'informations pour chacune de ces considérations :
  
    - Dessin Personalisé : Le jeu de billard, c'est à dire le mouvement des balles, leur rotation, leur collisions et les autres éléments de jeu comme la queue et la table seront affichés à l'aide d'un dessin personalisé (_custom drawing_) qui sera mis à jour dynamiquement
  
    - Graphique Technique : À la fin de la partie, une carte de chaleur (_heatmap_) de tous les coups frappés pendant la partie et de l'intensité de ceux-ci à chaque point sur la table sera affiché dans un graphique

## Gestion des données persistantes

### Fichier de Configuration du Logiciel
- **Nom** : _settings.ini_
- **Format** : INI
  - Lisible, Conçu pour la configuration, Facile à utiliser avec python (configparser)
- **Dictionnaire de données** : 

    | Nom      | Type | Unités | Rôle |
    |----------|------|--------|------|
    | mute_sound | bool | N\A    | Activer (False) ou Désactiver (True) le son |
    | show_trajectory | bool | N\A | Affiche (True) ou Cache (False) la trajectoire d'assistance|
    | dark_mode | bool | N\A | Active le mode d'affichage sombre (True) ou lumineux (False) |

### Données Scientifiques
- **Nom** : _donnees_scientifiques.json_
- **Format** : JSON
  - Structuré, Facilement liable à la structure de Python (dictionnaires), Lisible
- **Dictionnaire de données** :
    | Nom | Type | Unités |
    | --- | --- | --- |
    | balls | list | N\A |
    | balls.position | tuple(float, float) (Vecteur 2D) | m |
    | balls.velocity | tuple(float, float) (Vecteur 2D) | m/s |
    | balls.spin | float | rad/s |
    | shots_history | list | N\A |
    | shots_history.position | tuple(float, float) (Vecteur 2D) | m |
    | shots_history.power | float | N (Valeur Normalisée) |
