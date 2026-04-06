import pandas as pd
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
load_dotenv()
user = os.getenv('DB_USER', 'postgres')
password = os.getenv('DB_PASSWORD', 'postgres')
host = os.getenv('DB_HOST', 'localhost')
port = os.getenv('DB_PORT', '5432')
dbname = os.getenv('DB_NAME', 'immovision')

# Paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SILVER_PATH = PROJECT_ROOT / 'data' / 'processed' / 'transformed_elysee.csv'

def load_to_postgres():
    if not SILVER_PATH.exists():
        print(f'Erreur: {SILVER_PATH} introuvable.')
        return

    df = pd.read_csv(SILVER_PATH)
    
    # Create engine
    engine = create_engine(f'postgresql://{user}:{password}@{host}:{port}/{dbname}')
    
    # Load
    df.to_sql('elysee_listings_silver', engine, if_exists='replace', index=False)
    print('✅ Données chargées dans PostgreSQL table: elysee_listings_silver')

if __name__ == '__main__':
    load_to_postgres()
