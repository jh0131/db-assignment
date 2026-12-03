CREATE TABLE follows (
    follower INT REFERENCES account(aid) ON DELETE CASCADE,
    followee INT REFERENCES account(aid) ON DELETE CASCADE,
    PRIMARY KEY (follower, followee),
    CHECK (follower <> followee)
);
