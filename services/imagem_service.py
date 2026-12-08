from pathlib import Path
from uuid import uuid4
from PIL import Image
from io import BytesIO

ROOT = Path(__file__).resolve().parents[1]
UPLOAD_DIR = ROOT / "uploads" / "esmaltes"

def salvar_imagem(upload):
    if upload is None:
        return None
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    imagem = Image.open(BytesIO(upload.getvalue())).convert("RGB")
    nome = f"{uuid4().hex}.jpg"
    destino = UPLOAD_DIR / nome
    imagem.thumbnail((1400, 1400))
    imagem.save(destino, "JPEG", quality=88, optimize=True)
    return str(destino)

def excluir_imagem(caminho):
    if caminho:
        arquivo = Path(caminho)
        if arquivo.exists() and UPLOAD_DIR in arquivo.parents:
            arquivo.unlink()
