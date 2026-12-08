
from PIL import Image
from pathlib import Path

# Localização da imagem original
pasta = Path("static/icons")
imagem_original = pasta / "iconeappAnaClara.png"

if not imagem_original.exists():
    raise FileNotFoundError(
        f"Imagem não encontrada: {imagem_original}"
    )

# Abre a imagem original
imagem = Image.open(imagem_original).convert("RGBA")

# Gera os ícones
for tamanho in (192, 512):

    icone = imagem.resize(
        (tamanho, tamanho),
        Image.Resampling.LANCZOS
    )

    destino = pasta / f"icon-{tamanho}.png"

    icone.save(destino, format="PNG")

    print(f"Criado: {destino} ({tamanho}x{tamanho})")

print("\nÍcones criados com sucesso! 🎀")
