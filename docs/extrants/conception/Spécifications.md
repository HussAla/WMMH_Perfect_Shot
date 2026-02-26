# Spécifications fonctionnelles <br><small><small><small>Guide de rédaction</small></small></small>


> #### 420-SF4-RE | Projet d’intégration en sciences, informatique et mathématique

---

## 1 - Vision du projet

### Objectif général
Développer un simulateur de billard 2D réaliste, interactif et scientifiquement défendable, intégrant physique, mathématiques et interface graphique fluide.

### Objectifs spécifiques
- Simulation physique complète (collisions, rotation, friction, dissipation)
- Gestion des profils utilisateurs et persistance des données
- Génération de heatmap et statistiques analytiques
- Modes de jeu configurables
- Interface utilisateur interactive PC / tablette
- Optimisation algorithmique et stabilité numérique

### Considérations scientifiques
1. Collisions dynamiques (normales et obliques)  
2. Conservation de la quantité de mouvement  
3. Rotation et vitesse angulaire  
4. Frottement cinétique et transition glissement → roulement  
5. Dissipation d’énergie pour stabilité physique

### Considérations mathématiques
1. Géométrie vectorielle pour positions, vitesses et directions  
2. Décomposition normale / tangentielle pour collisions  
3. Intégration numérique (Euler semi-implicite, Verlet)  
4. Optimisation algorithmique pour collisions multiples  
5. Analyse statistique et génération de heatmap

---

## 2 - Périmètre fonctionnel

### Acteurs
- Joueur (PC)
- Joueur (Tablette)
- Administrateur / Développeur
- Système de simulation

### Scénarios d’utilisation
- **Création d’une partie :** sélection du profil, mode de jeu, initialisation de la table et des boules
- **Exécution d’un coup :** direction, force et point d’impact ; calcul des trajectoires et affichage en temps réel
- **Fin de partie :** affichage du vainqueur, mise à jour des statistiques
- **Consultation des statistiques :** heatmap, scores, précisions, durées moyennes

### Intrants (Inputs)
- Nom des joueurs
- Mode de jeu
- Force et angle du coup
- Point d’impact
- Paramètres physiques
- Choix du style visuel
- Mode de contrôle (PC / tablette)

### Extrants (Outputs)
- Trajectoire et positions des boules
- Score et résultats
- Statistiques détaillées
- Heatmap des collisions
- Animations et effets sonores

### Données persistantes
- Profils utilisateurs (JSON / MySQL) : nom, parties jouées, victoires, précision, collisions moyennes
- Historique parties : scores, heatmap, durée
- Configuration globale : paramètres physiques

---

## 3 - Vocabulaire et sémantique du domaine

### Glossaire
- **Collision élastique :** impact conservant quantité de mouvement  
- **Vitesse angulaire :** rotation d’une boule autour de son axe  
- **Friction cinétique :** force opposée au mouvement  
- **Quantité de mouvement :** produit masse × vitesse  
- **Vecteur :** grandeur définie par direction et magnitude  
- **Heatmap :** carte des zones de collisions  
- **Pas de temps (Δt) :** intervalle discret pour simulation

### Unités et constantes (SI)
- Position : m  
- Vitesse : m/s  
- Accélération : m/s²  
- Masse : kg  
- Force : N  
- Énergie : J  
- Vitesse angulaire : rad/s  
- Angle : rad  
- Coefficient de friction μ, restitution e

---

## 4 - Stratégie de livraison (Sprints)

### Sprint 3 – Moteur physique de base
- Détection et réponse aux collisions
- Intégration position / vitesse
- Table interactive minimale
- UI simple pour lancer un coup
- **Intégration scientifique :** collisions normales et conservation quantité de mouvement
- **Intégration mathématique :** vecteurs et intégration numérique

### Sprint 4 – Système de jeu et persistance
- Rotation des boules
- Gestion profils utilisateurs et leaderboard
- Modes de jeu complets
- UI avancée (impact selector, sliders)
- **Intégration scientifique :** friction, rotation, pertes d’énergie
- **Intégration mathématique :** optimisation des collisions multiples

### Sprint 5 – Finalisation et analyse
- Heatmap et page de statistiques
- Effets sonores et animations
- Optimisation performances et rendu graphique
- **Intégration scientifique :** analyse statistique des impacts
- **Intégration mathématique :** traitement des données et génération graphique

---

## 5 - Partie individuelle
