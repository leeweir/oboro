CREATE TABLE IF NOT EXISTS scores (
  code INTEGER NOT NULL,
  player TEXT NOT NULL,
  proof TEXT NOT NULL,
  ticks INTEGER NOT NULL CHECK(ticks BETWEEN 1 AND 57600),
  hits INTEGER NOT NULL,
  parries INTEGER NOT NULL,
  best INTEGER NOT NULL,
  created INTEGER NOT NULL,
  name TEXT,
  PRIMARY KEY(code,player),
  UNIQUE(code,proof)
);
CREATE INDEX IF NOT EXISTS top_runs ON scores(code,ticks ASC,hits ASC,parries DESC,created ASC);
