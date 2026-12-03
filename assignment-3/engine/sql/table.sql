DROP TABLE IF EXISTS interaction;
CREATE TABLE interaction (
    uindex INTEGER NOT NULL,
    iindex INTEGER NOT NULL,
    UNIQUE (uindex, iindex)
);
DROP TABLE IF EXISTS recommend;
CREATE TABLE recommend (
    uindex INTEGER NOT NULL,
    iindex INTEGER NOT NULL,
    ranking INTEGER NOT NULL
);
