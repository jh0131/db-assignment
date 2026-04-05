CREATE TABLE post (
    pid     INT          PRIMARY KEY,
    aid     INT          REFERENCES account(aid) ON DELETE CASCADE,
    content VARCHAR(140)
);
