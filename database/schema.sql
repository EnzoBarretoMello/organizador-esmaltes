
PRAGMA foreign_keys = ON;

-- =============================================
-- 1. TABELA DE MARCAS
-- =============================================

CREATE TABLE IF NOT EXISTS marcas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL UNIQUE
);

INSERT OR IGNORE INTO marcas (nome) VALUES
('Risqué'),
('Colorama'),
('Impala'),
('Dailus'),
('Anita'),
('Vult'),
('Avon'),
('OPI'),
('Essie'),
('Revlon'),
('Mohda'),
('Hits Speciallità'),
('Cora'),
('Big Universo'),
('Ana Hickmann'),
('Ludurana'),
('Nati'),
('Jade'),
('Blant'),
('Latika'),
('Granado'),
('Sally Hansen'),
('China Glaze'),
('Kiko Milano'),
('Bourjois'),
('L''Oréal'),
('Maybelline'),
('BeautyColor'),
('DNA Italy'),
('Studio 35');


-- =============================================
-- 2. TABELA DE CORES
-- =============================================

CREATE TABLE IF NOT EXISTS cores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL UNIQUE,
    codigo_hex TEXT
);

INSERT OR IGNORE INTO cores (nome, codigo_hex) VALUES
('Vermelho', '#E53935'),
('Vermelho Escuro', '#8B0000'),
('Vinho', '#722F37'),
('Bordô', '#800020'),
('Rosa', '#F48FB1'),
('Rosa Claro', '#F8BBD0'),
('Rosa Bebê', '#F4C2C2'),
('Rosa Pink', '#FF1493'),
('Rosa Antigo', '#C08081'),
('Magenta', '#FF00FF'),
('Lilás', '#B39DDB'),
('Lavanda', '#E6E6FA'),
('Roxo', '#800080'),
('Violeta', '#8F00FF'),
('Azul', '#2196F3'),
('Azul Claro', '#81D4FA'),
('Azul Marinho', '#000080'),
('Azul Royal', '#4169E1'),
('Verde', '#4CAF50'),
('Verde Claro', '#A5D6A7'),
('Verde Escuro', '#006400'),
('Verde Menta', '#98FF98'),
('Verde Água', '#7FFFD4'),
('Amarelo', '#FFEB3B'),
('Amarelo Claro', '#FFF9C4'),
('Laranja', '#FF9800'),
('Coral', '#FF7F50'),
('Pêssego', '#FFCBA4'),
('Marrom', '#795548'),
('Marrom Claro', '#A1887F'),
('Caramelo', '#C68E17'),
('Bege', '#D7CCC8'),
('Nude', '#E3BC9A'),
('Branco', '#FFFFFF'),
('Branco Perolado', '#F5F5F5'),
('Preto', '#212121'),
('Cinza', '#9E9E9E'),
('Prata', '#C0C0C0'),
('Dourado', '#D4AF37'),
('Champagne', '#F7E7CE'),
('Cobre', '#B87333'),
('Bronze', '#CD7F32'),
('Transparente', NULL),
('Multicolorido', NULL),
('Furta-Cor', NULL);


-- =============================================
-- 3. TABELA DE ACABAMENTOS
-- =============================================

CREATE TABLE IF NOT EXISTS acabamentos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL UNIQUE
);

INSERT OR IGNORE INTO acabamentos (nome) VALUES
('Cremoso'),
('Metálico'),
('Glitter'),
('Fosco'),
('Perolado'),
('Jelly'),
('Holográfico'),
('Cintilante'),
('Neon'),
('Transparente'),
('Duo Chrome'),
('Flocado'),
('Cat Eye'),
('Glass'),
('Camurça'),
('Areia'),
('Furta-Cor'),
('Multichrome'),
('Cromado'),
('Gel');


-- =============================================
-- 4. TABELA DE ESMALTES
-- =============================================

CREATE TABLE IF NOT EXISTS esmaltes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    marca_id INTEGER REFERENCES marcas(id) ON DELETE SET NULL,
    cor_id INTEGER REFERENCES cores(id) ON DELETE SET NULL,
    acabamento_id INTEGER REFERENCES acabamentos(id) ON DELETE SET NULL,
    imagem TEXT,
    data_aquisicao TEXT,
    favorito INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'Tenho',
    observacoes TEXT,
    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- =============================================
-- 5. TABELA DE HISTÓRICO
-- =============================================

CREATE TABLE IF NOT EXISTS historico (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    esmalte_id INTEGER REFERENCES esmaltes(id) ON DELETE SET NULL,
    descricao TEXT NOT NULL,
    data TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- =============================================
-- 6. ÍNDICES
-- =============================================

CREATE INDEX IF NOT EXISTS idx_esmaltes_nome
ON esmaltes(nome);

CREATE INDEX IF NOT EXISTS idx_esmaltes_marca
ON esmaltes(marca_id);

CREATE INDEX IF NOT EXISTS idx_esmaltes_cor
ON esmaltes(cor_id);


-- =============================================
-- 7. CONSULTAS DE CONFERÊNCIA
-- =============================================

SELECT * FROM marcas ORDER BY nome;

SELECT * FROM cores ORDER BY nome;

SELECT * FROM acabamentos ORDER BY nome;


-- =========================================
-- LISTA DE DESEJOS
-- =========================================

CREATE TABLE IF NOT EXISTS lista_desejos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    nome TEXT NOT NULL,

    marca_id INTEGER,
    cor_id INTEGER,
    acabamento_id INTEGER,

    imagem TEXT,

    preco_estimado REAL,
    link_loja TEXT,

    prioridade TEXT NOT NULL DEFAULT 'Média',

    observacoes TEXT,

    status TEXT NOT NULL DEFAULT 'Quero comprar',

    criado_em TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (marca_id)
        REFERENCES marcas(id)
        ON DELETE SET NULL,

    FOREIGN KEY (cor_id)
        REFERENCES cores(id)
        ON DELETE SET NULL,

    FOREIGN KEY (acabamento_id)
        REFERENCES acabamentos(id)
        ON DELETE SET NULL
);

-- Índices para facilitar as consultas

CREATE INDEX IF NOT EXISTS idx_desejos_nome
ON lista_desejos(nome);

CREATE INDEX IF NOT EXISTS idx_desejos_status
ON lista_desejos(status);

CREATE INDEX IF NOT EXISTS idx_desejos_prioridade
ON lista_desejos(prioridade);
