import numpy as np
import pandas as pd
from PySide6.QtWidgets import QMessageBox

def norm_somme(df : pd.DataFrame, excluded_col : list = None) -> pd.DataFrame:
    """
    Preprocessed des données par la somme
    --------------------------
    df : pd.DataFrame
        DataFrame sur lequel on va appliquer le preprocess
    excluded_col
        Colonnes à exclure du preprocess
    ---------------------------
    """

    if excluded_col is None:
        excluded_col = []
    
    df_preprocessed = df.copy()

    cols_to_norm = [
        col for col in df.columns if col not in excluded_col
    ]

    #Vérification que les colones sont numériques
    for col in cols_to_norm:
        if not pd.api.types.is_numeric_dtype(df_preprocessed[col]):
            raise ValueError(f"La colonne '{col}' n'est pas numérique et ne peut pas être normalisée.")

    #Somme par ligne
    row_sums = df_preprocessed[cols_to_norm].sum(axis=1)

    #Eviter la division par zéro
    row_sums[row_sums == 0] = 1

    #Division par ligne
    df_preprocessed[cols_to_norm] = df_preprocessed[cols_to_norm].div(row_sums, axis=0)

    print("Colonnes normalisées :", cols_to_norm)
    
    return df_preprocessed

def sqrt_root(df : pd.DataFrame, excluded_col : list = None) -> pd.DataFrame:
    """
    Utilisation de la racine comme preprocess
    ----------------------------
    Prameters :
    df : pd.DataFrame
        DataFrame à preprocess
    excluded_col : str
        Liste des colonnes à exclure du preprocessed
    ----------------------------
    """

    if excluded_col is None:
        excluded_col = []
    
    df_processed = df.copy()

    cols_to_sqrt = [
        col for col in df.columns if col not in excluded_col
    ]

    #Vérification que les colones sont numériques
    for col in cols_to_sqrt:
        if not pd.api.types.is_numeric_dtype(df_processed[col]):
            raise ValueError(f"La colonne '{col}' n'est pas numérique et ne peut pas être transformée par la racine carrée.")

        #Vérification que les données sont positives
        if (df_processed[cols_to_sqrt] < 0).any().any():
            raise ValueError(
                "La racine carrée ne peut pas être appliquée "
                "à des valeurs négatives."
            )

    df_processed[cols_to_sqrt] = np.sqrt(df_processed[cols_to_sqrt])

    return df_processed

def log_transform(
    df: pd.DataFrame,
    excluded_col: list = None
) -> pd.DataFrame:

    if excluded_col is None:
        excluded_col = []

    df_preprocessed = df.copy()

    cols_to_log = [
        col for col in df.columns
        if col not in excluded_col
    ]

    # Vérification colonnes numériques
    for col in cols_to_log:

        if not pd.api.types.is_numeric_dtype(
            df_preprocessed[col]
        ):

            raise ValueError(
                f"La colonne '{col}' "
                f"n'est pas numérique."
            )

    # Vérification valeurs négatives
    if (
        df_preprocessed[cols_to_log] < 0
    ).any().any():

        raise ValueError(
            "Le logarithme ne peut pas être "
            "appliqué à des valeurs négatives."
        )

    # Vérifier présence de zéros
    zero_mask = (
        df_preprocessed[cols_to_log] == 0
    )

    if zero_mask.any().any():

        QMessageBox.warning(
            None,
            "Valeurs nulles détectées",
            "Certaines valeurs sont égales à 0.\n\n"
            "Le logarithme n'a pas été appliqué "
            "à ces valeurs."
        )

    # Appliquer log10 uniquement aux valeurs > 0
    positive_mask = (
        df_preprocessed[cols_to_log] > 0
    )

    df_preprocessed.loc[:, cols_to_log] = (
        df_preprocessed[cols_to_log]
        .where(
            ~positive_mask,
            np.log10(
                df_preprocessed[cols_to_log]
            )
        )
    )

    return df_preprocessed

def z_score(df : pd.DataFrame, excluded_col : list = None) -> pd.DataFrame:
    """
    Preprocess par le z-score
    --------------------------------
    Parameters : 
    df : pd.DataFrame
        DataFrame sur lequel on va appliquer le preprocess
    excluded_col : list
        Colonnes à exclure du preprocess
    --------------------------------
    """

    if excluded_col is None:
        excluded_col = []
    
    df_preprocessed = df.copy()

    cols_to_zscore = [
        col for col in df.columns if col not in excluded_col
    ]

    #Vérification que les colones sont numériques
    for col in cols_to_zscore:
        if not pd.api.types.is_numeric_dtype(df_preprocessed[col]):
            raise ValueError(f"La colonne '{col}' n'est pas numérique et ne peut pas être transformée par le z-score.")

    mean = df_preprocessed[cols_to_zscore].mean()
    std = df_preprocessed[cols_to_zscore].std(ddof=0).replace(0, 1)  # Remplace les écarts-types nuls par 1 pour éviter la division par zéro et DDOF=0 pour la population et pas l'échantillon
    df_preprocessed[cols_to_zscore] = (df_preprocessed[cols_to_zscore] - mean) / std

    return df_preprocessed

def mean_norm(
    df: pd.DataFrame,
    excluded_col: list = None
) -> pd.DataFrame:

    if excluded_col is None:
        excluded_col = []

    df_preprocessed = df.copy()

    cols_to_center = [
        col for col in df.columns
        if col not in excluded_col
    ]

    for col in cols_to_center:

        if not pd.api.types.is_numeric_dtype(
            df_preprocessed[col]
        ):

            raise ValueError(
                f"La colonne '{col}' "
                f"n'est pas numérique."
            )

    df_preprocessed[cols_to_center] = (
        df_preprocessed[cols_to_center]
        - df_preprocessed[cols_to_center].mean()
    )

    return df_preprocessed

def norm_max(
    df: pd.DataFrame,
    excluded_col: list = None
) -> pd.DataFrame:

    if excluded_col is None:
        excluded_col = []

    df_preprocessed = df.copy()

    cols_to_scale = [
        col for col in df.columns
        if col not in excluded_col
    ]

    # Vérification colonnes numériques
    for col in cols_to_scale:

        if not pd.api.types.is_numeric_dtype(
            df_preprocessed[col]
        ):

            raise ValueError(
                f"La colonne '{col}' "
                f"n'est pas numérique."
            )

    col_min = (
        df_preprocessed[cols_to_scale]
        .min()
    )

    col_max = (
        df_preprocessed[cols_to_scale]
        .max()
    )

    ranges = col_max - col_min

    # éviter division par zéro
    ranges[ranges == 0] = 1

    df_preprocessed[cols_to_scale] = (
        df_preprocessed[cols_to_scale]
        .sub(col_min, axis=1)
        .div(ranges, axis=1)
    )

    return df_preprocessed

def norm_std_interne(df : pd.DataFrame, standard_col : str, excluded_col : list = None) -> pd.DataFrame:
    """
    Normalisation standard interne d'une colonne d'un dataframe
    Possibilité de choisir la méthode normale ou la méthode logarithmique
    --------------------
    Parameters :
    df : pd.DataFrame
        Dataframe à normaliser
    standard_col : str
        Colonne à utiliser comme standard pour la normalisation
    exluded_col : list
        Liste des colonnes à exclure de la normalisation
        --------------------
    """

    if excluded_col is None:
        excluded_col = []
    
    df_processed = df.copy()

    #Colonnes à normaliser
    cols_to_norm = [
        col for col in df.columns if col not in excluded_col and col != standard_col
    ]

    denom = df_processed[standard_col].replace(0, np.nan)  # Remplace les zéros par NaN pour éviter la division par zéro
    df_processed[cols_to_norm] = df_processed[cols_to_norm].div(denom, axis=0)
    
    
    return df_processed