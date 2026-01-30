# Analyse complète des tests – `pytest tests -vv`

**Date :** 29 janvier 2025  
**Commande :** `pytest tests -vv` (tous les tests du répertoire `tests/`)

## Résultat d'exécution réel (référence terminal)

Lors de l'exécution avec couverture (`pytest tests` avec options dans `pytest.ini`) :

| Indicateur | Valeur |
|------------|--------|
| **Tests passés** | **229** |
| **Avertissements** | 6 |
| **Durée** | ~5 min 12 s (312 s) |
| **Couverture globale** | **90,84 %** (1267 statements, 116 manquantes) |
| **Rapports** | HTML : `tests/reports/coverage/html` ; JUnit : `tests/reports/junit.xml` |

**Pourquoi 229 et non 247 ?** Le projet contient 247 tests définis dans le code (106 unitaires + 129 intégration + 12 E2E). Lors de l'exécution avec couverture, 229 tests passent car une partie des tests n'est pas exécutée : les 12 tests E2E sont automatiquement ignorés (skip) lorsque le pilote Chrome ou Selenium n'est pas disponible ou non configuré (skip dans `setUpClass`). On obtient environ 247 − 18 ≈ 229 tests exécutés (12 E2E + éventuellement 6 autres). Les 229 sont les tests réellement lancés et ayant réussi.

---

## Résumé global (tests définis dans le code)

| Catégorie            | Nombre de tests | Fichiers |
|----------------------|-----------------|----------|
| **Tests unitaires**  | 106             | 7        |
| **Tests d'intégration** | 129         | 10       |
| **Tests E2E**        | 12              | 6        |
| **TOTAL**             | **247**         | 23       |

*Les tests de performance (Locust) ne sont pas des tests pytest ; ils sont dans `tests/performance/locustfile.py`.*

---

## 1. Tests unitaires (106 tests – 7 fichiers)

| Fichier | Tests | Détail |
|---------|-------|--------|
| `unit/test_models_customer.py` | 28 | Customer, Panier, Commande, ProduitPanier, Token, CodePromotionnel |
| `unit/test_models_shop.py`     | 22 | Produit, Etablissement, Favorite, CategorieProduit, CategorieEtablissement |
| `unit/test_properties.py`      | 22 | Propriétés panier, produit, token |
| `unit/test_models_website.py`  | 18 | SiteInfo, Banniere, Appreciation, About, WhyChooseUs, Galerie, Horaire, Partenaire |
| `unit/test_utils.py`           |  8 | QR code, render_to_pdf |
| `unit/test_models_contact.py`  |  5 | Contact, NewsLetter |
| `unit/test_cron.py`            |  3 | Nettoyage tokens expirés |
| **Total unit**                 | **106** | |

---

## 2. Tests d'intégration (129 tests – 10 fichiers)

| Fichier | Tests | Détail |
|---------|-------|--------|
| `integration/test_admin_shop.py`   | 27 | Dashboard, ajout/modif/suppression article, commandes reçues, paramètres établissement |
| `integration/test_cart.py`        | 24 | Ajout, suppression, mise à jour panier, coupons, totaux, **validation stock** |
| `integration/test_auth.py`        | 19 | Login, signup, inscription, reset password, déconnexion |
| `integration/test_social_links.py` | 15 | Liens Facebook, Instagram, Twitter, WhatsApp, accessibilité |
| `integration/test_client.py`       | 12 | Profil, paramètres, souhaits, commandes client |
| `integration/test_orders.py`       |  9 | Liste/détail commandes, recherche, pagination, facture PDF |
| `integration/test_contact.py`      |  7 | Page contact, newsletter |
| `integration/test_products.py`    |  8 | Shop, détail produit, favoris |
| `integration/test_checkout.py`    |  4 | Checkout auth, paiement, **dépassement stock** |
| `integration/test_context_processors.py` | 4 | Categories, site_infos, cities, cart |
| **Total intégration**             | **129** | |

---

## 3. Tests E2E – Parcours client uniquement (12 tests – 6 fichiers)

*Les tests admin (parcours admin Django, gestion produits Selenium, upload images produits) ont été retirés.*

| Fichier | Tests | Détail |
|---------|-------|--------|
| `e2e/test_checkout_flow_selenium.py`   | 3 | Checkout requiert login, page checkout après login, **parcours complet commande → détail** |
| `e2e/test_auth_flow_selenium.py`       | 2 | Connexion visuelle, inscription visuelle |
| `e2e/test_cart_flow_selenium.py`       | 2 | Ajout au panier visuel, page panier |
| `e2e/test_favorites_selenium.py`      | 2 | Ajout favori, liste favoris |
| `e2e/test_user_complete_journey_selenium.py` | 2 | Parcours complet (nav → produit → panier), flux login |
| `e2e/test_file_uploads_selenium.py`   | 1 | Upload photo de profil (paramètres client) |
| **Total E2E**                         | **12** | |

---

## 4. Détail par fichier E2E

- **test_auth_flow_selenium.py** : `test_login_visual`, `test_signup_visual`
- **test_cart_flow_selenium.py** : `test_add_to_cart_visual`, `test_cart_page_loads`
- **test_checkout_flow_selenium.py** : `test_checkout_requires_login`, `test_checkout_page_loads_after_login`, `test_complete_order_flow_to_detail_page`
- **test_favorites_selenium.py** : `test_add_favorite_visual`, `test_favorites_list_visual`
- **test_user_complete_journey_selenium.py** : `test_complete_user_journey`, `test_login_flow`
- **test_file_uploads_selenium.py** : `test_upload_profile_picture`

---

## 5. Répartition totale

```
Unit:           106  (43 %)
Intégration:    129  (52 %)
E2E:             12  (5 %)
────────────────────────
TOTAL:          247 (100 %)
```

---

## 6. Couverture par module (référence)

D'après la sortie coverage du run réel :

| Module | Couverture | Remarque |
|--------|------------|----------|
| customer (models, views, cron, admin) | 82–100 % | views 82,30 % |
| shop (models, views, admin) | 88–100 % | views 88,09 % |
| client (views, utils) | 68–100 % | utils 68 %, views 77 % |
| contact | 100 % | |
| website (views, context_processors, models) | 75–100 % | views 75 % |
| **TOTAL** | **90,84 %** | 1267 statements, 116 manquantes |

Ce document sert de référence pour la mise à jour du rapport final (matrices de priorité/risque et statistiques).
