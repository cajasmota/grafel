CREATE FUNCTION refresh_claims() RETURNS void LANGUAGE plpgsql AS $$
BEGIN
  INSERT INTO claim_log SELECT * FROM claim;
END $$;
