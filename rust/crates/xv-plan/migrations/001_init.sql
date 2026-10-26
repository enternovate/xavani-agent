-- The plan graph. A node is a plan, a task, an evidence row or an artifact.
-- An edge carries the order. An evidence row carries the proof.

CREATE TABLE IF NOT EXISTS node (
  id TEXT PRIMARY KEY,
  kind TEXT NOT NULL,
  title TEXT NOT NULL,
  status TEXT NOT NULL,
  plan_path TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS edge (
  src TEXT NOT NULL,
  dst TEXT NOT NULL,
  kind TEXT NOT NULL,
  PRIMARY KEY (src, dst, kind)
);

CREATE TABLE IF NOT EXISTS evidence (
  id TEXT PRIMARY KEY,
  node_id TEXT NOT NULL,
  command TEXT NOT NULL,
  output_hash TEXT NOT NULL,
  exit_code INTEGER NOT NULL,
  captured_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_node_status ON node(status);
CREATE INDEX IF NOT EXISTS idx_evidence_node ON evidence(node_id);
