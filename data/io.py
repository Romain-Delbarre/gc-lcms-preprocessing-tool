import pandas as pd

def load_csv(path):
    encodings = ['utf-8', 'latin-1', 'iso-8859-1']

    for enc in encodings:
        try:
            df = pd.read_csv(path, sep=';', encoding=enc)
            df.columns = df.columns.str.strip()
            return df
        except Exception as e:
            continue
    
    raise ValueError(f"Impossible de lire le fichier avec les encodages : {encodings}")
    # If all encodings fail, return the DataFrame loaded with the default encoding
    df = pd.read_csv(path)
    return df

def save_csv(df, path):
    try:
        df.to_csv(path, sep=';', index=False, encoding='utf-8')
    except Exception as e:
        raise ValueError(f"Impossible d'enregistrer le fichier : {str(e)}")
        
        