# Supermarchés GVS

Plateforme de gestion pour supermarchés : ventes, stock, utilisateurs et rapports. Application Django avec tableaux de bord par rôle (Administrateur, Gérant, Caissier), point de vente (POS) et graphiques d’analyse.

---

## Fonctionnalités

- **Authentification** : connexion par rôle (Administrateur, Gérant, Caissier) avec redirection vers le bon tableau de bord.
- **Dashboard Administrateur** : vue d’ensemble (produits, ventes, utilisateurs), graphiques (ventes par région/catégorie, tendance, profit), gestion des utilisateurs, tableau des ventes récentes, rapports 7 jours, configuration système.
- **Dashboard Gérant** : alertes stock bas, graphiques (stock par catégorie, état des stocks, performance par région, tendance ventes), top produits, commandes de réapprovisionnement.
- **Dashboard Caissier** : indicateurs du jour, graphiques (ventes par heure, top produits, ventes hebdomadaires), accès rapide au point de vente.
- **Point de vente (POS)** : recherche par code-barres ou nom, panier, validation de vente avec mise à jour du stock et enregistrement des ventes.
- **Rapports** : historique des ventes, rapport quotidien, rapport mensuel.
- **Gestion** : utilisateurs (CRUD, export CSV), produits (CRUD, code-barres), catégories et fournisseurs.
- **Géographie** : régions/démographie pour l’analyse des ventes par zone.

---

## Stack technique

- **Backend** : Django 4.2+
- **Base de données** : SQLite (par défaut)
- **Frontend** : Tailwind CSS (CDN), Chart.js pour les graphiques
- **Dépendances** : `django-widget-tweaks`, `pandas` (pour l’import des données)

---

## Structure du projet

```
supermarchesgvs/
├── manage.py
├── supermarche_sgvs/       # Paramètres Django (settings, urls)
├── users/                  # Authentification, profils, rôles
├── ventes/                 # Ventes, dashboards, POS, rapports
├── stock/                   # Produits, catégories, fournisseurs
├── geographie/              # Régions et données démographiques
├── data/                    # Fichiers CSV d’import
│   ├── products_info.csv
│   ├── supermarket_sales_usa.csv
│   └── regions_demographics.csv
├── scripts/                 # Scripts d’import optionnels
└── README.md
```

---

## Prérequis

- Python 3.10+
- pip

---

## Installation

1. **Cloner le dépôt** (ou se placer dans le dossier du projet)

```bash
cd supermarchesgvs
```

2. **Créer un environnement virtuel** (recommandé)

```bash
python3 -m venv venv
source venv/bin/activate   # Linux / macOS
# ou : venv\Scripts\activate   # Windows
```

3. **Installer les dépendances**

```bash
pip install django django-widget-tweaks pandas
```

4. **Appliquer les migrations**

```bash
python manage.py migrate
```

5. **Charger les données initiales**

- Produits (catégories, fournisseurs, produits depuis les CSV) :

```bash
python manage.py load_products
```

- Régions (optionnel, si vous utilisez les données géographiques) :

```bash
python manage.py load_regions
```

6. **Créer un superutilisateur** (premier compte administrateur)

```bash
python manage.py createsuperuser
```

7. **Attacher un profil « Administrateur »** au superutilisateur  
   Via l’admin Django (`/admin/`) : modifier le `UserProfile` de cet utilisateur et mettre le rôle à **Administrateur**.  
   Ou utiliser la commande métier si elle existe (ex. `create_user_profiles`).

---

## Lancer l’application

```bash
python manage.py runserver
```

- **Application** : http://127.0.0.1:8000/
- **Connexion** : http://127.0.0.1:8000/users/login/  
  Après connexion, vous êtes redirigé selon votre rôle (admin → `/ventes/admin/`, gérant → `/ventes/gerant/`, caissier → `/ventes/caissier/`).

---

## Rôles et accès

| Rôle           | Accès principal                                                                 |
|----------------|----------------------------------------------------------------------------------|
| **Administrateur** | Dashboard admin, utilisateurs, produits, ventes, rapports, paramètres, sauvegarde |
| **Gérant**     | Dashboard gérant, produits, catégories, fournisseurs, caisse, alertes stock      |
| **Caissier**   | Dashboard caissier, point de vente, historique des ventes                       |

---

## Données (CSV)

- **`data/products_info.csv`** : catégories, noms de produits, fournisseurs, délais et seuils (utilisé par `load_products`).
- **`data/supermarket_sales_usa.csv`** : ventes type USA (commandes, produits, prix, coûts) pour enrichir les produits et, si un import ventes existe, pour peupler les ventes.
- **`data/regions_demographics.csv`** : régions / démographie (utilisé par `load_regions` si configuré).

Réimporter les produits après modification des CSV :

```bash
python manage.py load_products
```

---

## Licence

Projet à usage éducatif / interne. Adapter selon vos besoins.
