# Rapport final

> #### 420-SF4-RE | Projet d’intégration en sciences, informatique et mathématiques

---

## Partie 1 : Résultats et analyses d'équipe

### 1. Validation et analyse

**Comment avez-vous vérifié que votre simulation est fidèle aux phénomènes réels modélisés ?**  
Décrivez les méthodes de validation utilisées : tests, comparaison avec des données théoriques, cas limites testés, etc.

- La vérification de la fidelité de notre simulation est un des défis que nous avons rencontrés. Puisque l'énergie se dissipe de manière peu prévisible, le niveau d'entropie est élevé lors d'une partie de billard et cela rend les tests compliqués. Cependant, nous avons beaucoup comparé nos résultats à des exemples réels et avons vérifé au niveau de la conservation d'énergie et de la conservation de mouvement et tout semblait indiquer que notre simulation est réaliste.
<br><br><br>

**Comparez votre architecture finale à celle prévue lors de la conception.**  
*(Quelles décisions ont changé, pour quelles raisons, et quelles en ont été les conséquences sur le projet ?)*

- Une grande partie de notre conception originale a changé au fur et à mesure de notre projet. Premièrement, nous n'avons pas utilisé les librairies JIT et JAX. Elles étaient trop puissantes et inutiles pour ce qu'on voulait faire. Numpy était largement assez bon. Nous avons utilisé OpenCV (cv2) pour les heatmaps pour mettre un filtre gaussien et avoir un beau rendu non pixelisé. Nous n'avons pas utilisé C++ non plus pour les mêmes raisons que nous n'avons pas utilisé JIT ou JAX. Nous avons utilié du HTML et du JavaScript pour pouvoir avoir l'interface sur la tablette et pouvoir la connecter à notre jeu. Deuxièmement, notre jeu ne ressemble pas du tout à ce qu'on pensait. Nous avons décidé de repenser notre design pour pouvoir le rendre plus esthétique. Cette décision nous a permis d'avoir un projet beaucoup plus beau et beaucoup plus attrayant. Le rendu est plus clair et donne vraiment une ambiance de jeu de billard.Troisièmement, pour la saisie de champ, nous avons décider de changer le nombre entier qui est devenu la mise d'argent et le nombre réel qui est devenu la longueur de la prédiction de la trajectoire. Nous avons pris cette décision parce qu'ajuster le nombre de joueurs qui jouent à une partie n'était pas très pertinent. Quatrièmement, nous n'avons pas implémenter de mode sombre dans notre projet comme réglage étant donné que le visuel est principalement consitué d'images et que pour avoir un mode clair, il aurait fallu doubler le nombre d'images. Aussi, nous trouvions plus pertinent d'afficher les images par seconde pour pouvoir savoir si la simulation avait des bogues. Cinquièmement, les données scientifiques sont beaucoup plus nombreuses et les noms ont beaucoup changé. Nous avons une principale sauvegarde appelée saved_games.json où se trouve toutes les informations sur les parties incluant la position des balles, leurs  vitesses et leurs vitesses angulaires, puis la position des collisions, le type de collisions, le temps de la collision, etc. 

<br><br><br>

**Pour chacune des trois disciplines, quel a été le problème technique le plus difficile à résoudre ?**  
*(Décrivez la nature du problème, les pistes explorées et la solution retenue.)*

- **Mathématiques :** 
Un des problèmes techniques les plus difficiles à résoudre a été l’implémentation des poches. Au début, les normales ne pointaient pas toujours vers le centre de la table, ce qui faisait que certaines billes pénétraient dans les murs ou rebondissaient dans une mauvaise direction. De plus, les sommets entre les petits segments et les grands segments n’étaient pas bien pris en compte, ce qui causait parfois un mauvais choix de normale. Comme la direction de rebond dépend directement de cette normale, cela donnait des trajectoires incorrectes. La solution a été de mieux définir les segments près des poches et de gérer plus précisément les points de contact pour que les collisions donnent une direction plus réaliste. Ce bogue nous a pris beaucoup de temps à résoudre, mais il était essentiel pour rendre la simulation cohérente.
  <br><br> 
* **Sciences :**
Le plus gros problème scientifique rencontré a été la physique, sourtout la physique de friction entre les boules de billard et le tapis de la table. Pendant longtemps, cette friction semblait inexistante et les boules ne faisaient que glisser sans jamais s'arrêter. N'arrivant pas, au départ, à trouver ce qui causait le problème, nous avons recommencé plusieurs fois des grosses parties du moteur physique pour finalement constater que le problème ne s'y trouvait pas. Par exemple, nous croyons au départ que le problème se trouvait dans le calcul de la conservation des forces entre les collisions entre boules et avons maintes et maintes fois retravaillé la méthode qui calcule celle-ci, en vain. Finalement, lorsque l'issue a été reperée par moyen de déboguage informatique soit avec le débogueur de VSCode ou en ajoutant plusieurs print de valeurs et données pour voir lesquelles n'ont pas de sens ou sont inexactes. Finalement, après avoir réécrit la partie problématique du problème en portant attention au signes et à l'intégration avec le reste du programme, le glissement et roulement des balles fonctionne.
  <br><br>
* **Informatique :**
En informatique, l'un des problèmes techniques les plus difficiles à résoudre a été l'affichage des images dans l'interface. Comme notre jeu dépend beaucoup de son aspect visuel, il ne suffisait pas simplement d'afficher les images, il fallait qu'elles restent propres, bien alignées et adaptées à toutes les tailles de fenêtre. Pour obtenir un résultat agréable à regarder, nous devions conserver leur ratio d'aspect, leur attribuer une taille dynamique à l'aide de `resizeEvent`, trouver la position relative des cases afin d'y insérer du texte, gérer la superposition des éléments et éviter que l'interface se déforme lorsque la fenêtre changeait de taille. Nous avons exploré plusieurs façons de placer les images et les textes, mais certaines solutions fonctionnaient seulement pour une résolution précise ou causaient des décalages visuels. La solution retenue a été de calculer les positions et les dimensions de manière relative, puis de mettre à jour l'affichage automatiquement lors du redimensionnement. Cela a rendu l'interface plus stable, plus professionnelle et plus facile à utiliser.
  <br><br>

**Y a-t-il eu un moment où vous avez réellement senti que les trois disciplines (mathématiques, sciences, informatique) se renforçaient mutuellement dans votre travail ? Décrivez ce moment.**

<br> Lorsque nous avions la première version fonctionnelle du jeu. Nous avons enfin vu la physique de collisions et de friction en jeu, les vecteurs normaux de vitesse bien fonctionnels qui créaient un mouvement réaliste et fluide ainsi que tous les éléments d'informatique comme le 3D qui permettait de bien visualiser ce qui se passait et tous les widgets autour qui permettaient d'intéragir avec le jeu.

<br><br>

---

### 2. Réalisation technique

**Quels sont les résultats les plus significatifs de votre projet d’intégration ? (maximum 3)**

1. La visualisation du jeu de billard en 3D.
2. Les éléments de UX (effets sonores / visuels).
3. La fluidité de la simulation de physique.

**En considérant chacune des disciplines, comment la réalisation du projet a permis de consolider votre compréhension des concepts couverts ?**  
*(Identifiez trois liens entre les éléments techniques du projet et les notions abordées dans les cours de cette discipline.)*

* **Mathématiques :**
  1. Le calcul vectoriel a été consolidé avec la gestion des positions, des vitesses et des directions des boules. Chaque déplacement et chaque rebond demandaient de manipuler des vecteurs, des normales et des projections.
  2. La géométrie analytique a été appliquée dans la détection des collisions avec les bandes, les segments de table et les poches. Le projet nous a permis de mieux comprendre l'importance des distances, des intersections et des angles dans une simulation.
  3. Les transformations géométriques ont été utilisées pour l'affichage des trajectoires, les mouvements de caméra et la représentation visuelle des objets dans l'espace. Cela a rendu plus concret le lien entre les calculs mathématiques et leur effet visible dans le jeu.
  <br>

* **Sciences :**
  1. Les collisions entre les boules nous ont permis de revoir la conservation de la quantité de mouvement et de l'énergie. Il fallait que les échanges de vitesse soient cohérents pour que le billard semble réaliste.
  2. La friction entre les boules et le tapis a renforcé notre compréhension des forces opposées au mouvement. Le passage entre glissement, roulement et arrêt des boules nous a montré que la physique devait être modélisée progressivement pour obtenir un comportement naturel.
  3. La rotation des boules et le transfert de spin ont permis de mieux comprendre le lien entre mouvement linéaire et mouvement angulaire. Ces notions étaient importantes pour que les boules ne donnent pas seulement l'impression de glisser, mais bien de rouler sur la table.
  <br>

* **Informatique :**
  1. L'organisation du code en classes et en modules a consolidé notre compréhension de la programmation orientée objet. Les boules, la table, les profils, les sauvegardes et les widgets devaient être séparés clairement pour rendre le projet maintenable.
  2. L'interface graphique nous a permis d'approfondir la gestion des événements, de l'affichage dynamique et de l'expérience utilisateur. Les boutons, les fenêtres, les images redimensionnées et les interactions avec le joueur demandaient une logique informatique précise.
  3. Les sauvegardes en JSON et la communication avec la tablette ont renforcé notre compréhension de la sérialisation, des échanges de données et de la structure d'une application complète. Le projet devait conserver des informations et communiquer avec d'autres composants.
  <br>

---

### 3. Gestion du travail

**Discutez de la valeur des points suivants dans le contexte de la réalisation :**

* **La pertinence d'avoir fait une conception initiale d'environ 5 semaines :**
  La conception nous a permis de mieux comprendre à quoi ressemblerait le projet. Elle nous a aussi permis de connaître en avance à peu près tout ce que nous avions à faire et de nous séparer les grandes tâches à l'avance en binômes ou par personne, avec une échéance générale pour chacune. Nous étions sûrs de tous être sur la même page et d'avoir la même vision d'où le projet se dirige et à quoi on s'attends comme résultat final.
  <br><br>

* **La pertinence des rencontres hebdomadaires Scrum :**
  Nous pouvions tout mettre à niveau entre nous et voir ce qui a été complété, ce qu'il reste à faire et pour quand, où il y a des bogues à régler ou même discuter de problèmes dans l'équipe comme la gestion des tâches ou la communication. Avoir un temps de discussion à chaque semaine permettait aussi de se diviser quelques sous-tâches à compléter par semaine jusqu'au prochain SCRUM, ce qui nous gardait organisés et efficaces.
  <br><br>

* **L'utilisation de GitHub pour la gestion des documents :**
  GitHub nous a permis de tous travailler simultanément sur le projet et parfois sur les mêmes éléments sans nuire à la productivité du reste de l'équipe. À chaque nouvelle fonctionnalité à ajouter, nous avons créé des branches et cela nous a permis de considerer ce que nous aimons ou aimons moins et ce que nous voulons garder ou non sans devoir tout effacer du projet ou remodifier les fichiers. Si quelque chose ne nous plaisait pas sur une branche, nous la laissions simplement de côté et ne la mettait pas sur la branche principale.
  <br><br>

---

### 4. Éléments fonctionnels

**Spécifications fonctionnelles réussies**  
*(Liste d'environ 10 éléments fonctionnels, triés du plus significatif au moins significatif)*

1. Moteur physique
2. Visualisation en 3D
3. Création et chargement de parties
4. Barre de puissance de tir
5. Système de visée et de trajectoire
6. Heatmap de collisions
7. Balle de sélection de spin
8. Création et chargement de profils
9. Menus de réglages et de configuration
10. Système de bruitages et effets sonores

**Spécifications fonctionnelles abandonnées ou non terminées**  
*(Maximum de 5 éléments. Donnez une brève explication d'une seule phrase pour chacun)*

1. Adversaire IA : Manque de temps.
2. Mise à jour des profils : Manque de temps.
3. Affichage des heatmap au rechergement d'une partie : Manque de temps (bogue trouvé pendant la présentation).
4. Menu de réglages dans le menu principal non implémenté : Manque de temps et oubli / moins prioritaire.


---

## Partie 2 : Synthèse individuelle

### Étudiant(e) : Mohamed Maazoun

**1. Quelle est votre satisfaction personnelle du résultat final obtenu ?**

- Je suis extrêment satisfait de notre projet. J'ai eu la chance de beaucoup joué au jeu avec mes petits frères et ils ont eu le même constat que moi : le jeu est meilleur que ceux que l'on trouve actuellement en ligne. Ce projet me rend très fier et me donne envie de continuer dans ce domaine.
<br><br>

**2. En considérant chacune des disciplines, discutez de la valeur de votre contribution personnelle à la réalisation du projet.**  
*(Nommez au moins 2 accomplissements personnels pour chacune des disciplines. Si vous n'y avez pas participé significativement, indiquez-le.)*

* **Mathématiques :** J'ai fait les heatmaps qui sont très réussis à mon avis. De plus, j'ai beaucoup participé à l'implémentation des poches sur la table.
  <br><br>
* **Sciences :** Je n'ai pas participé significativement à cette discipline. À part dans la recherche, je n'ai pas été celui qui a le plus grand apport en sciences.
  <br><br>
* **Informatique :** J'ai beaucoup aidé à l'implémentation de l'IPad dans ce projet. De plus, l'implémentation des poches et des heatmaps ont aussi un impact en informatique particulièrement dans l'affichage de ceux-ci
  <br><br>
* **Gestion :** J'ai ramené l'équipe au travail à plusieurs reprises. Je m'assurais que la cohésion dans l'équipe était respectée. Aussi, je m'assurais que le travail de tout le monde était fait.
  <br><br>

**3. En considérant le travail d'équipe, discutez de votre expérience personnelle.**

* **Quel a été le meilleur et le pire aspect de la collaboration au niveau de l'équipe ?**
  <br><br>
Le meilleur aspect du travail d'équipe c'est bien sûr de toujours avoir de l'aide de ses coéquipiers. Aussi, le fait de toujours avoir quelqu'un pour prendre ta place dans les moments où tu en as besoin. Le pire aspect est les conflits internes dans l'équipe. Les désaccords causent des retards et on l'a clairement vu au début du projet.
 <br><br>
* **Quel a été le meilleur et le pire aspect de la collaboration au niveau de votre apport personnel ?**
 <br><br>
Grâce à moi, le projet a pu débloquer au début de la session. La meilleure chose que j'ai faite dans ce projet au niveau du travail d'équipe c'est vraiment de garder l'équipe soudée. Seulement moi, la pire chose que j'ai faite à ce niveau-là c'est d'avoir été moi-même en retard au cours du projet à quelques reprises.
 <br><br>
* **Quelles sont les leçons que vous tirez de cette expérience pour vos futurs projets d'équipe ?**
 <br><br>
La plus grande leçon que j'ai appris serait de s'assurer que toute l'équipe est sur la même longueur d'onde avant de passer à la prochaine étape. De plus, j'ai appris que les tâches doivent être clairs et qu'utiliser un logiciel comme Trello peut grandement aider à la gestion et à la répartition des tâches.
<br><br>

**4. Bilan global :**

* **Êtes-vous satisfait de votre projet d’intégration ?**
  <br><br>
Je suis très satisfait de notre projet d'intégration. Il me rend fier et il nous rend fier. Il représente notre travail et représente exactement ce qu'on voulait faire. J'aime beaucoup y jouer. C'est le projet dont je suis le plus content du résultat final de mon parcours collégial.
  <br><br>

* **Êtes-vous satisfait de vos études collégiales ?**
  <br><br>
Oui, je suis satisfait de mes études collégiales. Je suis content d'avoir choisi cette école et ce programme. J'ai eu de la chance d'avoir des bons professeurs et des bons coéquipiers avec qui j'ai pu travailler et etudier tout au long de mon parcours.
  <br><br>

* **Avez-vous l'impression d'avoir atteint vos objectifs initiaux en vous inscrivant au programme ?**
  <br><br>
Je n'ai pas tout à fait atteint mes objectifs. J'ai toujours été un excellent élève à l'école avec de très bonnes notes. Mes notes sont descendues en arrivant au CÉGEP, mais pas parce que les cours sont plus difficiles. C'est plutôt à cause d'un manque de travail et de motivation de ma part. À part ça, je reste quand même assez satisfait de mes notes malgré que je pense que j'aurais pu mieux faire.
  <br><br>

* **Vous sentez-vous prêt à poursuivre vos études universitaires ?**
  <br><br>
Je me sens prêt à poursuivre mes études universitaires. Le CÉGEP m'a donné tous les outils nécessaires et je suis très motivé à poursuivre mes études. J'ai hâte plus que jamais d'apprendre de nouvelles choses dans le domaine logiciel et, plus tard, dans le domaine de l'IA.
  <br><br>

* **Si vous deviez laisser un conseil ou un avertissement à la prochaine cohorte qui débutera ce cours, que leur diriez-vous ?**
  <br><br>
Ne sous estimez pas les projets qui ont l'air plus facile. C'est justement cette facilité qui va vous permettre de pousser vos projets beaucoup plus loin et de vous laisser du temps pour vos autres cours. Même si votre idée de projet vous parait peut-être plus facile, trouvez un moyen pour la rendre assez difficile. Modifiez cette idée, jouez avec, jusqu'à ce que vous soyez satisfait et même pendant la production, poussez votre idée encore plus loin.

  <br><br>

### Étudiant(e) : Hussein Alawieh

**1. Quelle est votre satisfaction personnelle du résultat final obtenu ?**
Je suis très satisfait du rendu final de notre jeu. Certains aspects auraient pu être paufinés à mon avis pour d'avantage embellir l'expérience utilisateur pendant le jeu en tant que tel, mais globalement, je trouve que le projet reflète les dizaines de nuit sans sommeil que nous avons passé à travailler dessus ainsi que les efforts mis à la réflexion et au développement. Je trouve aussi qu'il incarne la vision de départ que nous avions du jeu et de son apparence finale et ses fonctionnalités finales, bien que nos attentes aient évoluées au fil de la session.
<br><br>

**2. En considérant chacune des disciplines, discutez de la valeur de votre contribution personnelle à la réalisation du projet.**  
*(Nommez au moins 2 accomplissements personnels pour chacune des disciplines. Si vous n'y avez pas participé significativement, indiquez-le.)*

* **Mathématiques :**
J'ai grandement travaillé sur les physiques de collision et le moteur de physique en général avec Mickael, ainsi que sur la trajectoire. De ce fait, j'ai énormément dû travailler avec des vecteurs, des normales et beacoup d'autres éléments de la géométrie vectorielle. Les positions, vitesses et vitesses angulaires des balles étaient toutes des vecteurs qu'il fallait manipuler pour les mettre à jour. De plus, j'ai eu à utiliser des quaternions pour afficher sur les objets 3D la rotation des balles et permettre de les voir rouler, ce qui utilise des nombres complexes et des vecteurs.
  <br><br>
* **Sciences :**
Travaillant sur le moteur physique avec Mickael, nous avons bien évidemment dû travailler sur la physique des collsions et de la friction. J'ai contribué à implémenter les collision entre les boules et d'autres boules ou avec les murs. Ceci a nécessité d'utiliser les équations de collision moléculaire entre chaque boule, les équations de conservation d'énergie et plus. Pour la friction, j'ai dû travailler avec la friction en deux phases, qui passe de roulement à glissement et vice-versa, ainsi que le transfert de spin au moment des collisions.
  <br><br>
* **Informatique :**
J'ai implémenté les fonctionnalité de sauvegarde de parties et de profils, du moins du côté du backend. En fait, j'ai implémenté des méthodes `from_dict` et `to_dict` dans toutes les classes concernant une partie en cours, donc les boules, la queue, les poches, la table, les profils et les éléments de configuration de la partie. De ce fait, toutes les classes sont sérialisés en dictionnaires qui est ensuite sauvegardé dans le fichier json pour pouvoir être rechargé après. Similairement, j'ai aussi implémenté des gestionnaires, dont un pour les parties et un pour les profils. Ceux-ci permettent d'une part de créer des profils avec des erreurs customisées, charger un profil existant ou sauvegarder les profils dans le json de profils, et d'autre part de créer sauvegarder une partie en sérialisant, comme mentionné, les éléments de celle-ci et de charger une partie sauvegardée.
  <br><br>
* **Gestion :**
J'étais presque toujours le premier dans les appels le soir et je poussais les autres à rejoindre l'appel même si nous travaillons chacun sur des aspects différents du projet. De plus, je trouve que j'ai plutôt aidé à donner une direction générale au projet en trouvant certaines fonctionnalités manquantes ou donnant mon avis sur ce que je pense pourrait être modifié pour améliorer le projet, bien que parfois cela ajoutait de la charge de travail sur mes coéquippiers et que les autres n'étaient pas nécessairement d'accord.
  <br><br>

**3. En considérant le travail d'équipe, discutez de votre expérience personnelle.**

* **Quel a été le meilleur et le pire aspect de la collaboration au niveau de l'équipe ?**
<br> Vers le début du projet, nous avions beaucoup de désaccords et de disputes sur la direction que le projet devrait emprunter et pouvions passer un cours du mercredi entier à essayer de se mettre d'accord sur un point qui pouvait être très minime. Cela était à mon avis le pire aspect de la collaboration au niveau de l'équipe. Le meilleur aspect était, selon moi, le fait de toujours avoir une partie du projet qui avance, même lorsque je ne travaille pas moi-même. Pour moi, il m'est décourageant de voir que le projet est stagnant et sans évolution, donc il est bien de pouvoir pull sur GitHub et voir de nouvelles fonctionnalités ajoutées ou un bogues persistent finalement corrigé.
  <br><br>
* **Quel a été le meilleur et le pire aspect de la collaboration au niveau de votre apport personnel ?**
<br> Le meilleur aspect était de pouvoir avoir un impact dans l'équipe et devenir une source de résolution de problèmes alors que j'étais celui qui avait toujours des problèmes à résoudre avant. La pire partie était qu'à deux reprise cette session, j'ai dû me lever tôt pour venir au cours seul alors que le reste de l'équipe dormait encore pour poser des questions et valider des aspects du projet avec l'enseignant. Une de ces deux reprises était pendant la semaine de relance.
  <br><br>
* **Quelles sont les leçons que vous tirez de cette expérience pour vos futurs projets d'équipe ?**
<br> Nous devrions, avant de commencer à coder et après avoir fini la modélisation et conception, faire un bilan de toutes les grandes tâches à faire, puis de les sous-diviser en sous-tâches. De cette manière, nous pouvons clairement savoir exactement ce que nous avons à faire avant de commencer et ne perderons pas de temps à essayer de se rappeler de ce qu'il doit être complété. Ensuite, nous devrions aussi se diviser chaque tâche ou sous-tâche par personne ou par binôme et mettre des dates d'échéance pour chacune. Nous arriverons alors à toujours travailler et ne pas attendre de savoir ce qu'il y a à faire, ainsi que savoir ce qui a été complété et ce qu'il reste à faire. Nous avons commencé vers le milieu de la session à travailler de cette façon, mais nous n'avions pas inclus toutes les tâches à faire ni les échéances, donc notre démarche aurait pu être améliorée sur ce point.
  <br><br>

**4. Bilan global :**

* **Êtes-vous satisfait de votre projet d’intégration ?**
<br> Oui, je suis satisfait de mon projet d'intégration, puisqu'il m'a permis de grandement approfondir mes connaissances et mes aptitudes et m'a permis, avec mon équipe, de finalement avoir un projet qui représente ce que je veux voir, veu pouvoir faire avec et qui reflète ce que j'ai en tête, plutôt que d'avoir des directives et une direction déjà imposée. Avoir un projet à mon goût m'a aussi permis à rester plus motivé, à vouloir le compléter et de ressentir plus de fierté par le résultat final, ce que je n'ai pas ressenti pour les projets des autres sessions.
  <br><br>
* **Êtes-vous satisfait de vos études collégiales ?**
<br> Je suis plus ou moin satisfait de mes études collégiales. D'une part, je me suis amélioré en termes d'organisation et de qualité de travail, mais j'ai mis du temps à m'habituer au rythme du cégep. Pour cette raison, mes notes pour la première session n'étaient pas aussi élevées que je l'aurais désiré, commencant mon parcours avec une cote R relativement basse. J'ai aussi parfois trop priorisé des matières moins importantes sur le moment au lieu de me concentrer sur des examens qui valaient pour beacoup plus, affectant encore une fois mes résultats.
  <br><br>
* **Avez-vous l'impression d'avoir atteint vos objectifs initiaux en vous inscrivant au programme ?**
<br> Oui, j'ai l'impression d'avoir atteint mes objectifs initiaux en SIM. En fait, j'ai initialement rejoins le programme parce que je voulais étudier la programmation et l'informatique que j'avais déjà abordé très brièvement au début de mon secondaire et qui m'avais beacoup interessé. Je voulais pouvoir sortir dur cégep et d'être habile en programmation, mathématiques et sciences et je trouve que j'ai atteins ces nouvelles compétances et que je suis plutôt bon dans celles-ci.
  <br><br>
* **Vous sentez-vous prêt à poursuivre vos études universitaires ?**
<br> Oui, je me sens prêt à poursuivre mes études universitaires. En fait, m'en allant en génie logiciel, je pourrais appliquer tout ce que j'ai appris au cégep en SIM d'une manière plus poussée et professionnelle. De plus, je trouve que je suis maintenant plus habitué au changements de rythme et pourrais m'adapter rapidement au début des cours. 
  <br><br>
* **Si vous deviez laisser un conseil ou un avertissement à la prochaine cohorte qui débutera ce cours, que leur diriez-vous ?**
<br> Le conseil principal que j'ai pour la prochaine cohorte est de ne pas sous estimer leurs projets et la quantité de travaux à faire, ni de les sur estimer. En fait, ils devraient toujours assumer que ce qu'ils ont à faire est plus gros que ce qu'ils anticipent et que peu importe le travail ou le projet, ils devraient toujours prévoir qu'il va prendre beaucoup plus de temps que prévu. Il est facile de croire qu'une session est un long temps, mais il est très facile de prendre du retard si on arrête de travailler pendant une période courte même d'une seule semaine. De plus, ils devraient toujours assumer que les tâches à faire ne sont pas aussi complexes qu'ils ne le croient, car cela est démotivant et cause de la procrastination et donc du retard.
  <br><br>

### Étudiant(e) : Mickael Godard

**1. Quelle est votre satisfaction personnelle du résultat final obtenu ?**

<br>Je suis satisfait du résultat final obtenu. Bien que j'aurais aimé ajouter quelques détails comme la possibilité de personnaliser notre profil ou même la création de défis impliquant des positions initiales délicates, l'esthétisme global du jeu et les détails déjà implémenté suffisent à me satisfaire du projet. J'aime particulièrement la musique de fond et tous les effets sonores et visuels qui donnent vie au jeu. Je suis aussi satisfait des solutions que nous avons eu au niveau de la simulation comme l'implémentation d'un visuel 3d pour visualiser le déplacement de sphères ou le choix d'un algorithme de détection de collision continue pour une simulation fluide. Some tout, je trouve que nous avons bien réussi à camoufler la complexité des sciences derrière un interface ludique pour être à la hauteur des attentes d'un large public ayant un niveau d'expertise varié dans différents secteurs.<br>

**2. En considérant chacune des disciplines, discutez de la valeur de votre contribution personnelle à la réalisation du projet.**  
*(Nommez au moins 2 accomplissements personnels pour chacune des disciplines. Si vous n'y avez pas participé significativement, indiquez-le.)*

* **Mathématiques :**
Implémentation de l'algorithme de détection de collision continue (Recherche du time of impact).
Utilisation du calcul matriciel pour opérer les calculs physiques.
  <br><br>
* **Sciences :**
Recherches sur les différentes méthodes d'aborder les collisions et réflexions sur les moyens d’adapter nos recherches à la programmation.

Recherches sur les différentes méthodes de prédiction du mouvement et réflexions sur les moyens d'adapter nos recherches à la programmation.
  <br><br>
* **Informatique :**
Je n’ai pas participé significativement à la discipline informatique du projet.
  <br><br>
* **Gestion :**
Contribution à détendre l’atmosphère quand des conflits avaient lieux.
Contribution à approfondir les réflexions lorsque des idées étaient lancé.
  <br><br>

**3. En considérant le travail d'équipe, discutez de votre expérience personnelle.**

* **Quel a été le meilleur et le pire aspect de la collaboration au niveau de l'équipe ?**
<br>Selon moi, le meilleur aspect de la collaboration a été la dédication de l’équipe à rester tard le soir et à travailler sans relâche même lorsque nous étions en période d’examen. Le pire aspect serait la mauvaise communication qui a parfois mené à travailler sur des choses en double ou reprendre du travail déjà entreprit.<br>
  <br><br>
* **Quel a été le meilleur et le pire aspect de la collaboration au niveau de votre apport personnel ?**
<br>Le meilleur aspect de la collaboration au niveau de mon apport personnel a selon moi été ma capacité à aborder des problèmes de manière calme et logique lorsque mes collègues étaient au bout de leurs patience. Le pire aspect a cependant été que j’avais tendance à agir de manière égoïste et quitter les appels quelques heures avant mes collègues, heures qui se sont visiblement accumulé au courant de la session lorsque que je me sentais un peu à l’arrière, car le projet avançait dans mon dos.<br>
  <br><br>
* **Quelles sont les leçons que vous tirez de cette expérience pour vos futurs projets d'équipe ?**
<br>Ce projet a été une expérience marquante pour ma relation avec le travail en équipe. C’est l’une des rares fois que je me suis senti de l’arrière et ou j’ai du réellement délaisser mon habitude de travailler seul et faire confiance à mes coéquipiers. J’ai pris lors de mon parcours scolaire l’habitude de simplement faire confiance à mes compétences et m’occuper d’effectuer le travail en plus grande partie possible. Durant ce projet, j’ai dû reconnaitre les forces de mon équipe et faire confiance en leurs capacité car la charge de travail de travail était beaucoup trop grande pour un travail solitaire.<br>
  <br><br>

**4. Bilan global :**

* **Êtes-vous satisfait de votre projet d’intégration ?**
<br>Oui, je suis satisfait du projet lorsque je regarde maintenant le parcours que nous avons fait, mais je me souviens que ce n’est pas le sentiment que j’ai ressenti tout au long du projet. Beaucoup de frustration et de stress ont été vécu durant la création de cette simulation de billard, mais je comprends que cela est le cout de l’apprentissage que j’ai fait cette session.<br>
  <br><br>
* **Êtes-vous satisfait de vos études collégiales ?**
<br>Je suis en partie satisfait de mes études collégiales. Je suis content d’avoir réussi à finir le programme sans friction et d’avoir pu profiter d’un enseignement supérieur par de bons enseignants. C’était toutefois un défi de m’adapter aux exigences des études collégiales et des exigences aussi d’une vie en appartement. Je sens que mon temps passé au cégep a eu l’effet escompté et m’a fait développer certaines parties de moi.<br>
  <br><br>
* **Avez-vous l'impression d'avoir atteint vos objectifs initiaux en vous inscrivant au programme ?**
<br>Mes objectifs en m’inscrivant à ce programme n’étaient pas clairement définit. Mon objectif principal était évidemment d’obtenir mon DEC, mais j’ai été agréablement surpris par l’informatique. Je croyais avant ce programme que l’informatique était une activité pour les intellectuels et ne voyais pas complètement la pertinence. Je vois maintenant les tonnes de possibilités qui s’ouvre avec la programmation et c’est selon moi la plus grande valeur qu’a apporté mes études à mon bagage personnel.<br>
  <br><br>
* **Vous sentez-vous prêt à poursuivre vos études universitaires ?**
<br>Oui, je me sens prêt à poursuivre mes études universitaires. Je suis heureux de finalement arriver à une étape ou ce qui m’est enseigné est réellement aligné avec mes intérêts. Aussi, j’aime les défis et je sens que l’université m’en apportera de bons. Avec une bonne balance dans mon quotidien, je sens que l’université peut réellement être un lieu qui me permettra de m’accomplir en tant que personne.<br>
  <br><br>
* **Si vous deviez laisser un conseil ou un avertissement à la prochaine cohorte qui débutera ce cours, que leur diriez-vous ?**
<br>Je conseil à la prochaine cohorte d’améliorer l’aspect social du programme. Il y aurait le potentiel de mettre en place des activités hors cours ou des activités en général.<br>
  <br><br>

### Étudiant(e) : Wassim Kenichi

**1. Quelle est votre satisfaction personnelle du résultat final obtenu ?**
Je suis entièrement satisfait du résultat final, surtout parce qu’à certains moments je pensais vraiment qu’on n’allait pas réussir à remettre le projet à temps. Le projet était beaucoup plus gros que ce qu’on imaginait au début, surtout avec toute la physique, l’interface, les collisions, les sauvegardes et la connexion avec la tablette. Malgré plusieurs nuits passées à déboguer et à régler des problèmes qui semblaient parfois interminables, on a quand même réussi à obtenir un jeu fonctionnel, beau visuellement et agréable à utiliser. Je suis aussi fier du fait que notre projet ne ressemble pas à un simple prototype, mais vraiment à un jeu complet avec une vraie identité visuelle.
<br><br>

**2. En considérant chacune des disciplines, discutez de la valeur de votre contribution personnelle à la réalisation du projet.**  
*(Nommez au moins 2 accomplissements personnels pour chacune des disciplines. Si vous n'y avez pas participé significativement, indiquez-le.)*

* **Mathématiques :**
J’ai travaillé sur les segments de la table, ce qui était important pour détecter les collisions avec les bandes et avec certaines zones autour des poches. De plus, les mouvements de la caméra m’ont aussi demandé de réfléchir à des transformations géométriques, comme les déplacements, les positions et les ajustements de l’affichage selon la scène.
  <br><br>
* **Sciences :**
En sciences, ma participation a été moins centrale que dans l’informatique, mais j’ai quand même contribué à certains éléments importants liés à la physique du billard. J’ai participé à l’implémentation des collisions dans les poches, ce qui demandait de comprendre comment une boule entre dans une zone précise et comment elle doit être retirée ou considérée comme empochée. J’ai aussi travaillé sur les segments près des poches, parce que cette partie était plus complexe que les simples bandes droites de la table. Même si je n’ai pas été celui qui a le plus travaillé sur la modélisation physique complète, mes contributions ont aidé à rendre les interactions autour des poches plus réalistes et plus cohérentes.
  <br><br>
* **Informatique :**
C’est vraiment en informatique que j’ai eu ma plus grande contribution. J’ai implémenté plusieurs widgets personnalisés, comme les boutons, les sliders, les switches et le compte à rebours. Ces éléments ont permis d’avoir une interface plus propre et plus adaptée au style visuel de notre jeu. J’ai aussi beaucoup travaillé sur l’expérience utilisateur, par exemple avec les pop-up, les trajectoires (aspect visuelle seulement), les images qui s’adaptent bien aux tailles d’écran et plusieurs détails visuels qui rendent le jeu plus facile à comprendre. J’ai aussi implémenté la sauvegarde de partie en JSON, ce qui permet de garder les informations importantes d’une partie, comme les positions des boules et leur état. J’ai aussi participé à l’implémentation des règles du jeu, comme la gestion des tours, les fautes, les boules pleines et rayées, la boule blanche empochée et les conditions de victoire. Finalement, j’ai travaillé avec Mohamed sur le serveur web pour connecter l’iPad au jeu, ce qui a ajouté une dimension plus interactive et originale à notre projet.
  <br><br>
* **Gestion :**
Pour la gestion, j’ai surtout contribué à l’organisation du projet au niveau du code. J’ai participé à l’organisation du Git pour que le travail soit plus clair et plus facile à suivre. J’ai aussi organisé les widgets dans des sous-dossiers modulaires, ce qui a rendu le projet plus propre et plus facile à modifier. Comme notre projet contenait beaucoup de fichiers et beaucoup d’éléments différents, cette organisation était importante pour éviter que le code devienne trop mélangé. Ça nous a aussi aidés à travailler plus efficacement en équipe, parce que chaque partie du projet était plus facile à retrouver.
  <br><br>

**3. En considérant le travail d'équipe, discutez de votre expérience personnelle.**

* **Quel a été le meilleur et le pire aspect de la collaboration au niveau de l'équipe ?**
  Le meilleur aspect de la collaboration a été le fait qu’on pouvait se compléter. Chaque personne avait ses forces et ça nous a permis d’avancer sur plusieurs parties du projet en même temps. Quand quelqu’un était bloqué, un autre pouvait souvent proposer une solution ou au moins aider à comprendre le problème. Le pire aspect a été la coordination, surtout quand certaines tâches dépendaient du travail des autres. Parfois, une partie du projet avançait moins vite et ça bloquait d’autres éléments. Il y a aussi eu des moments où on ne savait pas toujours clairement qui devait faire quoi, ce qui a causé des pertes de temps.
  <br><br>
* **Quel a été le meilleur et le pire aspect de la collaboration au niveau de votre apport personnel ?**
  Le meilleur aspect de mon apport personnel a été que j’ai pu contribuer à plusieurs parties importantes du projet, surtout l’interface, les widgets, l’expérience utilisateur et l’organisation du code. J’ai vraiment senti que mon travail avait un impact direct sur le résultat final, parce que beaucoup d’éléments visibles du jeu venaient de ce que j’avais fait. Le pire aspect, c’est que j’ai parfois passé trop de temps sur des détails visuels ou techniques qui n’étaient pas toujours essentiels au début. Avec du recul, j’aurais peut-être dû prioriser certaines fonctionnalités plus importantes avant de perfectionner certains éléments de l’interface.
  <br><br>
* **Quelles sont les leçons que vous tirez de cette expérience pour vos futurs projets d'équipe ?**
  La plus grande leçon que je tire de cette expérience est qu’il faut mieux planifier les priorités dès le début. Même si c’est tentant de rendre un projet beau rapidement, il faut d’abord s’assurer que les fonctionnalités principales marchent bien. J’ai aussi appris qu’il faut communiquer plus souvent avec l’équipe pour éviter que deux personnes travaillent sur des choses qui ne s’intègrent pas bien ensemble. Finalement, j’ai compris l’importance d’avoir une structure de code propre dès le départ, parce que plus le projet devient gros, plus c’est difficile de corriger l’organisation après.
  <br><br>

**4. Bilan global :**

* **Êtes-vous satisfait de votre projet d’intégration ?**
Oui, je suis très satisfait. Je trouve qu’on a réussi à faire un projet complet qui combine bien les mathématiques, les sciences et l’informatique. Le jeu est fonctionnel, esthétique et il ressemble vraiment à un vrai jeu de billard.
  <br><br>
* **Êtes-vous satisfait de vos études collégiales ?**
Oui, je suis satisfait de mes études collégiales. Le programme m’a permis d’apprendre beaucoup de choses, surtout en informatique et en mathématiques. Même si certaines sessions étaient plus difficiles, je pense avoir bien progressé.
  <br><br>
* **Avez-vous l'impression d'avoir atteint vos objectifs initiaux en vous inscrivant au programme ?**
Oui, en grande partie. Je voulais devenir meilleur en informatique, mieux comprendre les mathématiques et me préparer pour l’université. Je pense avoir atteint ces objectifs, même si j’aurais pu être plus constant dans mon travail.
  <br><br>
* **Vous sentez-vous prêt à poursuivre vos études universitaires ?**
Oui, je me sens prêt. Je sais que l’université va demander plus d’autonomie, mais le cégep m’a donné une bonne base. Ce projet m’a aussi motivé à continuer dans le domaine du logiciel.
  <br><br>
* **Si vous deviez laisser un conseil ou un avertissement à la prochaine cohorte qui débutera ce cours, que leur diriez-vous ?**
Je leur dirais de commencer tôt et de ne pas sous-estimer le projet. Même une idée simple peut devenir compliquée quand on ajoute les détails. Il faut bien organiser le code dès le début, tester souvent et choisir un projet qui motive vraiment.
  <br><br>
