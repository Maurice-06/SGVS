# Rapport de soutenance - Projet "Supermarches GVS"
Version: 1.0 | Langue: fr | Niveau: Licence

---

# Pages preliminaires

## Page de garde (a completer)
- Logo et nom de l'etablissement : [A COMPLETER]
- Filiere et diplome : Licence en [A COMPLETER]
- Titre du projet : **PLATEFORME DE GESTION POUR SUPERMARCHES GVS**
- Mention : "Projet de Fin d'Etudes pour l'obtention de la Licence en [A COMPLETER]"
- Etudiant(s) : [A COMPLETER]
- Encadrant academique : [A COMPLETER]
- Encadrant professionnel (si applicable) : [A COMPLETER]
- Entreprise d'accueil (si applicable) : [A COMPLETER]
- Annee universitaire : 2025-2026

## Mention legale
"L'etablissement n'entend donner aucune approbation ni improbation aux opinions emises dans ce rapport. Ces opinions doivent etre considerees comme propres a leurs auteurs."

## Remerciements (exemple a personnaliser)
Nous remercions notre encadrant academique pour son accompagnement, ses conseils methodologiques et ses relectures. Nous remercions egalement les membres du jury pour leurs remarques, ainsi que notre entourage pour leur soutien tout au long du projet.

## Resume (francais) et mots-cles
**Resume (francais, ~150 mots)**  
Ce projet vise a concevoir une plateforme de gestion pour supermarches permettant de centraliser les ventes, les stocks, les utilisateurs et les rapports analytiques. La problematique principale consiste a offrir un systeme simple, multi-role et oriente decisionnel pour des operations quotidiennes (point de vente, reapprovisionnement) et des analyses de performance (tendances, marges, segmentation). Nous avons adopte une architecture Django de type MVT, structuree en applications metier (users, ventes, stock, geographie) et alimentee par des jeux de donnees CSV. La solution propose des tableaux de bord adaptes aux roles (Administrateur, Gerant, Caissier), un module POS et des rapports jour/mois. Les resultats montrent un jeu de donnees de 100 ventes (CA total 119 197,95 EUR, profit 39 318,45 EUR, marge moyenne ~33 %) et des indicateurs exploitables par region et categorie. Le projet apporte une base solide pour la digitalisation des operations de supermarche et peut etre etendu vers des analyses predicitves et une infrastructure plus scalable.

**Mots-cles (max 5)** : Django, POS, stock, tableaux de bord, analyse des ventes

**Abstract (English, ~150 words)**  
This project delivers a supermarket management platform that consolidates sales, inventory, users, and analytics. The core problem is to provide a simple, role-based and decision-oriented system for daily operations (point of sale, replenishment) as well as performance analysis (trends, margins, segmentation). We adopted a Django MVT architecture, split into domain apps (users, ventes, stock, geographie) and populated via CSV datasets. The solution offers role-specific dashboards (Administrator, Manager, Cashier), a POS module, and daily/monthly reports. Results based on the dataset show 100 sales (total revenue EUR 119,197.95, profit EUR 39,318.45, average margin ~33%) and actionable indicators by region and category. The project provides a robust foundation for supermarket digitalization and can be extended with predictive analytics and scalable infrastructure.

**Keywords (max 5)**: Django, POS, inventory, dashboards, sales analytics

## Sommaire (version textuelle)
1. Introduction generale  
2. CHAPITRE I. CONTEXTE GENERAL DU PROJET  
   2.1 Presentation du contexte et besoins  
   2.2 Situation existante et limites  
   2.3 Problematique et objectifs  
   2.4 Methodologie generale  
3. CHAPITRE II. REVUE DE LITTERATURE / GENERALITES  
4. CHAPITRE III. ANALYSE ET CONCEPTION / METHODOLOGIE DETAILLEE  
5. CHAPITRE IV. REALISATION / RESULTATS ET DISCUSSION  
6. Conclusion generale  
7. Bibliographie  
8. Annexes

## Liste des figures (a generer automatiquement)
- Figure 1.1 : Architecture generale MVT
- Figure 3.1 : Schema de l'architecture MVT complete
- Figure 4.1 : Dashboard Administrateur (graphes region/categorie)
- Figure 4.2 : Dashboard Gerant (stocks et tendances)
- Figure 4.3 : Dashboard Caissier (ventes par heure)

## Liste des tableaux (a generer automatiquement)
- Tableau 4.1 : Resultats agreges sur le jeu de donnees
- Tableau 4.2 : Repartition des ventes par categorie
- Tableau 4.3 : Repartition des ventes par region

## Liste des abreviations
- POS : Point of Sale (Point de vente)
- ORM : Object-Relational Mapping
- MVT : Model-View-Template (Django)
- CA : Chiffre d'affaires
- CSV : Comma-Separated Values

---

# Corps du rapport

## Introduction generale
Le secteur de la distribution alimentaire fait face a des contraintes fortes de gestion des stocks, de flux de vente et d'analyse de performance. Les supermarches doivent concilier rapidite au point de vente, controle des inventaires et pilotage strategique par des indicateurs fiables. Dans ce contexte, la problematique que nous traitons est la suivante : **comment concevoir une plateforme integree qui centralise les operations de vente et de stock tout en offrant des tableaux de bord utiles aux differents profils utilisateurs ?**  
L'interet du sujet est a la fois pratique (optimiser les operations quotidiennes) et analytique (exploiter les donnees de ventes pour l'aide a la decision).  
Notre objectif general est de fournir une solution web simple, modulaire et basee sur des roles. Les objectifs specifiques sont :  
1) Implementer un module POS fiable avec mise a jour du stock.  
2) Structurer une base de donnees metier (produits, ventes, regions, utilisateurs).  
3) Proposer des tableaux de bord adaptes (admin, gerant, caissier).  
4) Generer des rapports quotidiens et mensuels.  
5) Faciliter l'import de donnees via CSV.  
La demarche adoptee combine analyse des besoins, conception MVT, implementation par applications Django et validation sur des jeux de donnees de test. Le rapport est organise en quatre chapitres suivis d'une conclusion generale.

---

## CHAPITRE I. CONTEXTE GENERAL DU PROJET

### I.1 Presentation du contexte et besoins
Le projet "Supermarches GVS" vise la gestion d'un magasin de type supermarche, avec des roles distincts : Administrateur, Gerant et Caissier. Les besoins principaux couvrent la gestion des ventes, la gestion des produits et fournisseurs, le suivi des stocks et l'analyse des performances commerciales.

### I.2 Situation existante et limites
Les processus manuels (caisse, suivi sur tableurs, reporting sporadique) entrainent des delais, des erreurs de stock et une faible visibilite sur les tendances. L'absence d'outils unifies rend la consolidation difficile.

### I.3 Problematique et objectifs
La problematique consiste a unifier la vente, l'inventaire et l'analyse dans une application unique, simple d'utilisation et separee par roles. Les objectifs specifiques sont detailles dans l'introduction generale.

### I.4 Methodologie generale de travail
Nous avons suivi une approche incremental (type agile), en construisant d'abord le modele de donnees, puis les vues metier, avant d'ajouter les dashboards et les imports de donnees CSV. Des iterations ont permis d'ajuster les indicateurs et l'ergonomie.

---

## CHAPITRE II. REVUE DE LITTERATURE / GENERALITES

### II.1 Concepts cles
- **Gestion de stock** : suivi des niveaux, seuils de reapprovisionnement, valorisation.  
- **Point de vente (POS)** : interface de caisse, saisie rapide, reduction des erreurs.  
- **Role-Based Access Control (RBAC)** : securisation des acces par profil.  
- **Business Intelligence (BI)** : exploitation des donnees pour decision (graphes, tendances).

### II.2 Travaux et approches
Les solutions classiques de gestion d'inventaire et de POS mettent l'accent sur la rapidite et la fiabilite. Les travaux recents orientent vers des dashboards temps reel, la segmentation clients et la prevision des ventes.

### II.3 Technologies et justification du choix
- **Django** : framework mature, ORM robuste, separation MVT claire.  
- **SQLite** : base legere pour prototypage et PFE.  
- **Tailwind CSS + Chart.js** : rapidite de mise en forme et visualisations.  
- **Pandas / CSV** : import rapide et reproductible de donnees.  
Ce choix privilegie la rapidite de developpement et la lisibilite du code.

### II.4 Methodes de collecte et analyse des donnees
Des fichiers CSV fournissent les produits, les ventes et la demographie regionale. Ces donnees alimentent la base via commandes de gestion ou scripts. Les indicateurs sont calcules par agrégation ORM.

---

## CHAPITRE III. ANALYSE ET CONCEPTION / METHODOLOGIE DETAILLEE

### III.1 Expression des besoins
**Besoins fonctionnels** :  
- Authentification et redirection par role.  
- POS (recherche produit, panier, validation).  
- CRUD produits, categories, fournisseurs.  
- Dashboards (admin, gerant, caissier).  
- Rapports quotidien/mensuel.  
- Import CSV (produits, ventes, regions).

**Besoins non fonctionnels** :  
- Simplicite d'usage, rapidite d'execution, securite des acces, modularite.

### III.2 Modelisation et structure des donnees
Le modele est compose de :
- **UserProfile** : role, profil utilisateur.  
- **Product / Category / Supplier** : inventaire et fournisseur.  
- **Sale / SaleItem** : transaction et lignes de vente.  
- **RegionDemographics** : contexte geographique et demographie.  
Les relations (ForeignKey, OneToOne) assurent la coherence entre ventes, produits et regions.

### III.3 Conception de la solution
Architecture **MVT** de Django :
- **Models** : logique de donnees (users/models.py, stock/models.py, ventes/models.py, geographie/models.py).  
- **Views** : dashboards, POS, rapports, gestion utilisateurs/produits.  
- **Templates** : UI Tailwind + Chart.js.

### III.4 Architecture retenue (vue d'ensemble)
- **Apps metier** : users, ventes, stock, geographie.  
- **Flux principal** : Authentification -> redirection role -> dashboard -> actions metier.  
- **Couche analyse** : requetes ORM avec Sum/Count/Avg/TruncHour pour alimenter les graphes.  
Cette separation garantit la maintenabilite et la lisibilite du code.

**Figure 3.1 : Schema de l'architecture MVT complete**  
```mermaid
flowchart TB
  subgraph Client[Utilisateur (navigateur)]
    UI[Pages HTML / UI]
  end

  subgraph Django[Django - MVT]
    URL[urls.py]
    V[Views (ventes, stock, users, geographie)]
    T[Templates (Tailwind + Chart.js)]
    M[Models (ORM)]
  end

  subgraph Donnees[Base de donnees]
    DB[(SQLite)]
  end

  subgraph Import[Imports CSV]
    CSV1[products_info.csv]
    CSV2[supermarket_sales_usa.csv]
    CSV3[regions_demographics.csv]
    CMD[Management commands]
  end

  UI --> URL --> V
  V --> T
  T --> UI
  V --> M --> DB
  CSV1 --> CMD --> M
  CSV2 --> CMD --> M
  CSV3 --> CMD --> M
```
*Legende : les URLs dirigent vers les vues, qui manipulent les modeles et rendent les templates. Les imports CSV alimentent la base via commandes de gestion.*

---

## CHAPITRE IV. REALISATION / RESULTATS ET DISCUSSION

### IV.1 Environnement de travail
- Django 5.2.8, SQLite, Tailwind (CDN), Chart.js (CDN).  
- Jeux de donnees CSV : 20 produits, 100 ventes, 20 regions.

### IV.2 Description de la realisation
**Module utilisateurs**  
Creation automatique du profil utilisateur avec role par defaut, redirection vers le dashboard approprie, et interface d'administration integree.

**Module ventes**  
Le coeur fonctionnel est la finalisation d'une vente : creation d'une transaction, lignes de vente, calcul du profit et mise a jour atomique du stock.

**Module stock**  
Gestion des produits, categories et fournisseurs. Alertes de stock bas et logique de reapprovisionnement (gerant).

**Module geographie**  
Enrichissement des ventes par region/demographie pour l'analyse territoriale.

### IV.3 Resultats obtenus (jeux de donnees)
Sur les fichiers CSV fournis, nous obtenons les resultats suivants :
- **100 ventes** (100 commandes)  
- **CA total : 119 197,95 EUR**  
- **Profit total : 39 318,45 EUR**  
- **Marge moyenne : ~32,99 %**  
- **Quantite totale vendue : 2 455 unites**  
- **Categorie dominante : Electronics (57 727,85 EUR)**  
- **Region dominante : Northeast (37 761,61 EUR)**

Ces resultats alimentent les dashboards (graphes par region, categorie, tendance des ventes).

### IV.4 Discussion critique
Les dashboards offrent une lecture rapide de la performance :  
- L'administrateur visualise la repartition par region et categorie, les marges, et l'etat systeme.  
- Le gerant observe les alertes stock bas, les ventes par categorie et la performance regionale.  
- Le caissier suit ses ventes journalières, top produits et tendances hebdomadaires.  
Les resultats correspondent aux objectifs initiaux : centralisation des operations et analyse simple. Toutefois, certains indicateurs sont encore simules (marge brute fixe, correlation predefinie), ce qui limite la precision analytique.

### IV.5 Points forts et axes d'amelioration
**Points forts**
- Architecture claire par applications metier.  
- Utilisation efficace de l'ORM (Sum, Count, Avg, TruncHour).  
- Dashboard multi-roles, ergonomie simple.  
- Transaction atomique pour la validation des ventes.  

**Axes d'amelioration**
- **Qualite des donnees** : certains scripts d'import sont desormais obsoletes (noms de modeles differents).  
- **Alignement des fichiers** : commandes `load_regions` / `load_sales` pointent vers des noms de fichiers differents des CSV actuels.  
- **Securite** : endpoints JSON avec `csrf_exempt` et DEBUG actif.  
- **Tests** : absence de tests unitaires et d'integration.  
- **Cohesion frontend** : presence d'un `package.json` (stack Next) non utilise.  
- **Indicateurs** : certaines valeurs (marge brute, stock turnover) sont fixes au lieu d'etre calculees.  

---

## Conclusion generale
Ce projet propose une plateforme de gestion de supermarche basee sur Django, couvrant la vente, le stock, les utilisateurs et l'analyse. L'architecture modulaire et l'utilisation de l'ORM permettent de generer des tableaux de bord utiles et des rapports periodiques. Les jeux de donnees CSV valident la pertinence des indicateurs de base (CA, profit, segmentation). Les limites concernent l'industrialisation (securite, tests, performance) et la qualite analytique de certains indicateurs. A court terme, des ameliorations sont envisageables : calculs dynamiques de marges, modele de prevision des ventes, integration d'une base plus robuste et ajout d'APIs REST.  
Le projet constitue une base solide pour une solution metier et ouvre des perspectives vers des analyses predictives et une meilleure scalabilite.

---

# Bibliographie (style APA, selection indicative)
1. Django Software Foundation. (2024). *Django Documentation*. https://docs.djangoproject.com/  
2. Chart.js. (2024). *Chart.js Documentation*. https://www.chartjs.org/docs/  
3. Tailwind Labs. (2024). *Tailwind CSS Documentation*. https://tailwindcss.com/docs  
4. SQLite. (2024). *SQLite Documentation*. https://www.sqlite.org/docs.html  
5. McKinney, W. (2018). *Python for Data Analysis* (2nd ed.). O'Reilly.  
6. Fowler, M. (2002). *Patterns of Enterprise Application Architecture*. Addison-Wesley.  
7. Pressman, R. (2019). *Software Engineering: A Practitioner's Approach* (9th ed.). McGraw-Hill.  
8. Sommerville, I. (2016). *Software Engineering* (10th ed.). Pearson.  
9. Kimball, R., & Ross, M. (2013). *The Data Warehouse Toolkit* (3rd ed.). Wiley.  
10. Rossum, G. van, & Drake, F. L. (2009). *The Python Language Reference Manual*. Network Theory.  
11. OWASP. (2023). *OWASP Top 10 Web Application Security Risks*. https://owasp.org/  
12. Newman, S. (2021). *Building Microservices* (2nd ed.). O'Reilly.  
13. NIST. (2020). *SP 800-53 Security and Privacy Controls*. https://csrc.nist.gov/  
14. ISO. (2011). *ISO/IEC 25010: Systems and software quality models*.  
15. Fielding, R. (2000). *Architectural Styles and the Design of Network-based Software Architectures* (Doctoral dissertation). UC Irvine.

---

# Annexes

## Annexe A - Donnees CSV (schema de champs)
- products_info.csv : product_category, product_name, supplier, lead_time_days, reorder_level, seasonality  
- supermarket_sales_usa.csv : order_id, date, region, state, city, product_category, product_name, units_sold, unit_price, total_sales, cost_price, profit, customer_segment, promotion, store_size  
- regions_demographics.csv : region, state, city, population, median_income, urbanization_level

## Annexe B - Commandes utiles
- `python manage.py load_products`  
- `python manage.py load_regions`  
- `python manage.py load_sales`  
- `python manage.py createsuperuser`  

## Annexe C - Plan de soutenance (15-20 minutes)
1. Titre, contexte, equipe  
2. Problematique et objectifs  
3. Architecture et modules  
4. Donnees et methode d'import  
5. Resultats (graphes et indicateurs)  
6. Points forts / limites  
7. Perspectives  
8. Conclusion
