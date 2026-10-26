//! The plan graph. A node is a task, an edge is the order, evidence is the proof.

use std::fmt;
use std::path::Path;

use rusqlite::{params, Connection};
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};

/// The migration that creates the graph.
pub const MIGRATION: &str = include_str!("../migrations/001_init.sql");

/// Where a task stands.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Status {
    /// Not started.
    Todo,
    /// In progress.
    Doing,
    /// Waiting on something.
    Blocked,
    /// Closed on evidence.
    Done,
    /// Decided against.
    Dropped,
}

impl Status {
    /// The string stored in the database.
    pub fn as_str(self) -> &'static str {
        match self {
            Status::Todo => "todo",
            Status::Doing => "doing",
            Status::Blocked => "blocked",
            Status::Done => "done",
            Status::Dropped => "dropped",
        }
    }

    /// Read a status back from the database.
    pub fn from_db(value: &str) -> Option<Status> {
        Some(match value {
            "todo" => Status::Todo,
            "doing" => Status::Doing,
            "blocked" => Status::Blocked,
            "done" => Status::Done,
            "dropped" => Status::Dropped,
            _ => return None,
        })
    }
}

impl fmt::Display for Status {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(self.as_str())
    }
}

/// One node in the graph.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Node {
    /// Stable task id.
    pub id: String,
    /// plan, task, evidence or artifact.
    pub kind: String,
    /// Human title.
    pub title: String,
    /// Where the task stands.
    pub status: Status,
    /// The plan file the node came from.
    pub plan_path: Option<String>,
}

/// One evidence row.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Evidence {
    /// The node the proof belongs to.
    pub node_id: String,
    /// The command that was run.
    pub command: String,
    /// The hash of the output.
    pub output_hash: String,
    /// The exit code.
    pub exit_code: i32,
}

/// A task parsed out of a markdown plan.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ParsedTask {
    /// The task id from the heading.
    pub id: String,
    /// The heading text.
    pub title: String,
    /// Paths the task produces.
    pub files: Vec<String>,
    /// The command that proves the task.
    pub verify: Option<String>,
}

/// The plan graph store.
pub struct Store {
    conn: Connection,
}

impl Store {
    /// Open a store and apply the migration.
    pub fn open(path: &Path) -> anyhow::Result<Store> {
        let conn = Connection::open(path)?;
        conn.execute_batch(MIGRATION)?;
        Ok(Store { conn })
    }

    /// Open an in-memory store, for tests.
    pub fn open_memory() -> anyhow::Result<Store> {
        let conn = Connection::open_in_memory()?;
        conn.execute_batch(MIGRATION)?;
        Ok(Store { conn })
    }

    /// Insert a node. Inserting the same id twice is an error.
    pub fn insert_node(&self, node: &Node) -> anyhow::Result<()> {
        self.conn.execute(
            "INSERT INTO node (id, kind, title, status, plan_path, created_at, updated_at)
             VALUES (?1, ?2, ?3, ?4, ?5, datetime('now'), datetime('now'))",
            params![
                node.id,
                node.kind,
                node.title,
                node.status.as_str(),
                node.plan_path
            ],
        )?;
        Ok(())
    }

    /// Change a node status.
    pub fn set_status(&self, id: &str, status: Status) -> anyhow::Result<()> {
        self.conn.execute(
            "UPDATE node SET status = ?2, updated_at = datetime('now') WHERE id = ?1",
            params![id, status.as_str()],
        )?;
        Ok(())
    }

    /// Read one node.
    pub fn get(&self, id: &str) -> anyhow::Result<Option<Node>> {
        let mut stmt = self
            .conn
            .prepare("SELECT id, kind, title, status, plan_path FROM node WHERE id = ?1")?;
        let mut rows = stmt.query(params![id])?;
        if let Some(row) = rows.next()? {
            let raw: String = row.get(3)?;
            Ok(Some(Node {
                id: row.get(0)?,
                kind: row.get(1)?,
                title: row.get(2)?,
                status: Status::from_db(&raw).unwrap_or(Status::Todo),
                plan_path: row.get(4)?,
            }))
        } else {
            Ok(None)
        }
    }

    /// Add an order edge.
    pub fn add_edge(&self, src: &str, dst: &str, kind: &str) -> anyhow::Result<()> {
        self.conn.execute(
            "INSERT OR IGNORE INTO edge (src, dst, kind) VALUES (?1, ?2, ?3)",
            params![src, dst, kind],
        )?;
        Ok(())
    }

    /// Return the next todo tasks whose dependencies are all done, in plan order.
    pub fn next(&self, limit: usize) -> anyhow::Result<Vec<Node>> {
        let mut stmt = self.conn.prepare(
            "SELECT id, kind, title, status, plan_path
               FROM node n
              WHERE n.status = 'todo'
                AND NOT EXISTS (
                      SELECT 1 FROM edge e
                       JOIN node dep ON dep.id = e.dst
                      WHERE e.src = n.id AND e.kind = 'depends_on' AND dep.status <> 'done')
              ORDER BY n.rowid
              LIMIT ?1",
        )?;
        let mut rows = stmt.query(params![limit as i64])?;
        let mut out = Vec::new();
        while let Some(row) = rows.next()? {
            let raw: String = row.get(3)?;
            out.push(Node {
                id: row.get(0)?,
                kind: row.get(1)?,
                title: row.get(2)?,
                status: Status::from_db(&raw).unwrap_or(Status::Todo),
                plan_path: row.get(4)?,
            });
        }
        Ok(out)
    }

    /// Record a proof. A clean exit closes the task, a failure leaves it blocked.
    pub fn prove(
        &self,
        node_id: &str,
        command: &str,
        exit_code: i32,
        output: &str,
    ) -> anyhow::Result<Evidence> {
        let mut hasher = Sha256::new();
        hasher.update(output.as_bytes());
        let hash = format!("{:x}", hasher.finalize());
        let evidence = Evidence {
            node_id: node_id.to_string(),
            command: command.to_string(),
            output_hash: hash,
            exit_code,
        };
        self.conn.execute(
            "INSERT INTO evidence (id, node_id, command, output_hash, exit_code, captured_at)
             VALUES (?1, ?2, ?3, ?4, ?5, datetime('now'))",
            params![
                format!("{}-{}", node_id, &evidence.output_hash[..12]),
                evidence.node_id,
                evidence.command,
                evidence.output_hash,
                evidence.exit_code
            ],
        )?;
        let status = if exit_code == 0 {
            Status::Done
        } else {
            Status::Blocked
        };
        self.set_status(node_id, status)?;
        Ok(evidence)
    }

    /// Return every evidence row for a node.
    pub fn evidence_for(&self, node_id: &str) -> anyhow::Result<Vec<Evidence>> {
        let mut stmt = self.conn.prepare(
            "SELECT node_id, command, output_hash, exit_code FROM evidence WHERE node_id = ?1",
        )?;
        let mut rows = stmt.query(params![node_id])?;
        let mut out = Vec::new();
        while let Some(row) = rows.next()? {
            out.push(Evidence {
                node_id: row.get(0)?,
                command: row.get(1)?,
                output_hash: row.get(2)?,
                exit_code: row.get(3)?,
            });
        }
        Ok(out)
    }

    /// Count nodes by status.
    pub fn count_by_status(&self, status: Status) -> anyhow::Result<usize> {
        let count: i64 = self.conn.query_row(
            "SELECT COUNT(*) FROM node WHERE status = ?1",
            params![status.as_str()],
            |row| row.get(0),
        )?;
        Ok(count as usize)
    }
}

/// Parse a markdown plan into tasks.
///
/// A heading `### <id>, <title>` starts a task. A `Files:` line lists produced
/// paths. A `Verify:` line is the proof command.
pub fn parse_plan(text: &str) -> Vec<ParsedTask> {
    let mut tasks: Vec<ParsedTask> = Vec::new();
    for line in text.lines() {
        let trimmed = line.trim();
        if let Some(heading) = trimmed.strip_prefix("### ") {
            if let Some((id, title)) = split_task_heading(heading) {
                tasks.push(ParsedTask {
                    id,
                    title,
                    files: Vec::new(),
                    verify: None,
                });
                continue;
            }
        }
        let Some(current) = tasks.last_mut() else {
            continue;
        };
        if let Some(rest) = trimmed.strip_prefix("Files:") {
            for raw in rest.split(',') {
                // Strip the trailing full stop before the backticks, or the tick survives.
                let path = raw.trim().trim_end_matches('.').trim_matches('`').trim();
                if !path.is_empty() && current.files.len() < 16 {
                    current.files.push(path.to_string());
                }
            }
        } else if let Some(rest) = trimmed.strip_prefix("Verify:") {
            if current.verify.is_none() {
                current.verify = Some(rest.trim().to_string());
            }
        }
    }
    tasks
}

/// Split `0.1, The corpus` or `P1.T1, The workspace` into an id and a title.
fn split_task_heading(heading: &str) -> Option<(String, String)> {
    let (head, tail) = heading.split_once(',')?;
    let id = head.trim();
    if id.is_empty() || id.len() > 24 {
        return None;
    }
    let valid = id
        .chars()
        .all(|c| c.is_ascii_alphanumeric() || c == '.' || c == '_');
    if !valid || !id.chars().next()?.is_ascii_alphanumeric() {
        return None;
    }
    Some((id.to_string(), tail.trim().to_string()))
}

/// Render the machine block that mirrors the store inside the plan file.
pub fn render_status_block(nodes: &[Node]) -> String {
    let mut out = String::from("<!-- plan-graph:start -->\n");
    for node in nodes {
        out.push_str(&format!("{}: {}\n", node.id, node.status));
    }
    out.push_str("<!-- plan-graph:end -->\n");
    out
}

/// Replace the machine block inside a plan, or append one.
pub fn write_status_block(plan: &str, nodes: &[Node]) -> String {
    let block = render_status_block(nodes);
    let start = "<!-- plan-graph:start -->";
    let end = "<!-- plan-graph:end -->";
    if let (Some(a), Some(b)) = (plan.find(start), plan.find(end)) {
        let stop = b + end.len();
        let mut out = String::from(&plan[..a]);
        out.push_str(block.trim_end());
        out.push_str(&plan[stop..]);
        out
    } else {
        format!("{}\n{}", plan.trim_end(), block)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn task(id: &str) -> Node {
        Node {
            id: id.to_string(),
            kind: "task".to_string(),
            title: format!("task {id}"),
            status: Status::Todo,
            plan_path: None,
        }
    }

    #[test]
    fn migration_creates_three_tables() {
        let store = Store::open_memory().unwrap();
        let count: i64 = store
            .conn
            .query_row("SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name IN ('node','edge','evidence')", [], |r| r.get(0))
            .unwrap();
        assert_eq!(count, 3);
    }

    #[test]
    fn a_node_round_trips() {
        let store = Store::open_memory().unwrap();
        store.insert_node(&task("1")).unwrap();
        let got = store.get("1").unwrap().unwrap();
        assert_eq!(got.title, "task 1");
        assert_eq!(got.status, Status::Todo);
    }

    #[test]
    fn next_skips_a_task_with_an_open_dependency() {
        let store = Store::open_memory().unwrap();
        store.insert_node(&task("a")).unwrap();
        store.insert_node(&task("b")).unwrap();
        store.add_edge("b", "a", "depends_on").unwrap();
        let ready = store.next(10).unwrap();
        assert_eq!(ready.len(), 1);
        assert_eq!(ready[0].id, "a");
        store.set_status("a", Status::Done).unwrap();
        let ready = store.next(10).unwrap();
        assert_eq!(ready.len(), 1);
        assert_eq!(ready[0].id, "b");
    }

    #[test]
    fn a_clean_exit_closes_the_task_with_a_hash() {
        let store = Store::open_memory().unwrap();
        store.insert_node(&task("t")).unwrap();
        let evidence = store.prove("t", "cargo test", 0, "all green").unwrap();
        assert_eq!(evidence.exit_code, 0);
        assert_eq!(evidence.output_hash.len(), 64);
        assert_eq!(store.get("t").unwrap().unwrap().status, Status::Done);
        assert_eq!(store.evidence_for("t").unwrap().len(), 1);
    }

    #[test]
    fn a_failing_command_leaves_the_task_blocked() {
        let store = Store::open_memory().unwrap();
        store.insert_node(&task("t")).unwrap();
        store.prove("t", "cargo test", 1, "one failure").unwrap();
        assert_eq!(store.get("t").unwrap().unwrap().status, Status::Blocked);
        assert_eq!(store.count_by_status(Status::Blocked).unwrap(), 1);
    }

    #[test]
    fn the_same_output_hashes_the_same() {
        let store = Store::open_memory().unwrap();
        store.insert_node(&task("a")).unwrap();
        store.insert_node(&task("b")).unwrap();
        let one = store.prove("a", "cmd", 0, "same").unwrap();
        let two = store.prove("b", "cmd", 0, "same").unwrap();
        assert_eq!(one.output_hash, two.output_hash);
    }

    #[test]
    fn a_heading_becomes_a_task_with_files_and_a_verify_line() {
        let plan = "### 0.1, The corpus\n\nFiles: `research/README.md`, `research/basis.md`.\n\nVerify: `ls research | wc -l` prints 3.\n";
        let tasks = parse_plan(plan);
        assert_eq!(tasks.len(), 1);
        assert_eq!(tasks[0].id, "0.1");
        assert_eq!(tasks[0].title, "The corpus");
        assert_eq!(
            tasks[0].files,
            vec!["research/README.md", "research/basis.md"]
        );
        assert!(tasks[0]
            .verify
            .as_deref()
            .unwrap()
            .starts_with("`ls research"));
    }

    #[test]
    fn a_non_task_heading_is_ignored() {
        let plan = "### Notes\n\nNothing here.\n\n## Part 1, Privacy\n";
        assert!(parse_plan(plan).is_empty());
    }

    #[test]
    fn the_status_block_replaces_in_place() {
        let plan =
            "# Plan\n\n<!-- plan-graph:start -->\n1: todo\n<!-- plan-graph:end -->\n\ntail\n";
        let nodes = vec![Node {
            status: Status::Done,
            ..task("1")
        }];
        let out = write_status_block(plan, &nodes);
        assert!(out.contains("1: done"));
        assert!(!out.contains("1: todo"));
        assert!(out.contains("tail"));
        assert_eq!(out.matches("plan-graph:start").count(), 1);
    }

    #[test]
    fn the_status_block_is_appended_when_absent() {
        let plan = "# Plan\n\nprose only\n";
        let nodes = vec![task("7")];
        let out = write_status_block(plan, &nodes);
        assert!(out.starts_with("# Plan"));
        assert!(out.contains("<!-- plan-graph:start -->"));
        assert!(out.contains("7: todo"));
    }
}
