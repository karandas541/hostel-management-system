"""Off-site Backup Utility for Hostel Management System.

Ensures database redundancy by copying verified hot-backups off the local disk
to external cloud object storage (AWS S3, Cloudflare R2, MinIO, or Backblaze B2).
"""

import gzip
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config
from scripts.backup_db import create_hot_backup


def compress_backup(backup_file: Path) -> Path:
    """Compress a database backup file using gzip to reduce transfer size."""
    compressed_file = backup_file.with_suffix(".db.gz")
    print(f"[*] Compressing backup {backup_file.name} -> {compressed_file.name}...")
    with open(backup_file, "rb") as f_in:
        with gzip.open(compressed_file, "wb", compresslevel=9) as f_out:
            shutil.copyfileobj(f_in, f_out)
    orig_kb = backup_file.stat().st_size / 1024
    comp_kb = compressed_file.stat().st_size / 1024
    ratio = (1 - (comp_kb / orig_kb)) * 100 if orig_kb > 0 else 0
    print(f"[+] Compressed: {orig_kb:.1f} KB -> {comp_kb:.1f} KB ({ratio:.1f}% reduction)")
    return compressed_file


def upload_to_s3(file_path: Path) -> bool:
    """Upload a backup file to S3 / Cloudflare R2 object storage."""
    try:
        import boto3
        from botocore.config import Config
    except ImportError:
        print("[!] Note: 'boto3' package is not installed. To enable automated S3/R2 uploads, install boto3.")
        return False

    if not config.S3_BUCKET_NAME or not config.S3_ACCESS_KEY_ID or not config.S3_SECRET_ACCESS_KEY:
        print("[!] S3 credentials not fully configured in environment (S3_BUCKET_NAME, S3_ACCESS_KEY_ID, S3_SECRET_ACCESS_KEY).")
        return False

    client_kwargs = {
        "service_name": "s3",
        "aws_access_key_id": config.S3_ACCESS_KEY_ID,
        "aws_secret_access_key": config.S3_SECRET_ACCESS_KEY,
        "region_name": config.S3_REGION_NAME,
        "config": Config(signature_version="s3v4"),
    }
    if config.S3_ENDPOINT_URL:
        client_kwargs["endpoint_url"] = config.S3_ENDPOINT_URL

    s3_client = boto3.client(**client_kwargs)
    s3_key = f"hostel_backups/{file_path.name}"
    print(f"[*] Uploading {file_path.name} to s3://{config.S3_BUCKET_NAME}/{s3_key}...")
    s3_client.upload_file(str(file_path), config.S3_BUCKET_NAME, s3_key)
    print(f"[SUCCESS] Off-site cloud backup upload complete: s3://{config.S3_BUCKET_NAME}/{s3_key}")
    return True


def run_offsite_backup():
    """Execute complete hot-backup, compression, and off-site cloud sync."""
    # 1. Create local verified hot backup
    local_backup = create_hot_backup()

    # 2. Compress the backup file
    compressed_backup = compress_backup(local_backup)

    # 3. Upload to cloud storage if enabled/configured
    if config.OFFSITE_BACKUP_ENABLED or (config.S3_BUCKET_NAME and config.S3_ACCESS_KEY_ID):
        uploaded = upload_to_s3(compressed_backup)
        if uploaded:
            return compressed_backup

    # 4. Fallback: Save to export staging directory for manual / scp retrieval
    export_dir = config.BACKUP_DIR / "offsite_exports"
    export_dir.mkdir(parents=True, exist_ok=True)
    staged_path = export_dir / compressed_backup.name
    shutil.copyfile(compressed_backup, staged_path)
    print(f"[*] Off-site staging archive ready at: {staged_path}")
    print("[*] Tip: Configure S3_BUCKET_NAME, S3_ACCESS_KEY_ID and S3_SECRET_ACCESS_KEY in .env to automate cloud sync.")
    return staged_path


if __name__ == "__main__":
    try:
        final_path = run_offsite_backup()
        print(f"\n[DONE] Offsite backup process finished: {final_path}")
    except Exception as exc:
        print(f"\n[ERROR] Offsite backup failed: {exc}", file=sys.stderr)
        sys.exit(1)
