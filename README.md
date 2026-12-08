# Meu Acervo de Esmaltes

Aplicação pessoal para cadastrar, fotografar, pesquisar e organizar uma coleção de esmaltes.

## Requisitos
- Python 3.10 ou superior
- pip

## Instalação

No terminal, dentro da pasta do projeto:

```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

Linux/macOS:
```bash
source .venv/bin/activate
```

Instale as dependências e execute:

```bash
pip install -r requirements.txt
streamlit run app.py
```

O navegador abrirá o sistema. O banco SQLite será criado automaticamente na primeira execução.

## Banco de dados
- `database/schema.sql`: estrutura das tabelas, sem dados iniciais.
- `database/esmaltes.db`: banco criado automaticamente quando o sistema iniciar.

## Armazenamento e privacidade
Esta versão salva o banco e as fotografias localmente na pasta do projeto. É adequada para testar em um computador. Para acesso sincronizado de vários dispositivos, será necessário hospedar a aplicação e migrar o armazenamento para um banco e serviço de imagens em nuvem.

## Funcionalidades iniciais
- Dashboard com estatísticas
- Cadastro de esmaltes com foto
- Catálogo com pesquisa e filtros
- Edição de situação, favoritos e observações
- Paleta de cores
- Cadastro de marcas, cores e acabamentos
- Backup do banco e exportação CSV
