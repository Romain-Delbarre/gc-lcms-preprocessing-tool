from processing.preprocess import norm_somme, sqrt_root, log_transform, z_score, mean_norm, norm_max, norm_std_interne

PREPROCESS_MAP = {
    "norm_somme": norm_somme,
    "sqrt_root": sqrt_root,
    "log_transform": log_transform,
    "z_score": z_score,
    "center_mean": mean_norm,
    "min_max": norm_max,
    "norm_std_interne": norm_std_interne
}

def run_pipeline(df, preprocess_list, excluded_col=None, std_interne=None):

    df_preprocessed = df.copy()

    for preprocess_name, params in preprocess_list.items():
        preprocess_func = PREPROCESS_MAP[preprocess_name]

        params["excluded_col"] = excluded_col
        if preprocess_name == "norm_std_interne" and std_interne is not None:
            params["standard_col"] = std_interne

        df_preprocessed = preprocess_func(
            df_preprocessed,
            **params
        )

    return df_preprocessed
    