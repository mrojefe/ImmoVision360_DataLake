"""
Script d'ingestion intelligent des images du Data Lake - ImmoVision360
Déscrip tion: Télécharge et traite les images depuis listings.csv
- Applique des filtres de réduction (location, taille)
- Respecte l'idempotence (vérifie avant de télécharger)
- Gère les exceptions (erreurs réseau, URLs mortes)
- Redimensionne à 320x320 pixels
- Logs détaillés pour reprendre en cas d'erreur
"""

import os
import sys
import pandas as pd
import requests
import time
import random
from pathlib import Path
from PIL import Image
from io import BytesIO
import logging
from tqdm import tqdm
from typing import Optional, Tuple
from datetime import datetime

# ============================================================================
# CONFIGURATION
# ============================================================================

# Chemins absolus
SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"
IMAGES_DIR = DATA_DIR / "images"
CSV_FILE = DATA_DIR / "tabular" / "listings.csv"
LOGS_DIR = PROJECT_ROOT / "logs"
TRACKING_DIR = LOGS_DIR / "tracking"

# Paramètres de téléchargement
TIMEOUT = 10  # secondes
TARGET_SIZE = (320, 320)  # Taille cible des images
MAX_RETRIES = 3

# Filtres de réduction (optionnels)
FILTERS = {
    "location": "Élysée",  # ✅ ACTIF: Filtre Élysée via neighbourhood_cleansed
    "neighborhood": None,  # Pas utilisé
}

# Rate Limiting (Courtoisie Serveur - Règle d'Or #2)
RATE_LIMIT_MIN = 0.5  # secondes
RATE_LIMIT_MAX = 2.0  # secondes - Entre chaque téléchargement

# User-Agent (Identification - Règle d'Or #3)
# Déclaration transparente de l'agent
HEADERS = {
    "User-Agent": "ImmoVision360-DataLake/1.0 (Academic Project; +https://github.com/ojefe)"
}

# ============================================================================
# LOGGING
# ============================================================================


def setup_logging() -> logging.Logger:
    """Configure le système de logging avec fichier détaillé"""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    TRACKING_DIR.mkdir(parents=True, exist_ok=True)

    # Fichier log principal
    log_file = LOGS_DIR / "ingestion_images.log"

    # Fichier log détaillé avec timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    detailed_log = LOGS_DIR / f"ingestion_images_detailed_{timestamp}.log"

    logger = logging.getLogger("ImageIngestion")
    logger.setLevel(logging.DEBUG)

    # Supprimer les anciens handlers
    logger.handlers = []

    # Handler fichier détaillé
    fh_detailed = logging.FileHandler(detailed_log, encoding="utf-8")
    fh_detailed.setLevel(logging.DEBUG)

    # Handler fichier principal (overwrite)
    fh = logging.FileHandler(log_file, encoding="utf-8")
    fh.setLevel(logging.INFO)

    # Handler console
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.INFO)

    # Format détaillé pour fichier
    formatter_detailed = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Format simple pour console
    formatter_console = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(message)s", datefmt="%H:%M:%S"
    )

    fh_detailed.setFormatter(formatter_detailed)
    fh.setFormatter(formatter_detailed)
    ch.setFormatter(formatter_console)

    logger.addHandler(fh_detailed)
    logger.addHandler(fh)
    logger.addHandler(ch)

    logger.debug(f"📝 Log détaillé: {detailed_log}")

    return logger


logger = setup_logging()

# ============================================================================
# FONCTIONS UTILITAIRES
# ============================================================================


def create_directories() -> None:
    """Crée les répertoires nécessaires s'ils n'existent pas"""
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    TRACKING_DIR.mkdir(parents=True, exist_ok=True)
    logger.info(f"✓ Répertoire d'images prêt: {IMAGES_DIR}")
    logger.info(f"✓ Répertoire logs prêt: {LOGS_DIR}")


def get_tracking_file() -> Path:
    """Récupère le fichier de tracking (CSV)"""
    return TRACKING_DIR / "images_tracking.csv"


def load_tracking_data() -> set:
    """Charge les IDs déjà traités depuis le fichier de tracking"""
    tracking_file = get_tracking_file()

    if not tracking_file.exists():
        logger.info("📄 Aucun fichier de tracking trouvé - nouveau démarrage")
        return set()

    try:
        df = pd.read_csv(tracking_file)
        treated_ids = set(
            df[df["status"].isin(["succès", "déjà_présent"])]["apartment_id"].unique()
        )
        skipped_ids = set(
            df[df["status"].isin(["erreur", "lien_mort"])]["apartment_id"].unique()
        )

        logger.info(f"📊 {len(treated_ids)} IDs déjà traités (succès + déjà présents)")
        logger.info(f"⚠️  {len(skipped_ids)} IDs en erreur (peuvent être réessayés)")

        return treated_ids
    except Exception as e:
        logger.warning(f"⚠️  Impossible de charger le tracking: {e}")
        return set()


def save_tracking_record(
    apartment_id: int, status: str, message: str, url: str = ""
) -> None:
    """Sauvegarde une ligne de tracking"""
    tracking_file = get_tracking_file()

    record = {
        "timestamp": datetime.now().isoformat(),
        "apartment_id": apartment_id,
        "status": status,
        "message": message,
        "url": url,
    }

    try:
        if tracking_file.exists():
            df_existing = pd.read_csv(tracking_file)
            df_new = pd.DataFrame([record])
            df = pd.concat([df_existing, df_new], ignore_index=True)
        else:
            df = pd.DataFrame([record])

        df.to_csv(tracking_file, index=False)
    except Exception as e:
        logger.debug(f"⚠️  Erreur sauvegarde tracking: {e}")


def load_listings_csv() -> pd.DataFrame:
    """
    Charge le fichier listings.csv

    Returns:
        DataFrame avec les données des appartements
    """
    if not CSV_FILE.exists():
        logger.error(f"❌ Fichier CSV introuvable: {CSV_FILE}")
        raise FileNotFoundError(f"Le fichier {CSV_FILE} n'existe pas")

    logger.info(f"📖 Chargement de {CSV_FILE}...")
    try:
        df = pd.read_csv(CSV_FILE)
        logger.info(f"✓ {len(df)} lignes chargées")
        return df
    except Exception as e:
        logger.error(f"❌ Erreur lors de la lecture du CSV: {e}")
        raise


def validate_columns(df: pd.DataFrame) -> None:
    """
    Valide que les colonnes requises existent

    Args:
        df: DataFrame à valider
    """
    required_cols = ["id", "picture_url"]
    missing = [col for col in required_cols if col not in df.columns]

    if missing:
        logger.error(f"❌ Colonnes manquantes: {missing}")
        logger.error(f"Colonnes disponibles: {list(df.columns)}")
        raise ValueError(f"Colonnes requises manquantes: {missing}")

    logger.info(f"✓ Colonnes requises présentes: {required_cols}")


def apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    """
    Applique les filtres de réduction aux données

    Args:
        df: DataFrame original

    Returns:
        DataFrame filtré
    """
    original_count = len(df)

    # Filtre par localisation (Élysée via neighbourhood_cleansed)
    if FILTERS["location"]:
        # Utiliser la colonne 'neighbourhood_cleansed' pour le filtrage
        if "neighbourhood_cleansed" in df.columns:
            df = df[
                df["neighbourhood_cleansed"].str.contains(
                    FILTERS["location"], case=False, na=False
                )
            ]
            logger.info(f"  → Filtre Élysée: {len(df)} lignes (était {original_count})")
            original_count = len(df)

    # Filtre supplémentaire (non utilisé)
    if FILTERS["neighborhood"]:
        if "neighbourhood_cleansed" in df.columns:
            df = df[
                df["neighbourhood_cleansed"].str.contains(
                    FILTERS["neighborhood"], case=False, na=False
                )
            ]
            logger.info(f"  → Filtre neighborhood: {len(df)} lignes")

    # Filtre: supprimer les URLs nulles
    df = df[df["picture_url"].notna()]
    if len(df) < original_count:
        logger.info(
            f"  → Suppression des URLs nulles: {len(df)} lignes (était {original_count})"
        )

    return df


def image_exists(apartment_id: int) -> bool:
    """
    Vérifie si une image existe déjà (Pilier d'Idempotence)

    Args:
        apartment_id: ID de l'appartement

    Returns:
        True si le fichier existe, False sinon
    """
    image_path = IMAGES_DIR / f"{apartment_id}.jpg"
    return image_path.exists()


def download_and_process_image(
    image_url: str, apartment_id: int, retry_count: int = 0
) -> Tuple[bool, str]:
    """
    Télécharge une image depuis une URL et la traite

    Étapes:
    1. Vérifier l'idempotence
    2. Télécharger l'image
    3. Redimensionner à 320x320
    4. Sauvegarder dans /data/raw/images/{id}.jpg

    Args:
        image_url: URL de l'image
        apartment_id: ID de l'appartement
        retry_count: Compteur de tentatives

    Returns:
        Tuple (succès: bool, message: str)
    """
    # Étape 1: Vérifier l'idempotence
    if image_exists(apartment_id):
        status_msg = "Déjà présente"
        save_tracking_record(apartment_id, "déjà_présent", status_msg, image_url)
        return True, status_msg

    try:
        # Étape 2: Télécharger l'image
        response = requests.get(
            image_url, 
            timeout=TIMEOUT, 
            stream=True, 
            allow_redirects=True,
            headers=HEADERS  # Identification transparente (Règle d'Or #3)
        )
        response.raise_for_status()

        # Vérifier le type MIME
        content_type = response.headers.get("content-type", "").lower()
        if "image" not in content_type:
            err_msg = f"Pas une image (type: {content_type})"
            save_tracking_record(apartment_id, "erreur", err_msg, image_url)
            # Rate limit même en cas d'erreur
            time.sleep(random.uniform(RATE_LIMIT_MIN, RATE_LIMIT_MAX))
            return False, err_msg

        # Étape 3: Charger et redimensionner l'image
        img = Image.open(BytesIO(response.content))
        original_size = img.size

        # Convertir en RGB si nécessaire (ex: PNG avec alpha)
        if img.mode != "RGB":
            img = img.convert("RGB")

        # Redimensionner à 320x320
        img_resized = img.resize(TARGET_SIZE, Image.Resampling.LANCZOS)

        # Étape 4: Sauvegarder
        output_path = IMAGES_DIR / f"{apartment_id}.jpg"
        img_resized.save(output_path, "JPEG", quality=85, optimize=True)

        file_size_kb = output_path.stat().st_size / 1024
        success_msg = (
            f"✓ Téléchargée ({original_size} → {TARGET_SIZE}, {file_size_kb:.1f}KB)"
        )
        save_tracking_record(apartment_id, "succès", success_msg, image_url)

        # Rate limit après téléchargement réussi (Courtoisie Serveur - Règle d'Or #2)
        time.sleep(random.uniform(RATE_LIMIT_MIN, RATE_LIMIT_MAX))

        return True, success_msg

    except requests.exceptions.Timeout:
        if retry_count < MAX_RETRIES:
            logger.debug(
                f"  ⏱️  Timeout pour {apartment_id}, tentative {retry_count + 1}/{MAX_RETRIES}"
            )
            # Backoff court avant retry
            time.sleep(0.2)
            return download_and_process_image(image_url, apartment_id, retry_count + 1)
        err_msg = f"Timeout après {MAX_RETRIES} tentatives"
        save_tracking_record(apartment_id, "erreur", err_msg, image_url)
        # Rate limit après erreur finale
        time.sleep(random.uniform(RATE_LIMIT_MIN, RATE_LIMIT_MAX))
        return False, err_msg

    except requests.exceptions.ConnectionError as e:
        if retry_count < MAX_RETRIES:
            logger.debug(
                f"  🔌 Erreur connexion pour {apartment_id}, tentative {retry_count + 1}/{MAX_RETRIES}"
            )
            # Backoff court avant retry
            time.sleep(0.2)
            return download_and_process_image(image_url, apartment_id, retry_count + 1)
        err_msg = f"Erreur de connexion après {MAX_RETRIES} tentatives"
        save_tracking_record(apartment_id, "erreur", err_msg, image_url)
        # Rate limit après erreur finale
        time.sleep(random.uniform(RATE_LIMIT_MIN, RATE_LIMIT_MAX))
        return False, err_msg

    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            err_msg = "Lien mort (404)"
            save_tracking_record(apartment_id, "lien_mort", err_msg, image_url)
        elif e.response.status_code == 403:
            err_msg = "Accès refusé (403)"
            save_tracking_record(apartment_id, "erreur", err_msg, image_url)
        else:
            err_msg = f"Erreur HTTP {e.response.status_code}"
            save_tracking_record(apartment_id, "erreur", err_msg, image_url)
        # Rate limit après erreur
        time.sleep(random.uniform(RATE_LIMIT_MIN, RATE_LIMIT_MAX))
        return False, err_msg

    except Image.UnidentifiedImageError:
        err_msg = "Image corrompue ou format non supporté"
        save_tracking_record(apartment_id, "erreur", err_msg, image_url)
        # Rate limit après erreur
        time.sleep(random.uniform(RATE_LIMIT_MIN, RATE_LIMIT_MAX))
        return False, err_msg

    except IOError as e:
        err_msg = f"Erreur I/O: {str(e)[:50]}"
        save_tracking_record(apartment_id, "erreur", err_msg, image_url)
        # Rate limit après erreur
        time.sleep(random.uniform(RATE_LIMIT_MIN, RATE_LIMIT_MAX))
        return False, err_msg

    except Exception as e:
        err_msg = f"Erreur inattendue: {type(e).__name__}: {str(e)[:80]}"
        logger.error(f"❌ ID {apartment_id}: {err_msg}")
        save_tracking_record(apartment_id, "erreur", err_msg, image_url)
        # Rate limit après erreur
        time.sleep(random.uniform(RATE_LIMIT_MIN, RATE_LIMIT_MAX))
        return False, err_msg


# ============================================================================
# FONCTION PRINCIPALE
# ============================================================================


def ingest_images() -> None:
    """Fonction principale d'ingestion des images"""

    logger.info("=" * 80)
    logger.info("🚀 DÉMARRAGE DE L'INGESTION DES IMAGES - ÉLYSÉE")
    logger.info("=" * 80)
    logger.info(f"🕐 Heure: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    try:
        # Étape 1: Préparation
        create_directories()
        treated_ids = load_tracking_data()

        # Étape 2: Charger et valider les données
        df = load_listings_csv()
        validate_columns(df)
        logger.debug(f"📍 Listings chargés: {len(df)}")

        # Étape 3: Appliquer les filtres
        df_filtered = apply_filters(df)
        logger.info(f"📊 {len(df_filtered)} images à traiter après filtres")

        # Étape 3b: Filtrer sur les IDs non traités
        df_to_process = df_filtered[~df_filtered["id"].isin(treated_ids)]
        logger.info(f"⏭️  {len(df_to_process)} images non encore traitées")

        if len(df_to_process) == 0:
            logger.info("✅ Aucune nouvelle image à télécharger!")
            return

        # Étape 4: Ingestion avec barre de progression
        stats = {
            "succès": 0,
            "déjà_présent": 0,
            "erreur": 0,
            "lien_mort": 0,
        }

        failed_ids = []

        logger.info("🔄 Téléchargement en cours...")
        logger.info(f"📁 Destination: {IMAGES_DIR}")

        for idx, row in tqdm(
            df_to_process.iterrows(),
            total=len(df_to_process),
            desc="Ingestion",
            unit="img",
        ):
            apartment_id = row["id"]
            picture_url = row["picture_url"]

            # Vérifier si l'URL est valide
            if pd.isna(picture_url) or not str(picture_url).startswith("http"):
                logger.debug(f"  ⚠️  URL invalide pour ID {apartment_id}")
                save_tracking_record(
                    apartment_id, "erreur", "URL invalide", str(picture_url)
                )
                stats["erreur"] += 1
                failed_ids.append((apartment_id, "URL invalide"))
                continue

            # Télécharger et traiter
            success, message = download_and_process_image(
                str(picture_url), apartment_id
            )

            if success:
                if "Déjà" in message:
                    stats["déjà_présent"] += 1
                else:
                    stats["succès"] += 1
            else:
                if "404" in message or "mort" in message:
                    stats["lien_mort"] += 1
                else:
                    stats["erreur"] += 1
                failed_ids.append((apartment_id, message))
                logger.debug(f"  ❌ ID {apartment_id}: {message}")

        # Étape 5: Résumé détaillé
        logger.info("=" * 80)
        logger.info("📈 RÉSUMÉ DE L'INGESTION")
        logger.info("=" * 80)
        logger.info(f"✓ Succès:           {stats['succès']:5d}")
        logger.info(f"♻️  Déjà présent:    {stats['déjà_présent']:5d}")
        logger.info(f"⚠️  Liens morts:     {stats['lien_mort']:5d}")
        logger.info(f"❌ Erreurs:          {stats['erreur']:5d}")
        logger.info(f"📁 Total images:    {len(list(IMAGES_DIR.glob('*.jpg'))):5d}")

        total_size_mb = sum(f.stat().st_size for f in IMAGES_DIR.glob("*.jpg")) / (
            1024 * 1024
        )
        logger.info(f"💾 Taille totale:   {total_size_mb:6.1f} MB")

        # Fichier de résumé des erreurs
        if failed_ids:
            logger.info(
                f"\n⚠️  {len(failed_ids)} Images en erreur - voir tracking pour détails"
            )
            error_file = LOGS_DIR / "errors_summary.txt"
            with open(error_file, "w", encoding="utf-8") as f:
                f.write(f"Erreurs d'ingestion - {datetime.now()}\n")
                f.write("=" * 50 + "\n\n")
                for apt_id, error_msg in sorted(failed_ids[:50]):  # Premiers 50
                    f.write(f"ID {apt_id}: {error_msg}\n")
                if len(failed_ids) > 50:
                    f.write(f"\n... et {len(failed_ids) - 50} autres erreurs")
            logger.info(f"📝 Erreurs sauvegardées dans: {error_file}")

        # Fichier de tracking CSV
        logger.info(f"📊 Tracking détaillé: {get_tracking_file()}")
        logger.info("=" * 80)
        logger.info(f"✅ SESSION TERMINÉE à {datetime.now().strftime('%H:%M:%S')}")
        logger.info("=" * 80)

    except Exception as e:
        logger.error(f"❌ Erreur fatale: {e}", exc_info=True)
        sys.exit(1)


# ============================================================================
# POINT D'ENTRÉE
# ============================================================================

if __name__ == "__main__":
    ingest_images()
