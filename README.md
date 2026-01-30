# 🧪 CoolDeal – Tests & Validation

Suite de tests complète pour le projet **CoolDeal** (e-commerce), conforme aux modules **Test et Validation de Logiciel**. Ce dépôt contient les tests automatisés (unitaires, intégration, E2E, performance) et les outils pour les exécuter et générer les rapports.

---

## 📍 Emplacement du dossier de tests

Tous les tests sont regroupés dans le dossier **`tests`** à la racine du projet :

```
cod_test/
├── tests/                    ← 📂 Dossier de tests (emplacement principal)
│   ├── unit/                 ← Tests unitaires (106 tests)
│   ├── integration/          ← Tests d'intégration / fonctionnels (129 tests)
│   ├── e2e/                  ← Tests End-to-End Selenium (12 tests)
│   ├── performance/          ← Tests de charge Locust
│   ├── conftest.py           ← Configuration pytest & fixtures
│   └── reports/              ← Rapports générés (HTML, couverture, JUnit)
├── manage.py
├── requirements_test.txt     ← Dépendances pour les tests
├── run_tests.py              ← Script pour lancer les tests
└── pytest.ini                 ← Configuration pytest
```

**Chemin complet (exemple Windows) :**  
`Test final (site)\cod_test\tests`  
**Dans le dépôt GitHub :** `cod_test/tests` (ou `tests/` si la racine du repo est `cod_test`).

---

## ⚙️ Prérequis

- **Python 3.10+**
- **Django** (projet configuré avec `cooldeal.settings`)
- **Chrome** (pour les tests E2E Selenium, optionnel)

---

## 🚀 Installation (après clonage du repo)

```bash
# 1. Se placer dans le dossier du projet
cd cod_test

# 2. Créer et activer un environnement virtuel (recommandé)
python -m venv venv

# Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# Windows (cmd)
venv\Scripts\activate.bat

# Linux / macOS
source venv/bin/activate

# 3. Installer les dépendances du projet (Django, etc.)
pip install -r requirements.txt

# 4. Installer les dépendances des tests
pip install -r requirements_test.txt
```

---

## ▶️ Exécution des tests

### Option 1 : Script interactif (recommandé pour débuter)

```bash
python run_tests.py
```

Le script propose : **all** | **unit** | **integration** | **e2e** | **coverage**.

### Option 2 : Tous les tests (avec couverture)

```bash
pytest tests/ -vv --cov=customer --cov=shop --cov=client --cov=contact --cov=website --cov-report=term-missing --cov-report=html:tests/reports/coverage/html
```

### Option 3 : Par type de test

| Type | Commande | Description |
|------|----------|-------------|
| **Tous** | `pytest tests/ -vv` | Tous les tests (unit + intégration + E2E si Chrome dispo) |
| **Unitaires** | `pytest tests/unit/ -m unit -vv` | 106 tests (modèles, propriétés, utils, cron) |
| **Intégration** | `pytest tests/integration/ -m integration -vv` | 129 tests (auth, panier, checkout, commandes, etc.) |
| **E2E** | `pytest tests/e2e/ -m e2e -vv` | 12 tests Selenium (parcours client dans le navigateur) |
| **Performance** | Voir section ci-dessous | Locust (charge) |

### Option 4 : Un seul fichier ou un seul test

```bash
# Un fichier
pytest tests/integration/test_cart.py -vv

# Un test précis
pytest tests/integration/test_cart.py::TestAddToCart::test_add_to_cart_success -vv
```

---

## 📊 Couverture et rapports

- **Couverture en terminal :** incluse avec les commandes ci-dessus (`--cov-report=term-missing`).
- **Rapport HTML couverture :** `tests/reports/coverage/html/index.html` (à ouvrir dans un navigateur).
- **Rapport HTML tests :** `tests/reports/test_reports/report.html`.
- **JUnit XML :** `tests/reports/junit.xml` (pour CI/CD).

Couverture typique sur les tests exécutés : **~90 %** (customer, shop, client, contact, website).

---

## 🌐 Tests de performance (Locust)

Les tests de charge sont dans **`tests/performance/locustfile.py`**.

```bash
# 1. Le serveur Django doit être lancé (autre terminal)
python manage.py runserver

# 2. Lancer Locust (interface web sur http://localhost:8089)
locust -f tests/performance/locustfile.py --host=http://localhost:8000
```

Ouvrir `http://localhost:8089` dans le navigateur pour configurer et lancer les scénarios de charge.

---

## 📁 Résumé des types de tests

| Dossier | Rôle | Outil | Nombre (indicatif) |
|---------|------|--------|---------------------|
| `tests/unit/` | Tests unitaires (modèles, logique métier) | pytest | 106 |
| `tests/integration/` | Tests fonctionnels (vues, API, flux) | pytest + Django client | 129 |
| `tests/e2e/` | Parcours complets dans le navigateur | pytest + Selenium | 12 |
| `tests/performance/` | Charge et montée en charge | Locust | Scénarios |

**Total : 247 tests** définis. Lors d’une exécution sans Chrome/Selenium, une partie des tests E2E peut être ignorée ; on observe alors environ **229 tests exécutés**. Voir `tests/ANALYSE_TESTS_PYTEST.md` pour le détail.

---

## 📄 Documentation complémentaire

- **`tests/README.md`** – Détails sur la structure des tests et les marqueurs pytest.
- **`tests/ANALYSE_TESTS_PYTEST.md`** – Analyse des tests (nombre par type, couverture, pourquoi 229 vs 247).
- **`tests/VERIFICATION_COMPLETE.md`** – Vérification de la suite de tests.
- **Rapport Word** – Généré par `python generate_final_report.py` (matrices de priorité/risque, statistiques).

---

## 🔧 Configuration

- **`pytest.ini`** – Options pytest, marqueurs (`unit`, `integration`, `e2e`), chemins de rapports.
- **`tests/conftest.py`** – Fixtures partagées, configuration Django pour les tests.

---

## ✅ Checklist rapide (GitHub / nouvelle machine)

1. Cloner le dépôt.
2. `cd cod_test`
3. `python -m venv venv` puis activer le venv.
4. `pip install -r requirements.txt` et `pip install -r requirements_test.txt`
5. `pytest tests/ -vv` (ou `python run_tests.py`).
6. Pour les tests E2E : avoir Chrome installé (et éventuellement ChromeDriver).
7. Pour la performance : lancer le serveur puis `locust -f tests/performance/locustfile.py --host=http://localhost:8000`.

---

*Projet CoolDeal – Test et Validation de Logiciel*
