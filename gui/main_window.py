from PySide6.QtWidgets import (
    QGridLayout, QHBoxLayout, QWidget, QVBoxLayout, QPushButton, QLabel, QFileDialog, QMessageBox, 
    QTableWidget, QTableWidgetItem, QListWidget, QListWidgetItem, QComboBox
)
from PySide6.QtCore import Qt
from data.io import load_csv, save_csv
from processing.preprocess import norm_somme
from processing.pipeline import run_pipeline
import os

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Outil pour prétraitement de données")
        self.resize(1000, 700)

        """Layout principal"""
        layout = QVBoxLayout()

        """HEADER"""
        header_layout = QHBoxLayout()
        header_widget = QWidget()
        header_widget.setObjectName("header")
        header_widget.setLayout(header_layout)
        #Boutton charger csv/xlsx
        self.btn_load = QPushButton("Choisir un fichier")
        self.btn_load.clicked.connect(self.load_file)
        self.btn_load.setProperty("class", "header_button")
        header_layout.addWidget(self.btn_load)
        #Label
        self.label = QLabel("Aucun fichier chargé")
        header_layout.addWidget(self.label)
        layout.addWidget(header_widget)
        #Bouton help
        self.btn_help = QPushButton("?")
        self.btn_help.clicked.connect(self.show_help)
        self.btn_help.setProperty("class", "help")
        self.btn_help.setFixedSize(40, 40)
        #self.btn_help.setAlignment(Qt.AlignRight)
        header_layout.addWidget(self.btn_help)

        """CENTRE"""
        center_layout = QHBoxLayout()
        #GAUCHE : boutons preprocess
        preprocess_layout = QGridLayout()
        preprocess_widget = QWidget()
        preprocess_widget.setObjectName("preprocess_widget")
        preprocess_widget.setLayout(preprocess_layout)
        #Bouton pour normalisation par la somme des aires
        self.btn_norm_somme = QPushButton("Normalisation par\nla somme des aires")
        self.btn_norm_somme.clicked.connect(self.norm_somme)
        self.btn_norm_somme.setProperty("class", "preprocess_button")
        preprocess_layout.addWidget(self.btn_norm_somme, 0, 0)

        #Boutton pour la normalisation par le standard interne
        self.btn_norm_std_interne = QPushButton("Normalisation par\nle standard interne")
        self.btn_norm_std_interne.clicked.connect(self.norm_std_interne)
        self.btn_norm_std_interne.setProperty("class", "preprocess_button")
        preprocess_layout.addWidget(self.btn_norm_std_interne, 0, 1)

        #Boutton pour faire la racine carrée
        self.btn_sqrt_root = QPushButton("Racine carrée")
        self.btn_sqrt_root.clicked.connect(self.sqrt_root)
        self.btn_sqrt_root.setProperty("class", "preprocess_button")
        preprocess_layout.addWidget(self.btn_sqrt_root, 1, 0)

        #Boutton pour faire le log
        self.btn_log_transform = QPushButton("Logarithme")
        self.btn_log_transform.clicked.connect(self.log_transform)
        self.btn_log_transform.setProperty("class", "preprocess_button")
        preprocess_layout.addWidget(self.btn_log_transform, 1, 1)

        #Boutton pour faire le z-score
        self.btn_z_score = QPushButton("Z-score")
        self.btn_z_score.clicked.connect(self.z_score)
        self.btn_z_score.setProperty("class", "preprocess_button")
        preprocess_layout.addWidget(self.btn_z_score, 1, 2)

        #Boutton pour faire Min-max
        self.btn_min_max = QPushButton("Min-max")
        self.btn_min_max.clicked.connect(self.min_max)
        self.btn_min_max.setProperty("class", "preprocess_button")
        preprocess_layout.addWidget(self.btn_min_max, 2, 0)

        #Boutton pour centrée à la moyenne
        self.btn_center_mean = QPushButton("Centré à la moyenne")
        self.btn_center_mean.clicked.connect(self.center_mean)
        self.btn_center_mean.setProperty("class", "preprocess_button")
        preprocess_layout.addWidget(self.btn_center_mean, 0, 2)

        #DROITE : paramètres preprocess
        param_layout = QVBoxLayout()
        #Liste des colones à exclure du preprocess
        self.col_exclude_list = QListWidget()
        self.col_exclude_list.setProperty("class", "tableaux")
        param_layout.addWidget(self.col_exclude_list)
        self.col_exclude_list.hide()  # On cache la liste tant qu'aucun fichier n'est chargé
        self.col_exclude_list_placeholder = QLabel("Chargez un fichier CSV pour afficher les colonnes")
        self.col_exclude_list_placeholder.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.col_exclude_list_placeholder.setProperty("class", "placeholder")
        param_layout.addWidget(self.col_exclude_list_placeholder)

        #Liste pour choisir le standard interne
        self.std_interne_combo = QComboBox()
        self.std_interne_combo.setPlaceholderText("Choisir une colonne pour le standard interne")
        self.std_interne_combo.setProperty("class", "tableaux")
        param_layout.addWidget(self.std_interne_combo)

        #Ajout centre
        center_layout.addWidget(preprocess_widget)
        center_layout.addLayout(param_layout)
        layout.addLayout(center_layout)

        """TABLEAU"""
        #Tableau pour afficher les données
        self.table = QTableWidget()
        self.table.setProperty("class", "tableaux")
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #f2f2f2;             /* gris clair */
                alternate-background-color: #e6e6e6;   /* gris un peu plus foncé */
                gridline-color: #c0c0c0;
            }
        """)
        layout.addWidget(self.table)
        self.table.hide()  # On cache le tableau tant qu'aucun fichier n'est chargé
        self.table_placeholder = QLabel("Chargez un fichier CSV pour afficher les données")
        self.table_placeholder.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.table_placeholder.setProperty("class", "placeholder")
        layout.addWidget(self.table_placeholder)
        self.setLayout(layout)

        #Données
        self.df = None

        #Preprocess choisis
        self.selected_preprocess = {}

        """FOOTER"""
        footer_widget = QWidget()
        footer_widget.setObjectName("footer")

        # Layout principal du footer : 2 colonnes
        footer_layout = QHBoxLayout(footer_widget)

        # --- Colonne gauche ---
        left_col = QVBoxLayout()

        # Label preprocess
        self.preprocess_label = QLabel("Prétraitements choisis : Aucun")
        left_col.addWidget(self.preprocess_label)

        # Ligne avec Actualiser + Supprimer
        left_buttons = QHBoxLayout()

        self.btn_update_preview = QPushButton("Actualiser les données")
        self.btn_update_preview.clicked.connect(self.update_preview)
        self.btn_update_preview.setProperty("class", "footer_button")
        left_buttons.addWidget(self.btn_update_preview)

        self.btn_supr_preprocess = QPushButton("Supprimer les\nprétraitements choisis")
        self.btn_supr_preprocess.clicked.connect(self.supr_preprocess)
        self.btn_supr_preprocess.setProperty("class", "footer_button")
        left_buttons.addWidget(self.btn_supr_preprocess)

        left_col.addLayout(left_buttons)

        # Ajouter la colonne gauche au footer
        footer_layout.addLayout(left_col)

        # --- Colonne droite ---
        self.btn_save_preprocessed = QPushButton("Enregistrer les\ndonnées prétraitées")
        self.btn_save_preprocessed.clicked.connect(self.save_preprocessed)
        self.btn_save_preprocessed.setProperty("class", "footer_button")

        # On pousse le bouton à droite
        footer_layout.addStretch()
        footer_layout.addWidget(
            self.btn_save_preprocessed,
            alignment=Qt.AlignBottom | Qt.AlignRight
        )

        # Ajouter le footer au layout principal
        layout.addWidget(footer_widget)

        #Styles
        self.setup_styles()

    def load_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
        self,
        "Ouvrir un fichier CSV",
        "",
        "CSV Files (*.csv)"
        )

        #On gère si l'utilisateur annule la sélection de fichier
        if not file_path:
            QMessageBox.warning(self, "Aucun fichier sélectionné", "Veuillez sélectionner un fichier CSV.")
            return

        #Loader le fichier et afficher les dimensions
        try:
            self.df = load_csv(file_path)

            filename = os.path.basename(file_path)

            self.label.setText(
                f"Fichier chargé : {filename}"
            )

            #Enlever le placeholder
            self.col_exclude_list_placeholder.hide()
            self.table_placeholder.hide()
            self.table.show()
            self.col_exclude_list.show()

            #Afficher les données dans le tableau
            self.display_data(self.df)

            #Remplir la liste des colones à exclure
            self.populate_columns_list()

        #Gérer si l'user charge un fichier non csv ou si le fichier n'a pas la bonne extension
        except Exception as e:
            QMessageBox.critical(self, "Erreur de chargement", f"Impossible de charger le fichier : {str(e)}")
            self.label.setText("Aucun fichier chargé")

    def show_help(self):
        QMessageBox.information(self, "Aide", "L'application s'utilise de la manière suivante :\n\n1. Cliquez sur 'Choisir un fichier' pour charger un fichier CSV contenant vos données.\n2. Sélectionnez les prétraitements que vous souhaitez appliquer en cliquant sur les boutons correspondants.\n3. Si nécessaire, sélectionnez les colonnes à exclure du prétraitement et/ou une colonne pour le standard interne.\n4. Vous pouvez cliquer sur 'Actualiser les données' pour voir un aperçu des données prétraitées.\n5. Si vous souhaitez supprimer les prétraitements choisis, cliquez sur 'Supprimer les prétraitements choisis'.\n6. Une fois satisfait du prétraitement, cliquez sur 'Enregistrer les données prétraitées' pour sauvegarder le résultat dans un nouveau fichier CSV.\n\n-----------------------------------------------------------------\n\nPour toute question ou problème, n'hésitez pas à contacter le développeur à l'adresse email suivante : romain.delbarre@unil.ch")

    def populate_columns_list(self):
        self.col_exclude_list.clear()
        self.std_interne_combo.clear()

        if self.df is not None:
            for col in self.df.columns:
                item = QListWidgetItem(col)
                item.setCheckState(Qt.Unchecked)  # Non coché par défaut
                self.col_exclude_list.addItem(item)
        
            #Mettre à jour la combo box pour le standard interne
            self.std_interne_combo.addItem("Aucun standard interne")
            self.std_interne_combo.addItems(self.df.columns)
        
    def get_excluded_cols(self):
        excluded_col = []
        for i in range(self.col_exclude_list.count()):
            item = self.col_exclude_list.item(i)
            if item.checkState() == Qt.Checked:
                excluded_col.append(item.text())

        #Colonne du standard interne à exclure du preprocess automatiquement
        internal_std = self.get_internal_standard()
        if internal_std is not None and internal_std not in excluded_col:
            excluded_col.append(internal_std)

        return excluded_col

    def display_data(self, df):
        MAX_ROWS = 1000
        MAX_COLS = 100

        rows = min(df.shape[0], MAX_ROWS)
        cols = min(df.shape[1], MAX_COLS)

        self.table.setRowCount(rows)
        self.table.setColumnCount(cols)

        self.table.setHorizontalHeaderLabels(df.columns[:cols])

        for row in range(rows):
            for col in range(cols):
                value = str(df.iat[row, col])
                self.table.setItem(row, col, QTableWidgetItem(value))

        if df.shape[0] > MAX_ROWS or df.shape[1] > MAX_COLS:
            QMessageBox.information(
                self,
                "Affichage limité",
                f"L'affichage est limité à {MAX_ROWS} lignes et {MAX_COLS} colonnes pour éviter les ralentissements."
            )

    def norm_somme(self):
        if "norm_somme" in self.selected_preprocess:
            return
        
        #On récupère les colones à exclure du preprocess
        excluded_col = self.get_excluded_cols()

        self.selected_preprocess["norm_somme"] = {}
        self.update_preprocess_display()

    def sqrt_root(self):
        if "sqrt_root" in self.selected_preprocess:
            return
        
        #On récupère les colones à exclure du preprocess
        excluded_col = self.get_excluded_cols()

        self.selected_preprocess["sqrt_root"] = {}
        self.update_preprocess_display()

    def log_transform(self):
        if "log_transform" in self.selected_preprocess:
            return
        
        #On récupère les colones à exclure du preprocess
        excluded_col = self.get_excluded_cols()

        self.selected_preprocess["log_transform"] = {}
        self.update_preprocess_display()

    def z_score(self):
        if "z_score" in self.selected_preprocess:
            return
        
        #On récupère les colones à exclure du preprocess
        excluded_col = self.get_excluded_cols()

        self.selected_preprocess["z_score"] = {}
        self.update_preprocess_display()

    def min_max(self):
        if "min_max" in self.selected_preprocess:
            return
        
        #On récupère les colones à exclure du preprocess
        excluded_col = self.get_excluded_cols()

        self.selected_preprocess["min_max"] = {}
        self.update_preprocess_display()

    def center_mean(self):
        if "center_mean" in self.selected_preprocess:
            return
        
        #On récupère les colones à exclure du preprocess
        excluded_col = self.get_excluded_cols()

        self.selected_preprocess["center_mean"] = {}
        self.update_preprocess_display()

    def get_internal_standard(self):
        current_text = self.std_interne_combo.currentText()
        if current_text == "Aucun standard interne":
            return None
        return current_text

    def norm_std_interne(self):
        if "norm_std_interne" in self.selected_preprocess:
            return
        
        #On récupère les colones à exclure du preprocess
        excluded_col = self.get_excluded_cols()
        standard_col = self.get_internal_standard()
        if not standard_col:
            QMessageBox.warning(self, "Aucun standard interne sélectionné", "Veuillez sélectionner une colonne pour le standard interne.")
            return
        self.selected_preprocess["norm_std_interne"] = {}
        self.update_preprocess_display()

    def update_preprocess_display(self):
        if not self.selected_preprocess:
            self.preprocess_label.setText("Preprocess choisis : Aucun")
            return
        
        preprocess_names = ", ".join(self.selected_preprocess.keys())
        self.preprocess_label.setText(f"Preprocess choisis : {preprocess_names}")

    def update_preview(self):
        if self.df is None:
            QMessageBox.warning(self, "Aucun fichier chargé", "Veuillez charger un fichier CSV avant d'actualiser les données.")
            return
        try:
            excluded_cols = self.get_excluded_cols()
            internal_std = self.get_internal_standard()
            self.df_preprocessed = run_pipeline(self.df, self.selected_preprocess, excluded_cols, internal_std)
            self.display_data(self.df_preprocessed)
            #self.label.setText("Preview mis à jour")
        except Exception as e:
            QMessageBox.critical(self, "Erreur de prétraitement", f"Impossible d'appliquer le prétraitement : {str(e)}")

    def supr_preprocess(self):
        if not self.selected_preprocess:
            QMessageBox.information(self, "Aucun preprocess à supprimer", "Aucun preprocess n'est actuellement sélectionné.")
            return
        self.selected_preprocess = {}
        self.update_preprocess_display()

    def save_preprocessed(self):
        if not hasattr(self, "df_preprocessed"):
            QMessageBox.warning(self, "Aucun prétraitement appliqué", "Veuillez appliquer un prétraitement avant d'enregistrer les données.")
            return

        if self.df is None:
            QMessageBox.warning(self, "Aucun fichier chargé", "Veuillez charger un fichier CSV avant d'enregistrer les données.")
            return

        try:
            excluded_col = self.get_excluded_cols()
            internal_std = self.get_internal_standard()
            self.df_preprocessed = run_pipeline(self.df, self.selected_preprocess, excluded_col, internal_std)

            save_path, _ = QFileDialog.getSaveFileName(
                self,
                "Enregistrer le fichier CSV",
                "",
                "CSV Files (*.csv)"
            )
            
            if not save_path:
                QMessageBox.warning(self, "Aucun chemin de sauvegarde sélectionné", "Veuillez sélectionner un chemin pour enregistrer le fichier CSV.")
                return
            
            save_csv(self.df_preprocessed, save_path)
            QMessageBox.information(self, "Succès", "Fichier CSV prétraité enregistré avec succès.")
            
        except Exception as e:
            QMessageBox.critical(self, "Erreur d'enregistrement", f"Impossible d'enregistrer le fichier CSV : {str(e)}")
        
    def setup_styles(self):
        self.setStyleSheet("""
            QWidget {
                font-family: Arial, sans-serif;
                font-size: 14px;
                color: black;
                background-color: #230861;
            }
            QWidget#header {
                background-color: #230861;
                color: white;
                padding: 10px;
                min-height: 60px;
            }
            QWidget#header QLabel {
                background-color: #230861;
                color: white;
            }
            QGridLayout {
                background-color: white;
            }
            QPushButton[class="header_button"] {
                background-color: #4361EE;
                color: white;
                border: none;
                min-height: 20px;
                max-width: 150px;
                padding: 10px 20px;
                border-radius: 5px;
            }
            QPushButton[class="help"] {
                background-color: #D9D9D9;   /* gris clair */
                color: black;
                border: none;
                border-radius: 20px;         /* moitié de la taille → rond */
                font-weight: bold;
                font-size: 16px;               
            }
            QWidget#preprocess_widget {
                /*border: 1px solid #ccc;*/
                padding: 10px;
            }
            QPushButton[class="preprocess_button"] {
                background-color: #4CC9F0;
                color: black;
                border: none;
                min-height: 40px;
                padding: 10px 10px;
                border-radius: 5px;
            }
            QLabel[class="placeholder"] {
                color: white;
                font-style: italic;
            }
            QWidget[class="tableaux"] {
                background-color: #E5E5E5;
                border: 1px solid #ccc;
                padding: 5px;
            }
            /* Le QComboBox lui-même */
            QComboBox[class="tableaux"] {
                background-color: #E5E5E5;
                color: black;
                border: 1px solid #ccc;
                padding: 5px;
            }

            /* Le texte interne */
            QComboBox[class="tableaux"] QAbstractItemView {
                background-color: #E5E5E5;
                color: black;
                selection-background-color: #d0d0d0;
            }

            /* La flèche */
            QComboBox[class="tableaux"]::drop-down {
                background-color: #E5E5E5;
                border-left: 1px solid #ccc;
                width: 25px;
            }
            /* L’icône de la flèche */
            /*QComboBox[class="tableaux"]::down-arrow {
                image: url("data:image/svg+xml;utf8,<svg fill='black' width='12' height='12' viewBox='0 0 24 24'><path d='M7 10l5 5 5-5z'/></svg>");
            }*/
            QHeaderView::section {
                background-color: #CFCFCF;
                border: none;
                border-bottom: 1px solid #999;
                padding: 6px;
                font-weight: bold;
            }
            QTableCornerButton::section {
                background-color: #BDBDBD;
                border: 1px solid #A0A0A0;
            }
            QListWidget::indicator {
                width: 20px;
                height: 20px;
            }
            QListWidget::indicator:unchecked {
                border: 1px solid black;
                background-color: white;
            }
            QListWidget::indicator:checked {
                border: 1px solid black;
                background-color: black;
            }
            QWidget#footer {
                background-color: #230861;
                color: white;
                padding: 10px;
                min-height: 100px;
            }
            QWidget#footer QLabel {
                background-color: #230861;
                color: white;
            }
            QPushButton[class="footer_button"] {
                background-color: #4361EE;
                color: white;
                border: none;
                min-height: 40px;
                max-width: 150px;
                padding: 10px 20px;
                border-radius: 5px;
            }
            QScrollBar:vertical {
                background: #2B2D42;
                width: 14px;
                margin: 0px;
                border-radius: 7px;
            }
            QScrollBar::handle:vertical {
                background: #6C8EF5;
                min-height: 30px;
                border-radius: 7px;
            }
            QScrollBar::handle:vertical:hover {
                background: #89A5FF;
            }
            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                background: none;
                height: 0px;
            }
            QScrollBar::add-page:vertical,
            QScrollBar::sub-page:vertical {
                background: none;
            }
            /* Horizontal */
            QScrollBar:horizontal {
                background: #2B2D42;
                height: 14px;
                margin: 0px;
                border-radius: 7px;
            }
            QScrollBar::handle:horizontal {
                background: #6C8EF5;
                min-width: 30px;
                border-radius: 7px;
            }
            QScrollBar::handle:horizontal:hover {
                background: #89A5FF;
            }

            QScrollBar::add-line:horizontal,
            QScrollBar::sub-line:horizontal {
                background: none;
                width: 0px;
            }
            QScrollBar::add-page:horizontal,
            QScrollBar::sub-page:horizontal {
                background: none;
            }
            /* Boîte de dialogue : fond blanc */
            QMessageBox {
                background-color: white;
            }
            /* Tous les widgets internes */
            QMessageBox * {
                background-color: white;
                color: black;
            }
            /* Le texte principal */
            QMessageBox QLabel {
                color: black;
                background-color: white;
            }
            /* Les boutons */
            QMessageBox QPushButton {
                background-color: #4361EE;
                color: white;
                border-radius: 5px;
                padding: 6px 12px;
            }
            QMessageBox QPushButton:hover {
                background-color: #5A78FF;
            }
        """)