CREATE DATABASE IF NOT EXISTS controle_visitantes;
USE controle_visitantes;

CREATE TABLE IF NOT EXISTS visitante (
    id_visitante INT AUTO_INCREMENT PRIMARY KEY,
    nome_completo VARCHAR(255) NOT NULL,
    documento VARCHAR(14) NOT NULL UNIQUE,
    data_nascimento DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS unidade (
    id_unidade VARCHAR(50) PRIMARY KEY,
    bloco VARCHAR(20) NOT NULL,
    apartamento VARCHAR(20) NOT NULL,
    ocupada BOOLEAN DEFAULT TRUE,
    morador_responsavel VARCHAR(255) NOT NULL
);

INSERT INTO unidade (
    id_unidade, bloco, apartamento, ocupada, morador_responsavel
) VALUES
    ('Bloco A - 101', 'A', '101', TRUE, 'Carlos Silva'),
    ('Bloco A - 102', 'A', '102', TRUE, 'Ana Souza'),
    ('Bloco B - 201', 'B', '201', TRUE, 'Mariana Oliveira')
ON DUPLICATE KEY UPDATE
    id_unidade = VALUES(id_unidade);

CREATE TABLE IF NOT EXISTS visita (
    id_visita INT AUTO_INCREMENT PRIMARY KEY,
    id_visitante INT NOT NULL,
    id_unidade VARCHAR(50) NOT NULL,
    data_hora_solicitacao DATETIME NOT NULL,
    data_hora_entrada DATETIME NULL,
    data_hora_saida DATETIME NULL,
    status_visita VARCHAR(50) NOT NULL,
    FOREIGN KEY (id_visitante) REFERENCES visitante(id_visitante),
    FOREIGN KEY (id_unidade) REFERENCES unidade(id_unidade)
);
