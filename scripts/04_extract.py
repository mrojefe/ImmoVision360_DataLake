from pathlib import Path
import logging
import re

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / 'data' / 'raw'
SILVER_DIR = PROJECT_ROOT / 'data' / 'silver'
LISTINGS_PATH = RAW_DIR / 'tabular' / 'listings.csv'
REVIEWS_PATH = RAW_DIR / 'tabular' / 'reviews.csv'
IMAGES_DIR = RAW_DIR / 'images'
TEXTS_DIR = RAW_DIR / 'texts'
FILTER_VALUE = 'Élysée'

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def parse_price(value: object) -> float | None:
    if pd.isna(value):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    cleaned = re.sub(r'[^0-9,.-]', '', str(value)).replace(',', '.')
    if cleaned.count('.') > 1:
        first, *rest = cleaned.split('.')
        cleaned = first + '.' + ''.join(rest)
    try:
        return float(cleaned)
    except ValueError:
        return None


def parse_percentage(value: object) -> float | None:
    if pd.isna(value):
        return None
    cleaned = str(value).replace('%', '').replace(',', '.').strip()
    if not cleaned:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def count_amenities(value: object) -> int:
    if pd.isna(value):
        return 0
    items = [item.strip() for item in str(value).strip('{}').split(',') if item.strip()]
    return len(items)


def list_available_ids(directory: Path, suffix: str) -> set[int]:
    if not directory.exists():
        return set()
    ids = set()
    for file in directory.glob(f'*{suffix}'):
        try:
            ids.add(int(file.stem))
        except ValueError:
            continue
    return ids


def load_and_filter_listings() -> pd.DataFrame:
    listings = pd.read_csv(LISTINGS_PATH)
    listings = listings[listings['neighbourhood_cleansed'].astype(str).str.contains(FILTER_VALUE, case=False, na=False)].copy()
    logger.info('Listings filtrés Élysée : %s', len(listings))
    listings['price_eur'] = listings['price'].apply(parse_price)
    listings['host_response_rate_value'] = listings['host_response_rate'].apply(parse_percentage)
    listings['host_acceptance_rate_value'] = listings['host_acceptance_rate'].apply(parse_percentage)
    listings['amenities_count'] = listings['amenities'].apply(count_amenities)
    listings['host_is_superhost_flag'] = listings['host_is_superhost'].astype(str).str.lower().eq('t')
    listings['instant_bookable_flag'] = listings['instant_bookable'].astype(str).str.lower().eq('t')
    listings['has_description'] = listings['description'].notna()
    listings['has_neighborhood_overview'] = listings['neighborhood_overview'].notna()
    listings = listings.drop_duplicates(subset=['id'])
    listings = listings[listings['price_eur'].notna()]
    listings = listings[listings['price_eur'] > 0]
    return listings


def aggregate_reviews(filtered_listing_ids: set[int]) -> pd.DataFrame:
    reviews = pd.read_csv(REVIEWS_PATH)
    reviews = reviews[reviews['listing_id'].isin(filtered_listing_ids)].copy()
    reviews['comments'] = reviews['comments'].fillna('').astype(str).str.strip()
    reviews = reviews[reviews['comments'] != '']
    reviews['date'] = pd.to_datetime(reviews['date'], errors='coerce')
    aggregated = (
        reviews.groupby('listing_id')
        .agg(
            review_count=('id', 'count'),
            last_review_text_date=('date', 'max'),
            review_text_length_mean=('comments', lambda s: s.str.len().mean()),
            review_text=('comments', lambda s: ' || '.join(s.astype(str).tolist()[:50])),
        )
        .reset_index()
        .rename(columns={'listing_id': 'id'})
    )
    return aggregated


def build_silver_layer() -> None:
    SILVER_DIR.mkdir(parents=True, exist_ok=True)
    listings = load_and_filter_listings()
    review_features = aggregate_reviews(set(listings['id'].astype(int)))
    image_ids = list_available_ids(IMAGES_DIR, '.jpg')
    text_ids = list_available_ids(TEXTS_DIR, '.txt')
    listings['has_image'] = listings['id'].astype(int).isin(image_ids)
    listings['has_text_file'] = listings['id'].astype(int).isin(text_ids)
    silver = listings.merge(review_features, on='id', how='left')
    silver['review_count'] = silver['review_count'].fillna(0).astype(int)
    silver['review_text_length_mean'] = silver['review_text_length_mean'].fillna(0.0)
    silver['review_text'] = silver['review_text'].fillna('')
    silver['last_review_text_date'] = silver['last_review_text_date'].astype('string')
    output = SILVER_DIR / 'filtered_elysee.csv'
    silver.to_csv(output, index=False)
    logger.info('Couche silver générée : %s', output)
    logger.info('Lignes silver : %s', len(silver))


if __name__ == '__main__':
    build_silver_layer()
