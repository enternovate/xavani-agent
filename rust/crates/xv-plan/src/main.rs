//! The `xv-plan` command line.

use std::path::PathBuf;
use std::process::Command;

use anyhow::{anyhow, Result};
use xv_plan::{parse_plan, render_status_block, write_status_block, Node, Status, Store};

fn main() -> Result<()> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let command = args.first().map(String::as_str).unwrap_or("help");
    match command {
        "import" => import(args.get(1)),
        "next" => next(args.get(1)),
        "prove" => prove(&args[1..]),
        "status" => status(args.get(1)),
        "graph" => graph(args.get(1)),
        _ => {
            println!("xv-plan <import|next|prove|status|graph> [args]");
            Ok(())
        }
    }
}

fn db_path() -> PathBuf {
    PathBuf::from(".xv-plan.db")
}

fn import(path: Option<&String>) -> Result<()> {
    let path = path.ok_or_else(|| anyhow!("import needs a plan path"))?;
    let text = std::fs::read_to_string(path)?;
    let tasks = parse_plan(&text);
    let store = Store::open(&db_path())?;
    let mut nodes = Vec::new();
    for task in &tasks {
        let node = Node {
            id: task.id.clone(),
            kind: "task".to_string(),
            title: task.title.clone(),
            status: Status::Todo,
            plan_path: Some(path.clone()),
        };
        store.insert_node(&node).ok();
        nodes.push(node);
    }
    let current = std::fs::read_to_string(path)?;
    let mirrored = write_status_block(&current, &nodes);
    std::fs::write(path, mirrored)?;
    println!("imported {} tasks from {}", tasks.len(), path);
    Ok(())
}

fn next(limit: Option<&String>) -> Result<()> {
    let limit: usize = limit.map(|v| v.parse().unwrap_or(5)).unwrap_or(5);
    let store = Store::open(&db_path())?;
    for node in store.next(limit)? {
        println!("{}\t{}\t{}", node.id, node.status, node.title);
    }
    Ok(())
}

fn prove(args: &[String]) -> Result<()> {
    let id = args
        .first()
        .ok_or_else(|| anyhow!("prove needs a task id"))?;
    let rest: Vec<&String> = args[1..].iter().filter(|a| *a != "--").collect();
    if rest.is_empty() {
        return Err(anyhow!("prove needs a command after --"));
    }
    let program = rest[0].as_str();
    let output = Command::new(program)
        .args(rest[1..].iter().map(|s| s.as_str()))
        .output()?;
    let code = output.status.code().unwrap_or(1);
    let blob = format!(
        "{}{}",
        String::from_utf8_lossy(&output.stdout),
        String::from_utf8_lossy(&output.stderr)
    );
    let store = Store::open(&db_path())?;
    let evidence = store.prove(
        id,
        &rest
            .iter()
            .map(|s| s.as_str())
            .collect::<Vec<_>>()
            .join(" "),
        code,
        &blob,
    )?;
    println!(
        "{} exit={} hash={}",
        id,
        evidence.exit_code,
        &evidence.output_hash[..12]
    );
    Ok(())
}

fn status(path: Option<&String>) -> Result<()> {
    let store = Store::open(&db_path())?;
    println!("done={}", store.count_by_status(Status::Done)?);
    println!("todo={}", store.count_by_status(Status::Todo)?);
    println!("blocked={}", store.count_by_status(Status::Blocked)?);
    if let Some(path) = path {
        // Write the machine block back into the plan so the file and the store agree.
        let tasks = store.next(100)?;
        let mirrored = write_status_block(&std::fs::read_to_string(path)?, &tasks);
        std::fs::write(path, mirrored)?;
        println!("mirrored {} nodes into {}", tasks.len(), path);
    }
    Ok(())
}

fn graph(path: Option<&String>) -> Result<()> {
    let store = Store::open(&db_path())?;
    let nodes = store.next(100)?;
    let text = match path {
        Some(path) => write_status_block(&std::fs::read_to_string(path)?, &nodes),
        None => render_status_block(&nodes),
    };
    println!("{text}");
    Ok(())
}
