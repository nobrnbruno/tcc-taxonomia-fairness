-- Sistema de credito (exemplo ilustrativo) - versao com smells

CREATE TABLE cliente (
    id              SERIAL PRIMARY KEY,
    nome            VARCHAR(120) NOT NULL,
    cpf             CHAR(11) NOT NULL UNIQUE,
    data_nascimento DATE NOT NULL,
    sexo            CHAR(1) NOT NULL CHECK (sexo IN ('M', 'F')),
    raca_cor        VARCHAR(20) NOT NULL,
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
