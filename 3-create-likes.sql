CREATE TABLE likes (
    pid INT REFERENCES post(aid)     ON DELETE CASCADE,
    aid INT REFERENCES account(aid)  ON DELETE CASCADE,
    PRIMARY KEY (pid, aid)
);
