#!/usr/bin/env python3
"""
Download local models used by the project.
Downloaded external models are stored in models/api_downloaded/.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def download_sbert_model():
    """Download and save the SBERT model."""
    print("\n" + "=" * 70)
    print("Downloading SBERT model")
    print("=" * 70 + "\n")

    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        print("sentence-transformers is not installed.")
        print("Install it with: pip install -r requirements.txt")
        return False

    models_dir = ROOT / "models" / "api_downloaded"
    models_dir.mkdir(parents=True, exist_ok=True)

    model_name = "all-MiniLM-L6-v2"
    model_path = models_dir / model_name

    if model_path.exists():
        print(f"Model {model_name} already exists in {model_path}")
        return True

    print(f"Downloading: {model_name}")
    print(f"Destination: {model_path}")
    print("Estimated size: ~50 MB\n")

    try:
        model = SentenceTransformer(model_name)
        print("\nSaving model...")
        model.save(str(model_path))

        print("Model saved successfully.")
        print(f"Path: {model_path}")

        if model_path.exists():
            files = list(model_path.glob("*"))
            print(f"Files created: {len(files)}")

        return True
    except Exception as exc:
        print(f"Download error: {exc}")
        return False


def download_genai_models():
    """Reminder for cloud GenAI configuration."""
    print("\n" + "=" * 70)
    print("GenAI model (Google Gemini)")
    print("=" * 70 + "\n")
    print("Google Gemini is a cloud service and is not downloaded locally.")
    print("Optional setup:")
    print("  Set GOOGLE_API_KEY, then relaunch the application.")
    print("Demo mode still works without the key.\n")


def verify_models():
    """Verify locally available models."""
    print("\n" + "=" * 70)
    print("Model verification")
    print("=" * 70 + "\n")

    models_dir = ROOT / "models"
    if not models_dir.exists():
        print("models/ folder does not exist")
        return False

    api_downloaded_dir = models_dir / "api_downloaded"
    models = list(api_downloaded_dir.glob("*/"))

    if not models:
        print("No models found in models/api_downloaded")
        return False

    print(f"{len(models)} model(s) found:\n")
    for model_dir in models:
        files = list(model_dir.glob("*"))
        size_mb = sum(f.stat().st_size for f in files if f.is_file()) / (1024 ** 2)
        print(f"  {model_dir.name}")
        print(f"    Files: {len(files)}")
        print(f"    Size: {size_mb:.1f} MB")
        print()

    return True


def main():
    print("\n" + "=" * 70)
    print("AISCA v2.0 - Model Downloader")
    print("=" * 70)

    success_sbert = download_sbert_model()
    download_genai_models()
    verify_models()

    print("=" * 70)
    print("SUMMARY")
    print("=" * 70 + "\n")

    if success_sbert:
        print("Local models downloaded successfully.")
        print("You can now run:")
        print("  python run_both.py")
        print("  streamlit run app/main.py")
        print("  python -m uvicorn api:app --port 8000")
        print("\nModels will load from models/api_downloaded.")
    else:
        print("There was a problem while downloading the model.")
        print("Try:")
        print("  1. Check internet access")
        print("  2. Run: pip install -r requirements.txt")
        print("  3. Run: python scripts/download_models.py")

    print("\n" + "=" * 70 + "\n")
    return 0 if success_sbert else 1


if __name__ == "__main__":
    sys.exit(main())
