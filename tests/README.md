# 📂 Dossier des tests – CoolDeal

Ce dossier contient **toute la suite de tests** du projet CoolDeal. Pour **installer les dépendances** et **exécuter les tests**, voir le **README principal** à la racine du projet : **[../README.md](../README.md)**.

---

## 📍 Emplacement

- **Dans le projet :** `cod_test/tests`
- **Chemin complet (exemple) :** `Test final (site)\cod_test\tests`

---

## 📁 Structure du dossier `tests/`

```
tests/
├── unit/              # Tests unitaires (106 tests)
│   ├── test_models_customer.py
│   ├── test_models_shop.py
│   ├── test_models_website.py
│   ├── test_models_contact.py
│   ├── test_properties.py
│   ├── test_utils.py
│   └── test_cron.py
├── integration/       # Tests d'intégration / fonctionnels (129 tests)
│   ├── test_auth.py
│   ├── test_cart.py
│   ├── test_checkout.py
│   ├── test_orders.py
│   ├── test_products.py
│   ├── test_client.py
│   ├── test_contact.py
│   ├── test_admin_shop.py
│   ├── test_social_links.py
│   └── test_context_processors.py
├── e2e/               # Tests End-to-End Selenium (12 tests – parcours client)
│   ├── test_auth_flow_selenium.py
│   ├── test_cart_flow_selenium.py
│   ├── test_checkout_flow_selenium.py
│   ├── test_favorites_selenium.py
│   ├── test_user_complete_journey_selenium.py
│   ├── test_file_uploads_selenium.py
│   └── helpers.py
├── performance/       # Tests de charge
│   └── locustfile.py
├── conftest.py        # Configuration pytest & fixtures partagées
├── reports/           # Rapports générés (HTML, couverture, JUnit)
├── README.md          # Ce fichier
├── ANALYSE_TESTS_PYTEST.md
└── VERIFICATION_COMPLETE.md
```

---

## ▶️ Rappel des commandes (dépôt racine = `cod_test`)

| Action | Commande |
|--------|----------|
| Tous les tests | `pytest tests/ -vv` |
| Unitaires | `pytest tests/unit/ -m unit -vv` |
| Intégration | `pytest tests/integration/ -m integration -vv` |
| E2E | `pytest tests/e2e/ -m e2e -vv` |
| Avec couverture | `pytest tests/ -vv --cov=...` (voir [../README.md](../README.md)) |
| Script interactif | `python run_tests.py` (depuis `cod_test/`) |

---

Pour l’installation, les prérequis et le détail des commandes : **[../README.md](../README.md)**.
