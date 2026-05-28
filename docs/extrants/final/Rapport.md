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
  <br><br>

* **Sciences :**
  <br><br>
* **Informatique :**
  <br><br>

**Y a-t-il eu un moment où vous avez réellement senti que les trois disciplines (mathématiques, sciences, informatique) se renforçaient mutuellement dans votre travail ? Décrivez ce moment.**

<br><br><br>

---

### 2. Réalisation technique

**Quels sont les résultats les plus significatifs de votre projet d’intégration ? (maximum 3)**

1. <br>
2. <br>
3. <br>

**En considérant chacune des disciplines, comment la réalisation du projet a permis de consolider votre compréhension des concepts couverts ?**  
*(Identifiez trois liens entre les éléments techniques du projet et les notions abordées dans les cours de cette discipline.)*

* **Mathématiques :**
  1. <br>
  2. <br>
  3. <br>

* **Sciences :**
  1. <br>
  2. <br>
  3. <br>

* **Informatique :**
  1. <br>
  2. <br>
  3. <br>

---

### 3. Gestion du travail

**Discutez de la valeur des points suivants dans le contexte de la réalisation :**

* **La pertinence d'avoir fait une conception initiale d'environ 5 semaines :**
  <br><br>

* **La pertinence des rencontres hebdomadaires Scrum :**
  <br><br>

* **L'utilisation de GitHub pour la gestion des documents :**
  <br><br>

---

### 4. Éléments fonctionnels

**Spécifications fonctionnelles réussies**  
*(Liste d'environ 10 éléments fonctionnels, triés du plus significatif au moins significatif)*

1. <br>
2. <br>
3. <br>
4. <br>
5. <br>
6. <br>
7. <br>
8. <br>
9. <br>
10. <br>

**Spécifications fonctionnelles abandonnées ou non terminées**  
*(Maximum de 5 éléments. Donnez une brève explication d'une seule phrase pour chacun)*

1. <br>
2. <br>
3. <br>
4. <br>
5. <br>

---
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

### Étudiant(e) : [Votre Nom et Prénom]

**1. Quelle est votre satisfaction personnelle du résultat final obtenu ?**

<br><br>

**2. En considérant chacune des disciplines, discutez de la valeur de votre contribution personnelle à la réalisation du projet.**  
*(Nommez au moins 2 accomplissements personnels pour chacune des disciplines. Si vous n'y avez pas participé significativement, indiquez-le.)*

* **Mathématiques :**
  <br><br>
* **Sciences :**
  <br><br>
* **Informatique :**
  <br><br>
* **Gestion :**
  <br><br>

**3. En considérant le travail d'équipe, discutez de votre expérience personnelle.**

* **Quel a été le meilleur et le pire aspect de la collaboration au niveau de l'équipe ?**
  <br><br>
* **Quel a été le meilleur et le pire aspect de la collaboration au niveau de votre apport personnel ?**
  <br><br>
* **Quelles sont les leçons que vous tirez de cette expérience pour vos futurs projets d'équipe ?**
  <br><br>

**4. Bilan global :**

* **Êtes-vous satisfait de votre projet d’intégration ?**
  <br><br>
* **Êtes-vous satisfait de vos études collégiales ?**
  <br><br>
* **Avez-vous l'impression d'avoir atteint vos objectifs initiaux en vous inscrivant au programme ?**
  <br><br>
* **Vous sentez-vous prêt à poursuivre vos études universitaires ?**
  <br><br>
* **Si vous deviez laisser un conseil ou un avertissement à la prochaine cohorte qui débutera ce cours, que leur diriez-vous ?**
  <br><br>

### Étudiant(e) : [Votre Nom et Prénom]

**1. Quelle est votre satisfaction personnelle du résultat final obtenu ?**

<br><br>

**2. En considérant chacune des disciplines, discutez de la valeur de votre contribution personnelle à la réalisation du projet.**  
*(Nommez au moins 2 accomplissements personnels pour chacune des disciplines. Si vous n'y avez pas participé significativement, indiquez-le.)*

* **Mathématiques :**
  <br><br>
* **Sciences :**
  <br><br>
* **Informatique :**
  <br><br>
* **Gestion :**
  <br><br>

**3. En considérant le travail d'équipe, discutez de votre expérience personnelle.**

* **Quel a été le meilleur et le pire aspect de la collaboration au niveau de l'équipe ?**
  <br><br>
* **Quel a été le meilleur et le pire aspect de la collaboration au niveau de votre apport personnel ?**
  <br><br>
* **Quelles sont les leçons que vous tirez de cette expérience pour vos futurs projets d'équipe ?**
  <br><br>

**4. Bilan global :**

* **Êtes-vous satisfait de votre projet d’intégration ?**
  <br><br>
* **Êtes-vous satisfait de vos études collégiales ?**
  <br><br>
* **Avez-vous l'impression d'avoir atteint vos objectifs initiaux en vous inscrivant au programme ?**
  <br><br>
* **Vous sentez-vous prêt à poursuivre vos études universitaires ?**
  <br><br>
* **Si vous deviez laisser un conseil ou un avertissement à la prochaine cohorte qui débutera ce cours, que leur diriez-vous ?**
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
