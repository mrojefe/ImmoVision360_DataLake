import pandas as pd
import logging
from pathlib import Path

# Configuration
PROJECT_ROOT = Path(__file__).resolve().parent.parent
GOLD_PATH = PROJECT_ROOT / 'data' / 'gold' / 'elysee_listings_gold.csv'
REPORT_PATH = PROJECT_ROOT / 'logs' / 'deep_analysis_summary.txt'

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger('DeepAnalysis')

def perform_analysis():
    if not GOLD_PATH.exists():
        logger.error('Fichier Gold introuvable. Lancez le pipeline ETL d'abord.')
        return

    df = pd.read_csv(GOLD_PATH)
    logger.info('Démarrage de l'analyse approfondie sur %s annonces...', len(df))

    # 1. Corrélations entre Sentiment et Prix
    corr_sentiment_price = df['sentiment_score'].corr(df['price_eur'])
    
    # 2. Influence de la luminosité sur le sentiment
    corr_brightness_sentiment = df['brightness'].corr(df['sentiment_score'])

    # 3. Top 3 des appartements (meilleur sentiment + luminosité)
    df['combined_score'] = (df['sentiment_score'] + (df['brightness'] / 255)) / 2
    top_3 = df.sort_values(by='combined_score', ascending=False).head(3)

    # 4. Analyse des thématiques urbaines
    topics = ['topic_calm', 'topic_noise', 'topic_location', 'topic_cleanliness']
    topic_summary = {topic: df[topic].mean() * 100 for topic in topics}

    # Génération du rapport de synthèse
    with open(REPORT_PATH, 'w', encoding='utf-8') as f:
        f.write('=' * 80 + '
')
        f.write('ANALYSE MULTIMODALE APPROFONDIE - IMMOVISION 360
')
        f.write('=' * 80 + '

')
        f.write(f'Nombre d'annonces analysées : {len(df)}
')
        f.write(f'Corrélation Sentiment/Prix : {corr_sentiment_price:.2f}
')
        f.write(f'Corrélation Luminosité/Sentiment : {corr_brightness_sentiment:.2f}

')
        
        f.write('THÉMATIQUES URBAINES (% d'annonces concernées) :
')
        for topic, value in topic_summary.items():
            f.write(f' - {topic.replace("topic_", "").capitalize()} : {value:.1f}%
')
        
        f.write('
TOP 3 DES APPARTEMENTS (Score Multimodal) :
')
        for i, row in top_3.iterrows():
            f.write(f' - ID {int(row["id"])} : {row["name"]} (Score: {row["combined_score"]:.2f})
')

    logger.info('Analyse terminée. Rapport sauvegardé dans %s', REPORT_PATH)

if __name__ == '__main__':
    perform_analysis()
