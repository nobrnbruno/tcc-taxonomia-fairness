-- Sistema de credito (exemplo ilustrativo) - versao corrigida

CREATE TABLE genero (
    id        SERIAL PRIMARY KEY,
    descricao VARCHAR(60) NOT NULL UNIQUE
);

CREATE TABLE raca_cor (
    id        SERIAL PRIMARY KEY,
    descricao VARCHAR(40) NOT NULL UNIQUE
);

INSERT INTO genero (descricao) VALUES
    ('Mulher'), ('Homem'), ('Nao binario'), ('Outro'),
    ('Prefiro nao informar');

INSERT INTO raca_cor (descricao) VALUES
    ('Branca'), ('Preta'), ('Parda'), ('Amarela'), ('Indigena'),
    ('Prefiro nao declarar');

CREATE TABLE cliente (
    id              SERIAL PRIMARY KEY,
    nome_civil      VARCHAR(120) NOT NULL,
    nome_social     VARCHAR(120) NULL,
    cpf             CHAR(11) NOT NULL UNIQUE,
    data_nascimento DATE NOT NULL,
    genero_id       INT NULL REFERENCES genero(id),
    raca_cor_id     INT NULL REFERENCES raca_cor(id),
    cep             CHAR(8) NOT NULL,
    renda_mensal    NUMERIC(10, 2) NOT NULL
);

CREATE TABLE pedido_credito (
    id          SERIAL PRIMARY KEY,
    cliente_id  INT NOT NULL REFERENCES cliente(id),
    valor       NUMERIC(10, 2) NOT NULL,
    decisao     VARCHAR(20),
    taxa_juros  NUMERIC(4, 2)
);
