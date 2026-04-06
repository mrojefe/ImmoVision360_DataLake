import pandas as pd
import os
import logging

# Configuration du logging professionnel pour le projet ImmoVision 360
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def load_raw_data(listings_path: str, reviews_path: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Charge les jeux de données bruts depuis la couche officielle du projet (data/raw/tabular/).
    """
    if not os.path.exists(listings_path):
        logger.error(f"Fichier listings absent : {listings_path}")
        raise FileNotFoundError(f"Fichier listings absent : {listings_path}")
    
    if not os.path.exists(reviews_path):
        logger.error(f"Fichier reviews absent : {reviews_path}")
        raise FileNotFoundError(f"Fichier reviews absent : {reviews_path}")
        
    logger.info("Chargement des données officielles du projet...")
    
    df_listings = pd.read_csv(listings_path)
    df_reviews = pd.read_csv(reviews_path)
    
    logger.info(f"Chargement réussi : {len(df_listings)} annonces et {len(df_reviews)} avis.")
    return df_listings, df_reviews

if __name__ == "__main__":
    # Chemins officiels du projet ImmoVision 360
    RAW_LISTINGS = "data/raw/tabular/listings.csv"
    RAW_REVIEWS = "data/raw/tabular/reviews.csv"
    
    try:
        listings, reviews = load_raw_data(RAW_LISTINGS, RAW_REVIEWS)
        # Résumé pour validation technique
        print("\n--- Synthèse Technique ---")
        print(f"Colonnes Listings : {', '.join(listings.columns)}")
        print(f"Colonnes Reviews : {', '.join(reviews.columns)}")
    except Exception as e:
        logger.critical(f"Erreur d'initialisation : {e}")
