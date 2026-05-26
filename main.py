import sys
from PySide6.QtWidgets import QApplication
from gui.main_window import MainWindow


"""
TODO:
- Gestion erreurs - que se passe-t-il si l'utilisateur choisit un preprocess qui n'est pas compatible avec les données (ex : log de données négatives) ?
- Mise en forme propre
- Améliorer les performances d'affichage du tableau (passer en QTableView)
- Ajouter les fichiers xlsx comme datasets (maybe json aussi ?) - A voir les différences que ça implique
- Test des calculs en comparant avec dataset de profilage des stups
- Test des erreurs utilisateurs
- Ajouter un test ANOVA pour sélectionner les features ?
"""

def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()