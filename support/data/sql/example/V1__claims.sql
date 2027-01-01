CREATE TABLE ods.claim (id int primary key, org int references ods.org(id));
CREATE VIEW v_claim AS SELECT * FROM ods.claim;
INSERT INTO claim_log SELECT * FROM ods.claim;
CREATE TABLE orders (id int primary key, total int);
