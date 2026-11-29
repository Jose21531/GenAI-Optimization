"""Publica en Hugging Face el adapter QLoRA del Formulador (el original de Entrega 2).

Sube exactamente los dos archivos del zip publicado en el repositorio, tras verificar su
SHA-256, junto con la ficha MODEL_CARD.md como README.md. Imprime la revisión (commit) del
repositorio HF, que debe copiarse a la configuración de Entrega 4 para cargarlo fijado.

Uso (una vez, con un token de escritura de la cuenta que publica):
  pip install huggingface_hub
  huggingface-cli login            # o exportar HF_TOKEN
  python "Deliverable 4/hf/publicar_adapter.py" --repo-id USUARIO/qwen2.5-1.5b-formulador-lp-qlora
"""

import argparse
import hashlib
import tempfile
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ZIP = REPO / "Deliverable 2/adapter_qlora_qwen25_final.zip"
ZIP_SHA256 = "68583e9dffa6647a5c0b89a74168363264daf246e4337ef1ae0c644243391151"
FILES = {"adapter_config.json", "adapter_model.safetensors"}
CARD = Path(__file__).resolve().parent / "MODEL_CARD.md"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-id", required=True, help="usuario/nombre del repositorio de modelo en HF")
    parser.add_argument("--private", action="store_true", help="no usar: la entrega exige acceso abierto")
    args = parser.parse_args()

    from huggingface_hub import HfApi

    assert hashlib.sha256(ZIP.read_bytes()).hexdigest() == ZIP_SHA256, "el zip no es el adapter publicado"
    api = HfApi()
    api.create_repo(args.repo_id, repo_type="model", private=args.private, exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        folder = Path(temporary)
        with zipfile.ZipFile(ZIP) as archive:
            assert set(archive.namelist()) == FILES, archive.namelist()
            archive.extractall(folder)
        (folder / "README.md").write_text(CARD.read_text(encoding="utf-8"), encoding="utf-8")
        hashes = {name: hashlib.sha256((folder / name).read_bytes()).hexdigest() for name in sorted(FILES)}
        info = api.upload_folder(folder_path=str(folder), repo_id=args.repo_id, repo_type="model",
                                 commit_message="Adapter QLoRA del Formulador (Entrega 2, SHA-256 del zip 68583e9d)")
    print("Publicado:", f"https://huggingface.co/{args.repo_id}")
    print("Revisión (fijar en la configuración):", info.oid)
    for name, digest in hashes.items():
        print(f"  {name}: {digest}")


if __name__ == "__main__":
    main()
