# Modélisation Mathématique
## Introduction

Ce document définit le cadre algébrique utilisé et présente les démonstrations formelles garantissant la précision de la simulation, notamment pour la méthode d'intégration de verlet et celle de Runge-Kutta.

## Structures Mathématiques et Espaces

Le système est modélisé dans un espace euclidien bidimensionnel $\mathbb{R}^2$. Pour chaque bille $i \in \{1, \dots, 16\}$, l'état est défini dans un espace de phase.

* **Espace Vectoriel :** Nous utilisons des vecteurs de position $\vec{P} = (x, y)$ et de vitesse $\vec{v} = (v_x, v_y)$.
* **Vecteur d'État ($Y$) :** Pour la méthode de Runge-Kutta, nous définissons le vecteur d'état $Y(t) \in \mathbb{R}^4$ tel que :

$$Y(t) = \begin{pmatrix} x(t) \\ y(t) \\ v_x(t) \\ v_y(t) \end{pmatrix}$$


* **Algèbre Linéaire :** Le calcul des collisions repose sur le produit scalaire ($\cdot$) pour les projections de forces et le produit vectoriel ($\times$) simplifié en 2D pour le calcul du moment de force $\tau$.

## Démonstrations Formelles

### Dérivation de la méthode de Verlet par développement de Taylor

L'intégration de Verlet est privilégiée pour sa conservation énergétique. Elle provient de la sommation des développements de Taylor de la position à $t + \Delta t$ et $t - \Delta t$.

**Preuve :**
Soit le développement de Taylor à l'ordre 3 :

1. $\vec{x}(t +\Delta t) =  \vec{x}(t) +   \vec{v}(t) \Delta t +   \frac{1}{2}\vec{a}(t)\Delta t^2 + \frac{1}{6}\vec{j}(t)\Delta t^3 +  O(\Delta t^4)$
2. $\vec{x}(t - \Delta t) = \vec{x}(t) - \vec{v}(t)\Delta t + \frac{1}{2} \vec{a}(t)  \Delta t^2 - \frac{1}{6}\vec{j}(t)\Delta t^3 +  O(\Delta t^4)$

En additionnant (1) et (2), les termes de vitesse ($\Delta t$) et de jerk ($\Delta t^3$) s'annulent :


$$\vec{x}(t + \Delta t) + \vec{x}(t - \Delta t) = 2\vec{x}(t) + \vec{a}(t)\Delta t^2 + O(\Delta t^4)$$


En isolant le futur $\vec{x}(t + \Delta t)$, on obtient la relation de récurrence :


$$\vec{x}_{n+1} \approx 2\vec{x}_n - \vec{x}_{n-1} + \vec{a}_n\Delta t^2$$


## Transition du Continu au Discret : Méthode RK4

La physique est définie par un système d'équations différentielles ordinaires (EDO) du premier ordre : $\frac{dY}{dt} = f(t, Y)$.

### Algorithme de résolution

Pour passer de l'état $Y_n$ à $Y_{n+1}$, RK4 calcule une moyenne pondérée de quatre pentes :

* $k_1 = f(t_n, Y_n)$
* $k_2 = f(t_n + \frac{\Delta t}{2}, Y_n + \frac{\Delta t}{2}k_1)$
* $k_3 = f(t_n + \frac{\Delta t}{2}, Y_n + \frac{\Delta t}{2}k_2)$
* $k_4 = f(t_n + \Delta t, Y_n + \Delta t k_3)$

L'état futur est donné par :


$$Y_{n+1} = Y_n + \frac{\Delta t}{6}(k_1 + 2k_2 + 2k_3 + k_4)$$


![RK4](Comparison_of_the_Runge-Kutta_methods_for_the_differential_equation_(red_is_the_exact_solution).svg) Wikipédia. (2026). Méthode Runge-Kutta. [🡥](https://en.wikipedia.org/wiki/Runge%E2%80%93Kutta_methods)


## Bibliographie
 **Articles et sources en ligne:**
- Wikipédia. (2021). Intégration de Verlet. [🡥](https://fr.wikipedia.org/wiki/Int%C3%A9gration_de_Verlet)
- Wikipédia. (2026). Méthode Runge-Kutta. [🡥](https://en.wikipedia.org/wiki/Runge%E2%80%93Kutta_methods)
- Wikipédia. (2025). Espace euclidien. [🡥](https://fr.wikipedia.org/wiki/Espace_euclidien)

**Discussion avec une intelligence artificielle:**

Google Gemini (3 Flash).

- Mise en forme LaTeX et vérification des concepts. Consulté le 8 mars 2026