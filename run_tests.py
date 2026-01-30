"""
Script principal pour lancer tous les tests
Génère les rapports et statistiques
"""
import subprocess
import sys
import os
from pathlib import Path


def run_command(cmd, description):
    """Exécute une commande et affiche le résultat"""
    print(f"\n{'='*60}")
    print(f"🔍 {description}")
    print(f"{'='*60}\n")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print("Erreurs:", result.stderr)
    return result.returncode == 0


def main():
    """Fonction principale"""
    print("\n" + "="*60)
    print("🧪 SUITE DE TESTS COMPLÈTE - COOLDEAL E-COMMERCE")
    print("="*60)
    print("\nConforme aux modules 1 et 2 : Test et Validation de Logiciel")
    print("\nTypes de tests :")
    print("  ✅ Tests unitaires (boîte blanche)")
    print("  ✅ Tests d'intégration (boîte noire)")
    print("  ✅ Tests End-to-End (Playwright)")
    print("  ✅ Tests de performance (Locust)")
    print("\n" + "="*60 + "\n")
    
    # Créer les dossiers de rapports si nécessaire
    reports_dir = Path("tests/reports")
    reports_dir.mkdir(parents=True, exist_ok=True)
    
    # Options de test
    test_options = {
        "all": "Lancer tous les tests",
        "unit": "Tests unitaires uniquement",
        "integration": "Tests d'intégration uniquement",
        "e2e": "Tests E2E uniquement",
        "coverage": "Tests avec couverture de code",
    }
    
    if len(sys.argv) > 1:
        choice = sys.argv[1]
    else:
        print("Options disponibles :")
        for key, desc in test_options.items():
            print(f"  {key}: {desc}")
        choice = input("\nVotre choix (all par défaut) : ").strip() or "all"
    
    # Construire la commande pytest
    base_cmd = "python -m pytest"
    
    if choice == "unit":
        cmd = f"{base_cmd} tests/unit/ -m unit -vv"
    elif choice == "integration":
        cmd = f"{base_cmd} tests/integration/ -m integration -vv"
    elif choice == "e2e":
        cmd = f"{base_cmd} tests/e2e/ -m e2e -vv"
    elif choice == "coverage":
        cmd = f"{base_cmd} -vv --cov=customer --cov=shop --cov=client --cov=contact --cov=website --cov-report=term-missing --cov-report=html:tests/reports/coverage/html"
    else:  # all
        cmd = f"{base_cmd} tests/ -vv --cov=customer --cov=shop --cov=client --cov=contact --cov=website --cov-report=term-missing --cov-report=html:tests/reports/coverage/html --cov-report=xml:tests/reports/coverage/coverage.xml"
    
    # Lancer les tests
    success = run_command(cmd, f"Exécution des tests ({choice})")
    
    # Afficher les résultats
    print("\n" + "="*60)
    if success:
        print("✅ TESTS TERMINÉS AVEC SUCCÈS")
    else:
        print("❌ CERTAINS TESTS ONT ÉCHOUÉ")
    print("="*60)
    
    # Informations sur les rapports
    print("\n📊 Rapports générés :")
    print(f"  - HTML : tests/reports/test_reports/report.html")
    print(f"  - Couverture : tests/reports/coverage/html/index.html")
    print(f"  - JUnit XML : tests/reports/junit.xml")
    
    # Générer le rapport détaillé
    print("\n📄 Génération du rapport détaillé...")
    try:
        from generate_report import generate_detailed_report
        generate_detailed_report()
        print("✅ Rapport détaillé généré : tests/reports/test_reports/detailed_report.html")
    except ImportError:
        print("⚠️  Module generate_report non trouvé, rapport détaillé ignoré")
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())


