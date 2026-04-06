"""
Script d'ingestion intelligente des textes (reviews) du Data Lake - ImmoVision360
Description: Transforme reviews.csv en corpus textuel structuré par annonce
- Regroupe les commentaires par listing_id
- Nettoie les balises HTML simples
- Conserve l'UTF-8 multilingue (FR, EN, RU, DE, etc.)
- Respecte l'idempotence
- Gère les exceptions robustement
- Logs détaillés pour reprendre en cas d'erreur
"""

import os
import sys
import pandas as pd
import re
import logging
from pathlib import Path
from typing import Dict, List, Tuple
from tqdm import tqdm
import argparse
from datetime import datetime

# ============================================================================
# CONFIGURATION
# ============================================================================

# Chemins absolus
SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"
TEXTS_DIR = DATA_DIR / "texts"
CSV_FILE = DATA_DIR / "tabular" / "reviews.csv"
LISTINGS_CSV = DATA_DIR / "tabular" / "listings.csv"
LOGS_DIR = PROJECT_ROOT / "logs"
TRACKING_DIR = LOGS_DIR / "tracking"

# Colonnes requises
REQUIRED_COLUMNS = {"listing_id": "ID de l'annonce", "comments": "Texte du commentaire"}

# ============================================================================
# FILTRES (OPTION C: ÉLYSÉE UNIQUEMENT)
# ============================================================================
FILTERS = {
    "location": "Élysée",  # ✅ ACTIF: Filtre Élysée via neighbourhood_cleansed
    "neighborhood": None,  # Pas utilisé
}

# ============================================================================
# LOGGING
# ============================================================================


def setup_logging() -> logging.Logger:
    """Configure le système de logging avec fichier détaillé"""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    TRACKING_DIR.mkdir(parents=True, exist_ok=True)

    # Fichier log principal
    log_file = LOGS_DIR / "ingestion_textes.log"

    # Fichier log détaillé avec timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    detailed_log = LOGS_DIR / f"ingestion_textes_detailed_{timestamp}.log"

    logger = logging.getLogger("TextIngestion")
    logger.setLevel(logging.DEBUG)

    # Supprimer les anciens handlers
    logger.handlers = []

    # Handler fichier détaillé
    fh_detailed = logging.FileHandler(detailed_log, encoding="utf-8")
    fh_detailed.setLevel(logging.DEBUG)

    # Handler fichier principal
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
    TEXTS_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    TRACKING_DIR.mkdir(parents=True, exist_ok=True)
    logger.info(f"✓ Répertoire textes prêt: {TEXTS_DIR}")
    logger.info(f"✓ Répertoire logs prêt: {LOGS_DIR}")


def get_tracking_file() -> Path:
    """Récupère le fichier de tracking (CSV)"""
    return TRACKING_DIR / "texts_tracking.csv"


def load_tracking_data() -> set:
    """Charge les IDs déjà traités depuis le fichier de tracking"""
    tracking_file = get_tracking_file()

    if not tracking_file.exists():
        logger.info("📄 Aucun fichier de tracking trouvé - nouveau démarrage")
        return set()

    try:
        df = pd.read_csv(tracking_file)
        treated_ids = set(
            df[df["status"].isin(["créé", "mis_à_jour"])]["listing_id"].unique()
        )

        logger.info(f"📊 {len(treated_ids)} fichiers textes déjà traités")

        return treated_ids
    except Exception as e:
        logger.warning(f"⚠️  Impossible de charger le tracking: {e}")
        return set()


def save_tracking_record(listing_id: int, status: str, message: str) -> None:
    """Sauvegarde une ligne de tracking"""
    tracking_file = get_tracking_file()

    record = {
        "timestamp": datetime.now().isoformat(),
        "listing_id": listing_id,
        "status": status,
        "message": message,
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


def load_reviews_csv() -> pd.DataFrame:
    """
    Charge le fichier reviews.csv

    Returns:
        DataFrame avec les données des commentaires
    """
    if not CSV_FILE.exists():
        logger.error(f"❌ Fichier CSV introuvable: {CSV_FILE}")
        raise FileNotFoundError(f"Le fichier {CSV_FILE} n'existe pas")

    logger.info(f"📖 Chargement de {CSV_FILE}...")
    try:
        df = pd.read_csv(CSV_FILE)
        logger.info(f"✓ {len(df)} commentaires chargés")
        return df
    except Exception as e:
        logger.error(f"❌ Erreur lors de la lecture du CSV: {e}")
        raise


def get_filtered_listing_ids() -> set:
    """
    Charge les IDs des listings correspondant aux filtres (Élysée uniquement)

    Returns:
        Set des listing_ids à traiter
    """
    logger.info(f"📖 Chargement des listings filtrés de {LISTINGS_CSV}...")
    try:
        df_listings = pd.read_csv(LISTINGS_CSV)

        original_count = len(df_listings)

        # Filtre Élysée (neighbourhood_cleansed)
        if FILTERS["location"]:
            if "neighbourhood_cleansed" in df_listings.columns:
                df_listings = df_listings[
                    df_listings["neighbourhood_cleansed"].str.contains(
                        FILTERS["location"], case=False, na=False
                    )
                ]
                logger.info(
                    f"  → Filtre Élysée: {len(df_listings)} listings (était {original_count})"
                )
                original_count = len(df_listings)

        # Filtre supplémentaire (non utilisé)
        if FILTERS["neighborhood"]:
            if "neighbourhood_cleansed" in df_listings.columns:
                df_listings = df_listings[
                    df_listings["neighbourhood"].str.contains(
                        FILTERS["neighborhood"], case=False, na=False
                    )
                ]
                logger.info(
                    f"  → Filtre 8e arr.: {len(df_listings)} listings (était {original_count})"
                )

        listing_ids = set(df_listings["id"].astype(int).unique())
        logger.info(f"✓ {len(listing_ids)} listings à traiter pour Élysée")
        return listing_ids

    except Exception as e:
        logger.error(f"❌ Erreur lors du chargement des listings filtrés: {e}")
        raise


def validate_columns(df: pd.DataFrame) -> None:
    """
    Valide que les colonnes requises existent

    Args:
        df: DataFrame à valider

    Raises:
        ValueError: Si des colonnes manquent
    """
    missing = []
    for col in REQUIRED_COLUMNS.keys():
        if col not in df.columns:
            missing.append(col)

    if missing:
        logger.error(f"❌ Colonnes manquantes: {missing}")
        logger.error(f"Colonnes disponibles: {list(df.columns)}")
        raise ValueError(f"Colonnes requises manquantes: {missing}")

    logger.info(f"✓ Colonnes requises présentes: {list(REQUIRED_COLUMNS.keys())}")


def clean_html_tags(text: str) -> str:
    """
    Supprime les balises HTML simples tout en conservant l'UTF-8

    Args:
        text: Texte potentiellement contaminé par du HTML

    Returns:
        Texte nettoyé
    """
    if not isinstance(text, str):
        return ""

    # Supprimer les balises auto-fermantes courantes
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<hr\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<li\s*/?>", "• ", text, flags=re.IGNORECASE)

    # Supprimer les balises génériques
    text = re.sub(r"<[^>]+>", "", text)

    # Nettoyer les espaces multiples
    text = re.sub(r"\n\s*\n", "\n\n", text)
    text = re.sub(r"  +", " ", text)

    # Conserver l'UTF-8 (pas d'escape)
    return text.strip()


def text_file_exists(listing_id: int) -> bool:
    """
    Vérifie si un fichier texte existe déjà (Pilier d'Idempotence)

    Args:
        listing_id: ID de l'annonce

    Returns:
        True si le fichier existe, False sinon
    """
    text_path = TEXTS_DIR / f"{listing_id}.txt"
    return text_path.exists()


def group_reviews_by_listing(
    df: pd.DataFrame, filtered_listing_ids: set = None
) -> Dict[int, List[str]]:
    """
    Regroupe les commentaires par listing_id

    Si filtered_listing_ids est fourni, seuls les commentaires de ces listings sont traités

    Args:
        df: DataFrame des commentaires
        filtered_listing_ids: Set optionnel des listing_ids à traiter

    Returns:
        Dict {listing_id: [commentaires]}
    """
    logger.info("📊 Regroupement des commentaires par annonce...")

    grouped = {}
    errors = 0

    for idx, row in df.iterrows():
        try:
            listing_id = row["listing_id"]
            comment = row["comments"]

            # Valider les données
            if pd.isna(listing_id) or pd.isna(comment):
                errors += 1
                continue

            listing_id = int(listing_id)

            # Filtrer par les IDs sélectionnés (Élysée)
            if filtered_listing_ids and listing_id not in filtered_listing_ids:
                continue

            comment_text = clean_html_tags(str(comment))

            if not comment_text:  # Ignorer les commentaires vides après nettoyage
                continue

            # Ajouter au dictionnaire groupé
            if listing_id not in grouped:
                grouped[listing_id] = []
            grouped[listing_id].append(comment_text)

        except Exception as e:
            errors += 1
            logger.debug(f"  ⚠️  Erreur ligne {idx}: {type(e).__name__}: {str(e)[:80]}")
            continue

    if errors > 0:
        logger.warning(f"  ⚠️  {errors} lignes problématiques ignorées")

    logger.info(f"✓ {len(grouped)} annonces avec commentaires groupées")
    return grouped


def write_text_file(
    listing_id: int, comments: List[str], overwrite: bool = False
) -> Tuple[bool, str]:
    """
    Écrit un fichier texte pour une annonce

    Format:
    --------
    Commentaires pour l'annonce 2719440:

    • Commentaire 1
    • Commentaire 2
    • Commentaire 3

    Args:
        listing_id: ID de l'annonce
        comments: Liste des commentaires
        overwrite: Si True, régénère même si fichier existe

    Returns:
        Tuple (succès: bool, message: str)
    """
    text_path = TEXTS_DIR / f"{listing_id}.txt"

    # Vérifier l'idempotence
    if text_path.exists() and not overwrite:
        save_tracking_record(
            listing_id, "déjà_présent", f"{len(comments)} commentaires"
        )
        return True, "Déjà présent"

    try:
        # Construire le contenu
        header = f"Commentaires pour l'annonce {listing_id}:\n\n"
        body = "\n".join([f"• {comment}" for comment in comments])
        content = header + body

        # Écrire le fichier en UTF-8
        with open(text_path, "w", encoding="utf-8") as f:
            f.write(content)

        file_size_kb = text_path.stat().st_size / 1024
        success_msg = f"✓ Créé ({len(comments)} avis, {file_size_kb:.1f}KB)"
        save_tracking_record(listing_id, "créé", success_msg)
        return True, success_msg

    except IOError as e:
        err_msg = f"Erreur I/O: {str(e)[:50]}"
        save_tracking_record(listing_id, "erreur", err_msg)
        return False, err_msg
    except Exception as e:
        err_msg = f"Erreur: {type(e).__name__[:30]}"
        save_tracking_record(listing_id, "erreur", err_msg)
        return False, err_msg


# ============================================================================
# FONCTION PRINCIPALE
# ============================================================================


def ingest_texts(overwrite: bool = False) -> None:
    """
    Fonction principale d'ingestion des textes

    Args:
        overwrite: Si True, régénère tous les fichiers
    """

    logger.info("=" * 80)
    logger.info("🚀 DÉMARRAGE DE L'INGESTION DES TEXTES")
    logger.info("=" * 80)


def ingest_texts(overwrite: bool = False) -> None:
    """
    Fonction principale d'ingestion des textes

    Args:
        overwrite: Si True, régénère tous les fichiers
    """

    logger.info("=" * 80)
    logger.info("🚀 DÉMARRAGE DE L'INGESTION DES TEXTES - ÉLYSÉE")
    logger.info("=" * 80)
    logger.info(f"🕐 Heure: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    try:
        # Étape 1: Préparation
        create_directories()
        treated_ids = load_tracking_data()

        # Étape 2: Charger et valider les données
        df = load_reviews_csv()
        validate_columns(df)
        logger.debug(f"📍 Reviews chargés: {len(df)}")

        # Étape 2b: Charger les listings filtrés (Élysée)
        filtered_listing_ids = get_filtered_listing_ids()

        # Étape 3: Regrouper par annonce (avec filtrage Élysée)
        grouped = group_reviews_by_listing(df, filtered_listing_ids)
        logger.info(f"📊 {len(grouped)} annonces avec commentaires groupées")

        if not grouped:
            logger.warning("❌ Aucune annonce avec commentaires à traiter")
            return

        # Étape 3b: Filtrer sur les IDs non traités
        if not overwrite:
            grouped_to_process = {
                k: v for k, v in grouped.items() if k not in treated_ids
            }
            logger.info(f"⏭️  {len(grouped_to_process)} fichiers non encore traités")
            if len(grouped_to_process) == 0:
                logger.info("✅ Aucun nouveau fichier texte à créer!")
                return
        else:
            grouped_to_process = grouped
            logger.info(f"🔄 Mode --overwrite: régénération de {len(grouped)} fichiers")

        # Étape 4: Écriture des fichiers avec barre de progression
        logger.info(f"📝 Écriture des fichiers textes...")
        logger.info(f"📁 Destination: {TEXTS_DIR}")

        stats = {
            "créés": 0,
            "déjà_présent": 0,
            "erreur": 0,
        }

        failed_ids = []

        for listing_id, comments in tqdm(
            grouped_to_process.items(), desc="Textes", unit="fichiers"
        ):
            success, message = write_text_file(
                listing_id, comments, overwrite=overwrite
            )

            if success:
                if "Déjà" in message:
                    stats["déjà_présent"] += 1
                else:
                    stats["créés"] += 1
                    logger.debug(f"✓ ID {listing_id}: {message}")
            else:
                stats["erreur"] += 1
                failed_ids.append((listing_id, message))
                logger.debug(f"❌ ID {listing_id}: {message}")

        # Étape 5: Résumé détaillé
        logger.info("=" * 80)
        logger.info("📈 RÉSUMÉ DE L'INGESTION TEXTUELLE")
        logger.info("=" * 80)
        logger.info(f"✓ Fichiers créés:    {stats['créés']:5d}")
        logger.info(f"♻️  Déjà présents:    {stats['déjà_présent']:5d}")
        logger.info(f"❌ Erreurs:          {stats['erreur']:5d}")
        logger.info(f"📁 Total fichiers:   {len(list(TEXTS_DIR.glob('*.txt'))):5d}")

        total_size_mb = sum(f.stat().st_size for f in TEXTS_DIR.glob("*.txt")) / (
            1024 * 1024
        )
        logger.info(f"💾 Taille corpus:    {total_size_mb:6.1f} MB")

        # Fichier de résumé des erreurs
        if failed_ids:
            logger.info(
                f"\n⚠️  {len(failed_ids)} Fichiers en erreur - voir tracking pour détails"
            )
            error_file = LOGS_DIR / "errors_textes_summary.txt"
            with open(error_file, "w", encoding="utf-8") as f:
                f.write(f"Erreurs d'ingestion textes - {datetime.now()}\n")
                f.write("=" * 50 + "\n\n")
                for listing_id, error_msg in sorted(failed_ids[:50]):
                    f.write(f"ID {listing_id}: {error_msg}\n")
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
    parser = argparse.ArgumentParser(
        description="Ingestion des textes (reviews) du Data Lake ImmoVision360"
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Régénérer tous les fichiers textes existants (ne pas respecter l'idempotence)",
    )

    args = parser.parse_args()
    ingest_texts(overwrite=args.overwrite)
