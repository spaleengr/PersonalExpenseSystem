CREATE TABLE IF NOT EXISTS categorie (
    id_categoria INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_categoria TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS spese (
    id_spesa INTEGER PRIMARY KEY AUTOINCREMENT,
    data_spesa TEXT NOT NULL,
    importo REAL NOT NULL CHECK (importo > 0),
    id_categoria INTEGER NOT NULL,
    descrizione TEXT,
    FOREIGN KEY (id_categoria)
        REFERENCES categorie(id_categoria)
);

CREATE TABLE IF NOT EXISTS budget (
    id_budget INTEGER PRIMARY KEY AUTOINCREMENT,
    mese TEXT NOT NULL,
    id_categoria INTEGER NOT NULL,
    importo_budget REAL NOT NULL CHECK (importo_budget > 0),
    UNIQUE (mese, id_categoria),
    FOREIGN KEY (id_categoria)
        REFERENCES categorie(id_categoria)
);


INSERT OR IGNORE INTO categorie (nome_categoria)
VALUES ('Alimentari');

INSERT OR IGNORE INTO categorie (nome_categoria)
VALUES ('Trasporti');

INSERT OR IGNORE INTO categorie (nome_categoria)
VALUES ('Salute');

INSERT OR IGNORE INTO categorie (nome_categoria)
VALUES ('Hobby');