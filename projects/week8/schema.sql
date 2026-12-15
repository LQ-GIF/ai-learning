-- W8 Day1：建筑案例表
CREATE TABLE IF NOT EXISTS cases(
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,
    location    TEXT    NOT NULL,
    case_type   TEXT    NOT NULL,
    area        INTEGER,
    created_at  TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);
