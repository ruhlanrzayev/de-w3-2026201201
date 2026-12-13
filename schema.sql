-- ulduz sxemi: 1 fakt cedveli (fact_event) ve 4 olcu (dim_date, dim_person, dim_item, dim_branch)

CREATE SEQUENCE seq_branch_key START 1;
CREATE SEQUENCE seq_item_key START 1;
CREATE SEQUENCE seq_person_key START 1;

CREATE TABLE dim_date (
    date_key    INTEGER  PRIMARY KEY,
    full_date   DATE     NOT NULL UNIQUE,
    year        SMALLINT NOT NULL,
    quarter     SMALLINT NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month       SMALLINT NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name  VARCHAR  NOT NULL,
    day         SMALLINT NOT NULL CHECK (day BETWEEN 1 AND 31),
    day_of_week SMALLINT NOT NULL CHECK (day_of_week BETWEEN 1 AND 7),
    is_weekend  BOOLEAN  NOT NULL
);

CREATE TABLE dim_branch (
    branch_key  INTEGER PRIMARY KEY DEFAULT nextval('seq_branch_key'),
    branch_name VARCHAR NOT NULL UNIQUE
);

CREATE TABLE dim_item (
    item_key INTEGER       PRIMARY KEY DEFAULT nextval('seq_item_key'),
    item_id  INTEGER       NOT NULL UNIQUE,
    title    VARCHAR       NOT NULL,
    category VARCHAR       NOT NULL,
    price    DECIMAL(10,2) NOT NULL CHECK (price > 0)
);

-- SCD tip 2: her versiya ayri setir, person_key versiyanin surroqat acaridir
CREATE TABLE dim_person (
    person_key INTEGER PRIMARY KEY DEFAULT nextval('seq_person_key'),
    person_id  INTEGER NOT NULL,
    name       VARCHAR NOT NULL,
    branch     VARCHAR NOT NULL,
    plan       VARCHAR NOT NULL CHECK (plan IN ('standart', 'premium')),
    valid_from DATE    NOT NULL,
    valid_to   DATE    NOT NULL,
    is_current BOOLEAN NOT NULL,
    UNIQUE (person_id, valid_from),
    CHECK (valid_from < valid_to)
);

CREATE TABLE fact_event (
    event_id   INTEGER       PRIMARY KEY,
    date_key   INTEGER       NOT NULL REFERENCES dim_date (date_key),
    person_key INTEGER       NOT NULL REFERENCES dim_person (person_key),
    item_key   INTEGER       NOT NULL REFERENCES dim_item (item_key),
    branch_key INTEGER       NOT NULL REFERENCES dim_branch (branch_key),
    quantity   SMALLINT      NOT NULL CHECK (quantity > 0),
    revenue    DECIMAL(12,2) NOT NULL CHECK (revenue >= 0)
);
