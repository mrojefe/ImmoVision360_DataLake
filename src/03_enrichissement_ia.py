from pathlib import Path
import logging
import math
import re

import pandas as pd
from PIL import Image, ImageStat

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / 'data' / 'raw'
SILVER_PATH = PROJECT_ROOT / 'data' / 'silver' / 'elysee_listings_silver.csv'
GOLD_DIR = PROJECT_ROOT / 'data' / 'gold'
IMAGES_DIR = RAW_DIR / 'images'

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

POSITIVE_WORDS = {
    'calme', 'magnifique', 'superbe', 'propre', 'parfait', 'lumineux', 'agréable', 'excellent', 'top', 'comfortable',
    'great', 'wonderful', 'amazing', 'clean', 'quiet', 'beautiful', 'perfect', 'spacious', 'friendly', 'ideal'
}
NEGATIVE_WORDS = {
    'bruyant', 'bruyante', 'cher', 'chère', 'petit', 'petite', 'sale', 'mauvais', 'problème', 'difficile',
    'noisy', 'expensive', 'small', 'dirty', 'bad', 'issue', 'poor', 'hard'
}
TOPIC_KEYWORDS = {
    'topic_calm': {'calme', 'quiet', 'paisible', 'tranquille'},
    'topic_noise': {'bruyant', 'bruyante', 'noisy', 'noise'},
    'topic_location': {'situé', 'location', 'central', 'metro', 'métro', 'proche'},
    'topic_cleanliness': {'propre', 'clean', 'cleanliness', 'sale', 'dirty'},
    'topic_comfort': {'comfortable', 'confortable', 'spacieux', 'spacious', 'bed', 'lit'},
    'topic_value': {'cher', 'expensive', 'value', 'prix', 'price'},
}


def analyze_sentiment(text: str) -> float:
    if not text:
        return 0.0
    words = re.findall(r'\w+', text.lower())
    pos = sum(1 for w in words if w in POSITIVE_WORDS)
    neg = sum(1 for w in words if w in NEGATIVE_WORDS)
    total = pos + neg
    if total == 0:
        return 0.0
    return (pos - neg) / total


def analyze_image_quality(image_path: Path) -> dict:
    if not image_path.exists():
        return {'brightness': None, 'contrast': None}
    try:
        with Image.open(image_path) as img:
            stat = ImageStat.Stat(img.convert('L'))
            brightness = stat.mean[0]
            contrast = stat.stddev[0]
            return {'brightness': brightness, 'contrast': contrast}
    except Exception:
        return {'brightness': None, 'contrast': None}


def build_gold_layer() -> None:
    if not SILVER_PATH.exists():
        logger.error('Fichier silver absent. Lancez src/02_nettoyage_donnees.py d'abord.')
        return

    GOLD_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(SILVER_PATH)
    logger.info('Enrichissement IA pour %s annonces...', len(df))

    # Sentiment Analysis
    df['sentiment_score'] = df['review_text'].apply(analyze_sentiment)

    # Topic detection
    for topic, keywords in TOPIC_KEYWORDS.items():
        df[topic] = df['review_text'].apply(lambda x: any(kw in str(x).lower() for kw in keywords))

    # Image Analysis
    img_stats = []
    for listing_id in df['id']:
        img_path = IMAGES_DIR / f"{int(listing_id)}.jpg"
        stats = analyze_image_quality(img_path)
        img_stats.append(stats)
    
    img_df = pd.DataFrame(img_stats)
    df = pd.concat([df, img_df], axis=1)

    # Diagnostic simple
    df['is_high_quality'] = (df['sentiment_score'] > 0.5) & (df['brightness'] > 100)

    output = GOLD_DIR / 'elysee_listings_gold.csv'
    df.to_csv(output, index=False)
    logger.info('Couche gold générée : %s', output)


if __name__ == '__main__':
    build_gold_layer()
