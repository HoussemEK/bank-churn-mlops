import pandas as pd
from scipy.stats import ks_2samp
import logging

logger = logging.getLogger("bank-churn-api")

def detect_drift(reference_file: str, production_file: str, threshold: float = 0.05) -> dict:
    """
    Detects drift between a reference dataset and a production dataset.
    Uses Kolmogorov-Smirnov test for numerical features.
    """
    try:
        ref_df = pd.read_csv(reference_file)
        prod_df = pd.read_csv(production_file)
    except FileNotFoundError as e:
        logger.error(f"Data file not found: {e}")
        raise e

    results = {}
    
    # Common features to check (exclude target if present)
    features = [c for c in ref_df.columns if c != 'Exited']
    
    for feature in features:
        if feature not in prod_df.columns:
            continue
            
        # For simplicity, we use KS test for all since they are numerical or binary in this project
        statistic, p_value = ks_2samp(ref_df[feature], prod_df[feature])
        
        drift_detected = p_value < threshold
        
        results[feature] = {
            "drift_detected": bool(drift_detected),
            "p_value": float(p_value),
            "statistic": float(statistic),
            "type": "ks_test"
        }
        
    return results
