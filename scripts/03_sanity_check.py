"""
Script d'audit de la qualité du Data Lake - ImmoVision360
Description: Contrôle qualité complet du Data Lake
- Comptage théorique vs réel des images et textes
- Détection des orphelins (IDs sans fichiers)
- Génération d'un rapport de synthèse
- Vérification de l'intégrité physique
"""

import os
import sys
import pandas as pd
import logging
from pathlib import Path
from datetime import datetime
from typing import Tuple, Dict, List

# ============================================================================
# CONFIGURATION
# ============================================================================

# Chemins absolus
SCRIPT_DIR = Path(__file__).parent
PROJECT_ROOT = SCRIPT_DIR.parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"
IMAGES_DIR = DATA_DIR / "images"
TEXTS_DIR = DATA_DIR / "texts"
TABULAR_DIR = DATA_DIR / "tabular"
LISTINGS_CSV = TABULAR_DIR / "listings.csv"
REVIEWS_CSV = TABULAR_DIR / "reviews.csv"
LOGS_DIR = PROJECT_ROOT / "logs"

# Filtres (doivent correspondre aux scripts 01 et 02)
FILTERS = {
    "location": "Élysée",
    "neighborhood": None,
}

# ============================================================================
# LOGGING
# ============================================================================


def setup_logging() -> logging.Logger:
    """Configure le système de logging"""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    log_file = LOGS_DIR / "sanity_check.log"

    logger = logging.getLogger("SanityCheck")
    logger.setLevel(logging.DEBUG)
    logger.handlers = []

    fh = logging.FileHandler(log_file, encoding="utf-8", mode="w")
    fh.setLevel(logging.DEBUG)

    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(message)s", datefmt="%H:%M:%S"
    )

    fh.setFormatter(formatter)
    ch.setFormatter(formatter)

    logger.addHandler(fh)
    logger.addHandler(ch)

    return logger


logger = setup_logging()

# ============================================================================
# FONCTIONS UTILITAIRES
# ============================================================================


def get_filtered_listings() -> pd.DataFrame:
    """
    Charge listings.csv et applique les filtres Élysée

    Returns:
        DataFrame filtré
    """
    if not LISTINGS_CSV.exists():
        logger.error(f"❌ Fichier manquant: {LISTINGS_CSV}")
        raise FileNotFoundError(f"Le fichier {LISTINGS_CSV} n'existe pas")

    logger.info(f"📖 Chargement listings.csv...")
    df = pd.read_csv(LISTINGS_CSV)

    total_listings = len(df)
    logger.debug(f"   Total listings: {total_listings}")

    # Appliquer les filtres Élysée
    if FILTERS.get("location"):
        df_filtered = df[
            df["neighbourhood_cleansed"].str.contains(
                FILTERS["location"], case=False, na=False
            )
        ]
        filtered_count = len(df_filtered)
        logger.debug(f"   Après filtre '{FILTERS['location']}': {filtered_count}")
    else:
        df_filtered = df

    return df_filtered


def audit_images() -> Tuple[int, int, List[int], float]:
    """
    Audit des images du Data Lake

    Returns:
        Tuple (expected_count, actual_count, orphan_ids, completion_rate)
    """
    logger.info("\n" + "=" * 80)
    logger.info("📊 AUDIT DES IMAGES")
    logger.info("=" * 80)

    # Étape 1: Compter les images attendues
    df_filtered = get_filtered_listings()
    expected_count = len(df_filtered)
    logger.info(f"📋 Images attendues (Élysée): {expected_count}")

    # Étape 2: Compter les images réelles
    images_dir_exists = IMAGES_DIR.exists()
    if not images_dir_exists:
        IMAGES_DIR.mkdir(parents=True, exist_ok=True)
        actual_count = 0
        logger.info(f"📁 Dossier images créé")
    else:
        image_files = list(IMAGES_DIR.glob("*.jpg"))
        actual_count = len(image_files)
        logger.info(f"📁 Images réelles trouvées: {actual_count}")

    # Étape 3: Déterminer les orphelins
    orphan_ids = []
    if images_dir_exists and expected_count > 0:
        expected_ids = set(df_filtered["id"].astype(int))
        actual_ids = set()

        for img_file in IMAGES_DIR.glob("*.jpg"):
            try:
                img_id = int(img_file.stem)
                actual_ids.add(img_id)
            except ValueError:
                logger.warning(f"⚠️  Fichier mal nommé: {img_file.name}")

        orphan_ids = sorted(list(expected_ids - actual_ids))

    # Étape 4: Taux de complétion
    if expected_count > 0:
        completion_rate = (actual_count / expected_count) * 100
    else:
        completion_rate = 0.0

    logger.info(f"✅ Taux de complétion: {completion_rate:.1f}% ({actual_count}/{expected_count})")

    if orphan_ids:
        logger.info(f"⚠️  {len(orphan_ids)} orphelins détectés")
        logger.debug(f"   Premiers 5 orphelins: {orphan_ids[:5]}")

    return expected_count, actual_count, orphan_ids, completion_rate


def audit_texts() -> Tuple[int, int, List[int], float]:
    """
    Audit des fichiers textes du Data Lake

    Returns:
        Tuple (expected_count, actual_count, orphan_ids, completion_rate)
    """
    logger.info("\n" + "=" * 80)
    logger.info("📄 AUDIT DES TEXTES")
    logger.info("=" * 80)

    # Étape 1: Compter les textes attendus
    df_listings = get_filtered_listings()
    expected_count = len(df_listings)
    logger.info(f"📋 Fichiers textes attendus (Élysée): {expected_count}")

    # Étape 2: Compter les fichiers textes réels
    texts_dir_exists = TEXTS_DIR.exists()
    if not texts_dir_exists:
        TEXTS_DIR.mkdir(parents=True, exist_ok=True)
        actual_count = 0
        logger.info(f"📁 Dossier textes créé")
    else:
        text_files = list(TEXTS_DIR.glob("*.txt"))
        actual_count = len(text_files)
        logger.info(f"📁 Fichiers textes trouvés: {actual_count}")

    # Étape 3: Déterminer les orphelins
    orphan_ids = []
    if texts_dir_exists and expected_count > 0:
        expected_ids = set(df_listings["id"].astype(int))
        actual_ids = set()

        for text_file in TEXTS_DIR.glob("*.txt"):
            try:
                txt_id = int(text_file.stem)
                actual_ids.add(txt_id)
            except ValueError:
                logger.warning(f"⚠️  Fichier mal nommé: {text_file.name}")

        orphan_ids = sorted(list(expected_ids - actual_ids))

    # Étape 4: Taux de complétion
    if expected_count > 0:
        completion_rate = (actual_count / expected_count) * 100
    else:
        completion_rate = 0.0

    logger.info(f"✅ Taux de complétion: {completion_rate:.1f}% ({actual_count}/{expected_count})")

    if orphan_ids:
        logger.info(f"⚠️  {len(orphan_ids)} orphelins détectés")
        logger.debug(f"   Premiers 5 orphelins: {orphan_ids[:5]}")

    return expected_count, actual_count, orphan_ids, completion_rate


def audit_disk_usage() -> Dict[str, float]:
    """
    Audit l'utilisation disque du Data Lake

    Returns:
        Dict avec tailles en MB
    """
    logger.info("\n" + "=" * 80)
    logger.info("💾 AUDIT DE L'ESPACE DISQUE")
    logger.info("=" * 80)

    usage = {
        "images_mb": 0.0,
        "texts_mb": 0.0,
        "total_mb": 0.0,
    }

    # Images
    if IMAGES_DIR.exists():
        img_size = sum(f.stat().st_size for f in IMAGES_DIR.glob("*.jpg"))
        usage["images_mb"] = img_size / (1024 * 1024)
        logger.info(f"📁 Images: {usage['images_mb']:.1f} MB")

    # Textes
    if TEXTS_DIR.exists():
        text_size = sum(f.stat().st_size for f in TEXTS_DIR.glob("*.txt"))
        usage["texts_mb"] = text_size / (1024 * 1024)
        logger.info(f"📄 Textes: {usage['texts_mb']:.1f} MB")

    usage["total_mb"] = usage["images_mb"] + usage["texts_mb"]
    logger.info(f"📊 Total: {usage['total_mb']:.1f} MB")

    return usage


def generate_report(
    img_expected: int,
    img_actual: int,
    img_orphans: List[int],
    img_completion: float,
    txt_expected: int,
    txt_actual: int,
    txt_orphans: List[int],
    txt_completion: float,
    disk_usage: Dict[str, float],
) -> None:
    """
    Génère un rapport de synthèse dans un fichier
    """
    report_file = LOGS_DIR / f"sanity_check_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

    with open(report_file, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("🔍 AUDIT DE QUALITÉ - DATA LAKE IMMOVISION360\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Quartier filtré: {FILTERS.get('location', 'TOUS')}\n\n")

        # IMAGES
        f.write("📊 IMAGES\n")
        f.write("-" * 40 + "\n")
        f.write(f"Attendues:        {img_expected}\n")
        f.write(f"Réelles:          {img_actual}\n")
        f.write(f"Taux complétion:  {img_completion:.1f}%\n")
        f.write(f"Orphelins:        {len(img_orphans)}\n")

        if img_orphans:
            f.write(f"\nPremiers orphelins (imitation à télécharger):\n")
            for orphan_id in img_orphans[:10]:
                f.write(f"  - ID {orphan_id}\n")
            if len(img_orphans) > 10:
                f.write(f"  ... et {len(img_orphans) - 10} autres\n")

        # TEXTES
        f.write("\n📄 TEXTES\n")
        f.write("-" * 40 + "\n")
        f.write(f"Attendus:         {txt_expected}\n")
        f.write(f"Réels:            {txt_actual}\n")
        f.write(f"Taux complétion:  {txt_completion:.1f}%\n")
        f.write(f"Orphelins:        {len(txt_orphans)}\n")

        if txt_orphans:
            f.write(f"\nPremiers orphelins (à créer):\n")
            for orphan_id in txt_orphans[:10]:
                f.write(f"  - ID {orphan_id}\n")
            if len(txt_orphans) > 10:
                f.write(f"  ... et {len(txt_orphans) - 10} autres\n")

        # ESPACE DISQUE
        f.write("\n💾 ESPACE DISQUE\n")
        f.write("-" * 40 + "\n")
        f.write(f"Images:     {disk_usage['images_mb']:8.1f} MB\n")
        f.write(f"Textes:     {disk_usage['texts_mb']:8.1f} MB\n")
        f.write(f"Total:      {disk_usage['total_mb']:8.1f} MB\n")

        # ANALYSE
        f.write("\n📈 ANALYSE ET RECOM MANDATIONS\n")
        f.write("-" * 40 + "\n")

        if img_completion < 100:
            diff = img_expected - img_actual
            f.write(f"\n⚠️  IMAGES: {diff} manquent (({img_actual}/{img_expected})\n")
            f.write("   Causes possibles:\n")
            f.write("   - URLs mortes (Airbnb a supprimé l'annonce)\n")
            f.write("   - Erreurs réseau (timeout, 403 Forbidden)\n")
            f.write("   - Images corrompues ou non-images\n")
            f.write("   → Relancer: uv run python scripts/01_ingestion_images.py\n")

        if txt_completion < 100:
            diff = txt_expected - txt_actual
            f.write(f"\n⚠️  TEXTES: {diff} manquent ({txt_actual}/{txt_expected})\n")
            f.write("   Causes possibles:\n")
            f.write("   - Aucun commentaire pour cette annonce\n")
            f.write("   - Erreur d'écriture fichier\n")
            f.write("   → Relancer: uv run python scripts/02_ingestion_textes.py --overwrite\n")

        if img_completion == 100 and txt_completion == 100:
            f.write("\n✅ CONTRÔLE QUALITÉ: SUCCÈS COMPLET!\n")
            f.write("   Tous les fichiers attendus sont présents.\n")
            f.write("   Data Lake prêt pour la Phase 2 (IA Vision + NLP)\n")

        f.write("\n" + "=" * 80 + "\n")

    logger.info(f"📝 Rapport sauvegardé: {report_file}")


# ============================================================================
# FONCTION PRINCIPALE
# ============================================================================


def sanity_check() -> None:
    """Fonction principale d'audit complet"""

    logger.info("=" * 80)
    logger.info("🔍 DÉMARRAGE DE L'AUDIT QUALITÉ - DATALAKE IMMOVISION360")
    logger.info("=" * 80)
    logger.info(f"🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    try:
        # Audit des images
        img_exp, img_act, img_orph, img_comp = audit_images()

        # Audit des textes
        txt_exp, txt_act, txt_orph, txt_comp = audit_texts()

        # Audit disque
        disk = audit_disk_usage()

        # Rapport
        logger.info("\n" + "=" * 80)
        logger.info("📋 SYNTHÈSE FINALE")
        logger.info("=" * 80)
        logger.info(f"Images:  {img_act:5d}/{img_exp:5d} ({img_comp:5.1f}%)")
        logger.info(f"Textes:  {txt_act:5d}/{txt_exp:5d} ({txt_comp:5.1f}%)")
        logger.info(f"Disque:  {disk['total_mb']:8.1f} MB")

        # Générer le rapport
        generate_report(
            img_exp, img_act, img_orph, img_comp,
            txt_exp, txt_act, txt_orph, txt_comp,
            disk,
        )

        # Statut final
        logger.info("=" * 80)
        if img_comp == 100 and txt_comp == 100:
            logger.info("✅ AUDIT COMPLET - DATA LAKE VALIDÉ!")
        else:
            logger.info(f"⚠️  AUDIT COMPLET - Relancez les scripts d'ingestion")
        logger.info("=" * 80)

    except Exception as e:
        logger.error(f"❌ Erreur fatale: {e}", exc_info=True)
        sys.exit(1)


# ============================================================================
# POINT D'ENTRÉE
# ============================================================================

if __name__ == "__main__":
    sanity_check()
