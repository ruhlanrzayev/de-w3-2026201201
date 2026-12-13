-- f) b sorgusunun birlesme acarlari ucun indekslər
CREATE INDEX idx_fact_item ON fact_event (item_key);
CREATE INDEX idx_fact_date ON fact_event (date_key);
