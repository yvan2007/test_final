# Tests E2E avec Selenium

## Pourquoi Selenium plutôt que Playwright ?

**Selenium** est recommandé pour les tests E2E Django car :
- ✅ **Intégration native** : Django fournit `LiveServerTestCase` et `SeleniumTestCase` 
- ✅ **Synchrone** : Pas de problèmes async comme avec Playwright
- ✅ **Mature et stable** : Utilisé depuis longtemps avec Django
- ✅ **Support multi-navigateurs** : Chrome, Firefox, Edge, Safari

**Playwright** est plus moderne mais :
- ❌ Problèmes avec le contexte async de Django
- ❌ Nécessite des workarounds complexes
- ✅ Plus rapide et moderne (mais moins compatible avec Django)

## Installation

```bash
pip install selenium webdriver-manager
```

## Utilisation

Les tests Selenium utilisent `LiveServerTestCase` de Django qui :
1. Lance un serveur Django réel en arrière-plan
2. Crée une base de données de test isolée
3. Exécute les tests contre ce serveur live
4. Nettoie automatiquement après les tests

### Exemple de test

```python
from django.test import LiveServerTestCase
from selenium import webdriver

class TestAuthFlowSelenium(LiveServerTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.selenium = webdriver.Chrome()
    
    def test_login(self):
        self.selenium.get(f"{self.live_server_url}/customer/")
        # ... vos tests ...
```

## Exécution

```bash
# Tous les tests E2E (Selenium)
pytest tests/e2e/ -m e2e -vv

# Un fichier spécifique
pytest tests/e2e/test_auth_flow_selenium.py -vv

# Avec Chrome headless (recommandé pour CI/CD)
pytest tests/e2e/ -m e2e --headless
```

## Configuration

Les tests Selenium sont configurés pour :
- Mode headless (pas de fenêtre visible)
- Timeout de 10 secondes
- Taille de fenêtre 1920x1080
- Désactivation du sandbox Chrome (pour CI/CD)

## Migration depuis Playwright

Pour migrer vos tests Playwright vers Selenium :

1. Remplacer `Page` par `self.selenium`
2. Utiliser `self.live_server_url` au lieu de `live_server.url`
3. Utiliser les méthodes Selenium : `find_element()`, `send_keys()`, `click()`
4. Utiliser `WebDriverWait` pour les attentes

## Avantages

- ✅ Tests fonctionnels contre un serveur réel
- ✅ Pas de problèmes async
- ✅ Intégration native Django
- ✅ Support multi-navigateurs
- ✅ Compatible avec CI/CD

