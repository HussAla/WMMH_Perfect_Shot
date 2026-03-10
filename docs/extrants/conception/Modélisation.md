# Synthèse et intégration modélisation scientifique et mathématique

> #### 420-SF4-RE | Projet d’intégration en sciences, informatique et mathématique

## Introduction

Le projet WMMH : Perfect Shot consiste à créer une simulation réaliste d’une partie de billard. L’objectif n’est pas seulement de faire un jeu, mais aussi de modéliser le comportement des boules de la manière la plus fidèle possible.

Pour faire cela, nous avons utilisé des concepts provenant de la physique et des mathématiques. La physique nous permet de comprendre comment les boules bougent et interagissent entre elles, tandis que les mathématiques permettent de transformer ces lois physiques en calculs que l’ordinateur peut utiliser.

Les détails scientifiques du mouvement sont expliqués dans Modélisation Science , alors que les méthodes mathématiques utilisées pour calculer l’évolution du système sont décrites dans Modélisation Math. Ce document sert surtout à expliquer comment ces deux parties se combinent pour créer la simulation finale

---

## Résultats principaux de la modélisation

Le modèle final permet de simuler plusieurs phénomènes physiques importants dans une partie de billard.

Premièrement, il permet de représenter le mouvement des boules sur la table. Chaque boule possède une position, une vitesse et parfois une rotation. Ces valeurs changent dans le temps en fonction des forces qui agissent sur la boule, comme le frottement du tapis.

Deuxièmement, le modèle permet de gérer les collisions entre les boules. Lorsqu’une boule frappe une autre, une partie de l’énergie est transférée. Notre modèle essaie de représenter ce transfert d’énergie ainsi que les pertes causées par le son ou la chaleur pendant l’impact.

Troisièmement, nous avons pris en compte le frottement du tapis. Quand une boule est frappée, elle commence souvent par glisser avant de rouler normalement. Le modèle inclut donc deux phases :

- une phase de glissement, où la friction est plus forte
- une phase de roulement, où la friction est plus faible

Cela permet d’avoir un comportement plus réaliste pour les boules.

Finalement, toutes ces interactions sont calculées grâce à des méthodes numériques qui permettent de prédire la position future des boules.

---

## Intégration entre la science et les mathématiques

Dans notre projet, la science et les mathématiques sont directement liées.

La partie scientifique décrit les lois physiques qui gouvernent le mouvement des boules. Par exemple, la deuxième loi de Newton permet de relier la force appliquée à une boule avec son accélération.

Ensuite, ces lois physiques sont transformées en équations différentielles qui décrivent comment la position et la vitesse changent avec le temps.

Cependant, ces équations sont difficiles à résoudre directement dans un programme informatique. C’est pour cela que nous utilisons des méthodes numériques, comme la méthode de Verlet ou la méthode Runge-Kutta.

Ces méthodes fonctionnent en calculant le mouvement du système par petits intervalles de temps. À chaque étape :

1. Le programme calcule les forces qui agissent sur chaque boule.
2. Ces forces permettent de trouver l’accélération.
3. Les méthodes numériques utilisent ces informations pour mettre à jour la position et la vitesse.
4. Le processus recommence pour l’intervalle de temps suivant.

Ce calcul est répété plusieurs centaines de fois par seconde afin de produire un mouvement fluide.

---

## Compromis et simplifications du modèle

Pour qu’une simulation fonctionne en temps réel sur un ordinateur, il faut parfois simplifier certains aspects de la réalité.

Dans notre modèle, nous avons supposé que :

- le tapis a les mêmes propriétés partout
- la résistance de l’air est négligeable
- le mouvement se fait dans un plan 2D

Ces choix permettent de réduire la charge de calcul tout en gardant un résultat réaliste.

Un autre compromis concerne la méthode de calcul utilisée. La méthode Runge Kutta (RK4) est très précise, mais elle demande plus de calculs. La méthode **Verlet**, quant à elle, est plus rapide mais légèrement moins précise.

Selon la situation, on peut privilégier l’une ou l’autre afin d’obtenir un bon équilibre entre précision et performance.

---

## Conclusion

En conclusion, notre projet combine la physique, les mathématiques et l’informatique afin de créer une simulation réaliste d’une partie de billard.

La physique permet de comprendre les forces et les collisions entre les boules. Les mathématiques permettent ensuite de transformer ces phénomènes en équations que l’ordinateur peut calculer.

Grâce aux méthodes numériques comme Verlet et Runge-Kutta, il est possible de simuler l’évolution du système dans le temps et d’obtenir un mouvement crédible des boules sur la table.

Dans le futur, il serait possible d’améliorer encore le modèle, par exemple en ajoutant une gestion plus avancée du spin, des collisions multiples plus précises ou même une simulation en 3D complète.
