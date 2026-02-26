# Proposition

> #### 420-SF4-RE | Projet d’intégration en sciences, informatique et mathématique

### Partie 1 - Identification

Membres de l'équipe : 
- Kenichi, Wassim, wassimkenichi@gmail.com
- Maazoun, Mohamed, mohamed_maazoun@hotmail.com
- Godard, Mickael, mickgodard@icloud.com
- Alawieh, Hussein, husseinlego@gmail.com

Titre du projet : WMMH : Perfect Shot

Description : C'est un jeu de billard réaliste.

Date de la rencontre : 04 Février 2026

### Partie 2 - Exigences disciplinaires 

#### Sciences

- Responsable : Mickael Godard
- Discipline : Physique mécanique
- Concept clé : Les collisions dynamiques, friction, inertie, rotation, vitesse angulaire, vitesse, accélération, dissipation de l'énergie.
- Défi : Charge de calcul lié au nombre de collisions simultanés
- Simulation : Nous garderons la simulation la plus fidèle à la réalité possible. Nous prennons ce choix, car nous voulons avoir un logiciel plus orienté sur la physique que sur le concept de jeu.

#### Mathématique

- Responsable : Hussein Alawieh
- Concept clé : Géométrie vectorielle
- Intégration : Gérer et calculer la physique grâce à des vecteurs et des matrices pour optimiser la vitesse de calcul.
- Défi : Optimiser la performance des calculs.

#### Informatique

- Responsable : Wassim Kenichi
- Persistance des données : Dans quel contexte principal utiliserez-vous des données persistantes? Identifiez les entrées et sorties principales.
- Outils spécifiques : Numpy va être utilisé pour faire le modèle physique/mathématique et nous comptons utiliser un graphique pour faire une heatmap des collisions et potentiellement des statistiques de précision des coups, de durée moyenne avant chaque coup.
- Interactions : Nous allons faire une version pc (avec souris) et un contrôleur tablette (interaction avec l'écran). Pour jouer, l'utilisateur devra appuyer sur le bouton nouvelle partie, il devra mettre un nom pour chacun des deux joueurs, la partie commencera juste après dans un système tour à tour. L'utilisateur pourra bouger le bâton pour taper la boule blanche. En fonction de son mouvement, le système pourra augmenter la force, la direction et l'endroit de l'impact qu'aura le bâton sur les boules.
- Défi : Afficher les collisions et les rotations 2D des boules.

#### Organisation

- Gestion de projet : Mohamed Maazoun


## Livrables

1 :
- Notre premier livrable présentera une version béta d'un UI n'ayant aucune logistique de connexion et se concentera simplement à présenter une table de pool, un baton, un widget pour selectioner la position de l'impact sur la boule et un selecteur de force. Il y aura un nombre configurable de boules qui n'auront aucune logique de rotation mais qui permettera d'évaluer la logique de collisions et les potentiels défaults du modèle physique.

2 :
- Notre deuxième livrable présentera une version plus développé du UI avec la possibilité de créé un profile qui sera enregistré dans un fichier et sera accessible par une liste d'utilisateurs lors de la création d'une partie. Des statistiques seront enregistrées pour chaque utilisateur et accessible par un widget présentant un leaderboard. Ensuite, Il sera possible de sélectionner un mode parmi un nombre indéterminé de mode de jeux et de lancer une partie, ce qui initialisera les boules et la logistique de jeux (pile ou face celui qui commence la partie). À la fin de la partie, les statistiques seront enregistré sous chaque profil si celle-ci est terminé, sinon elles sont ignoré. Aussi, une logistique visualisation de rotation sera implementé.

3 :
- Le troisième livrable sera notre versin finale. Un choix de style sera disponible et à l'initialisation, il sera possible de choisir le choix de commande qui modifiera le visuelle général du jeux (pas de widget de controle du baton pour la version tablette). Cette version présentera un visuelle professionelle et attirant. Une page de statistiques sera disponible et un heatmap des endroits ou il y a eu des collisions apparaitra sur la table à la fin de celle-ci. À ce stade, les effets audio seront implementé pour une expérience dynamique et certaines animations pourront être ajouté lorque une boule est entré dans un trou ou lorque la partie est terminé pour féliciter le vainqueur. 
