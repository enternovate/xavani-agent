//! The voice filter. A Rust port of `skills/writing/voice/scripts/voice_filter.py`.
//!
//! The Python module is the reference. This port must produce the same bytes for
//! the same input, and the golden test enforces that over 200 cases.
//!
//! One rule needs a manual pass: the Python en dash rule uses a lookbehind and a
//! lookahead, which the Rust regex crate does not support. The port walks the
//! characters instead.

use regex::Regex;
use serde::{Deserialize, Serialize};
use std::sync::OnceLock;

/// One finding. The code and the severity match the Python module.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Finding {
    /// The finding code, such as `VOICE_DASH`.
    pub code: String,
    /// The one based line number.
    pub line: usize,
    /// The message shown to a reader.
    pub message: String,
    /// error or warn.
    pub severity: String,
}

fn re(pattern: &str) -> Regex {
    Regex::new(pattern).expect("pattern compiles")
}

fn cached(slot: &'static OnceLock<Regex>, pattern: &'static str) -> &'static Regex {
    slot.get_or_init(|| re(pattern))
}

static CHATBOT_PREFIX: OnceLock<Regex> = OnceLock::new();
static CHATBOT_TAIL: OnceLock<Regex> = OnceLock::new();
static EM_DASH: OnceLock<Regex> = OnceLock::new();
static SEMICOLON: OnceLock<Regex> = OnceLock::new();
static CONTRACTIONS: OnceLock<Regex> = OnceLock::new();
static NEGATIVE_PARALLEL: OnceLock<Regex> = OnceLock::new();
static DOUBLE_SPACE: OnceLock<Regex> = OnceLock::new();
static TABS_BEFORE_NEWLINE: OnceLock<Regex> = OnceLock::new();
static MANY_NEWLINES: OnceLock<Regex> = OnceLock::new();
static FENCED: OnceLock<Regex> = OnceLock::new();
static INLINE_CODE: OnceLock<Regex> = OnceLock::new();
static URL: OnceLock<Regex> = OnceLock::new();

const AI_WORDS: &[&str] = &[
    "delve",
    "landscape",
    "tapestry",
    "testament",
    "underscore",
    "seamless",
    "leverage",
    "pivotal",
    "meticulous",
    "realm",
    "navigate",
    "holistic",
    "myriad",
    "vibrant",
    "foster",
    "showcase",
    "interplay",
    "intricate",
    "crucial",
    "comprehensive",
    "paradigm",
    "synergy",
    "elevate",
];

const DEEP_SAYINGS: &[&str] = &[
    "at its core",
    "what really matters",
    "the real question is",
    "in reality",
    "the heart of the matter",
    "the deeper issue",
    "it's worth noting",
    "it is worth noting",
    "let's dive",
    "let us dive",
    "here's what you need to know",
    "here is what you need to know",
    "let that sink in",
    "the thing is",
    "here's the thing",
];

/// Mask code, inline code and URLs so a repair cannot touch them.
fn protect(text: &str) -> (String, Vec<String>) {
    let mut spans: Vec<String> = Vec::new();
    let mut masked = text.to_string();
    for pattern in [
        cached(&FENCED, r"```[\s\S]*?```"),
        cached(&INLINE_CODE, r"`[^`\n]+`"),
        cached(&URL, r#"https?://[^\s)\]>"']+"#),
    ] {
        let mut next = String::with_capacity(masked.len());
        let mut last = 0;
        for found in pattern.find_iter(&masked) {
            next.push_str(&masked[last..found.start()]);
            next.push('\u{0}');
            next.push_str(&spans.len().to_string());
            next.push('\u{0}');
            spans.push(found.as_str().to_string());
            last = found.end();
        }
        next.push_str(&masked[last..]);
        masked = next;
    }
    (masked, spans)
}

/// Put the masked spans back.
fn restore(text: &str, spans: &[String]) -> String {
    let mut out = text.to_string();
    for (index, span) in spans.iter().enumerate() {
        out = out.replace(&format!("\u{0}{index}\u{0}"), span);
    }
    out
}

/// Replace an en dash that sits between two digits with the word "to".
fn replace_digit_ranges(text: &str) -> String {
    let chars: Vec<char> = text.chars().collect();
    let mut out = String::with_capacity(text.len());
    for (index, ch) in chars.iter().enumerate() {
        if *ch == '\u{2013}' {
            let before = index.checked_sub(1).and_then(|i| chars.get(i));
            let after = chars.get(index + 1);
            let numeric = before.map(|c| c.is_ascii_digit()).unwrap_or(false)
                && after.map(|c| c.is_ascii_digit()).unwrap_or(false);
            if numeric {
                out.push_str(" to ");
                continue;
            }
        }
        out.push(*ch);
    }
    out
}

/// Map a curly quote or a curly apostrophe to its plain form.
fn straighten(text: &str) -> String {
    text.chars()
        .map(|ch| match ch {
            '\u{201c}' | '\u{201d}' => '"',
            '\u{2018}' | '\u{2019}' => '\'',
            other => other,
        })
        .collect()
}

fn is_emoji(ch: char) -> bool {
    matches!(ch, '\u{1f300}'..='\u{1faff}' | '\u{2600}'..='\u{27bf}' | '\u{2b00}'..='\u{2bff}')
}

fn strip_emoji_and_zero_width(text: &str) -> String {
    text.chars()
        .filter(|ch| !is_emoji(*ch) && !matches!(*ch, '\u{200b}'..='\u{200d}' | '\u{feff}'))
        .collect()
}

/// Return the sentences in one line, split on a terminator and a space.
fn sentences(line: &str) -> Vec<String> {
    let bytes: Vec<char> = line.chars().collect();
    let mut out: Vec<String> = Vec::new();
    let mut current = String::new();
    for (index, ch) in bytes.iter().enumerate() {
        current.push(*ch);
        let terminator = matches!(*ch, '.' | '!' | '?');
        let next_space = bytes
            .get(index + 1)
            .map(|c| c.is_whitespace())
            .unwrap_or(false);
        if terminator && next_space {
            let trimmed = current.trim();
            if !trimmed.is_empty() {
                out.push(trimmed.to_string());
            }
            current.clear();
        }
    }
    let tail = current.trim();
    if !tail.is_empty() {
        out.push(tail.to_string());
    }
    out
}

/// Return every finding. No change to the text.
pub fn lint(text: &str) -> Vec<Finding> {
    let mut findings = Vec::new();
    let (masked, _spans) = protect(text);
    for (index, line) in masked.lines().enumerate() {
        let number = index + 1;
        let lowered = line.to_lowercase();
        if cached(&CHATBOT_PREFIX, r"(?i)^(?:Certainly!|Absolutely!|Of course!|Sure thing!|Great question!)")
            .is_match(line)
            || cached(&CHATBOT_TAIL, r"(?i)(?:Let me know if[^.!?\n]*[.!?]|Hope this helps[.!]*|Feel free to [^.!?\n]*[.!?])$")
                .is_match(line)
        {
            findings.push(Finding { code: "VOICE_CHATBOT".into(), line: number,
                message: "Remove the chat wrapper.".into(), severity: "error".into() });
        }
        if cached(&EM_DASH, r"\s*\u{2014}\s*").is_match(line) || line.contains('\u{2013}') {
            findings.push(Finding {
                code: "VOICE_DASH".into(),
                line: number,
                message: "No em dash or en dash in prose.".into(),
                severity: "error".into(),
            });
        }
        if cached(&SEMICOLON, ";").is_match(line) {
            findings.push(Finding {
                code: "VOICE_SEMICOLON".into(),
                line: number,
                message: "Use a full stop, not a semicolon.".into(),
                severity: "error".into(),
            });
        }
        if cached(
            &CONTRACTIONS,
            r"\b(?:it|that|here|what|he|she|there|who|where|how)'s\b|\b\w+'(?:t|re|ve|ll|d|m)\b",
        )
        .is_match(line)
        {
            findings.push(Finding {
                code: "VOICE_CONTRACTION".into(),
                line: number,
                message: "Write the full form.".into(),
                severity: "warn".into(),
            });
        }
        if cached(
            &NEGATIVE_PARALLEL,
            r"(?i)\b(?:not only|not just|not merely)\b[^.]{0,120}?\bbut\b",
        )
        .is_match(line)
        {
            findings.push(Finding {
                code: "VOICE_NEGATIVE_PARALLEL".into(),
                line: number,
                message: "State the point, not a contrast.".into(),
                severity: "error".into(),
            });
        }
        for word in AI_WORDS {
            if re_word(word).is_match(&lowered) {
                findings.push(Finding {
                    code: "VOICE_AI_WORD".into(),
                    line: number,
                    message: format!("Replace the stock word: {word}."),
                    severity: "error".into(),
                });
            }
        }
        for saying in DEEP_SAYINGS {
            if lowered.contains(saying) {
                findings.push(Finding {
                    code: "VOICE_DEEP_SAYING".into(),
                    line: number,
                    message: format!("Cut the saying: {saying}."),
                    severity: "error".into(),
                });
            }
        }
        // A markdown table row is not a prose sentence. Its length is structural.
        if !line.trim_start().starts_with('|') {
            for sentence in sentences(line) {
                let words = sentence.split_whitespace().count();
                if words > 20 {
                    findings.push(Finding {
                        code: "VOICE_LONG_SENTENCE".into(),
                        line: number,
                        message: format!("{words} words in one sentence."),
                        severity: "error".into(),
                    });
                }
            }
        }
    }
    findings
}

fn re_word(word: &str) -> Regex {
    Regex::new(&format!(r"\b{}\b", regex::escape(word))).expect("word pattern")
}

/// Apply the safe repairs and return the text with its findings.
pub fn apply(text: &str) -> (String, Vec<Finding>) {
    let findings = lint(text);
    let (masked, spans) = protect(text);

    let mut cleaned = cached(
        &CHATBOT_PREFIX,
        r"(?i)^(?:Certainly!|Absolutely!|Of course!|Sure thing!|Great question!)",
    )
    .replace_all(&masked, "")
    .to_string();
    cleaned = cached(
        &CHATBOT_TAIL,
        r"(?i)(?:Let me know if[^.!?\n]*[.!?]|Hope this helps[.!]*|Feel free to [^.!?\n]*[.!?])$",
    )
    .replace_all(&cleaned, "")
    .to_string();
    cleaned = replace_digit_ranges(&cleaned);
    cleaned = cached(&EM_DASH, r"\s*\u{2014}\s*")
        .replace_all(&cleaned, ", ")
        .to_string();
    cleaned = straighten(&cleaned);
    cleaned = strip_emoji_and_zero_width(&cleaned);
    cleaned = cached(&DOUBLE_SPACE, r"[ \t]{2,}")
        .replace_all(&cleaned, " ")
        .to_string();
    cleaned = cached(&TABS_BEFORE_NEWLINE, r"[ \t]+\n")
        .replace_all(&cleaned, "\n")
        .to_string();
    cleaned = cached(&MANY_NEWLINES, r"\n{3,}")
        .replace_all(&cleaned, "\n\n")
        .to_string();
    cleaned = cleaned.trim().to_string();

    (restore(&cleaned, &spans), findings)
}

/// The rhythm of a document.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Rhythm {
    /// The number of prose sentences.
    pub sentences: usize,
    /// The mean length in words.
    pub mean: f64,
    /// The standard deviation in words.
    pub stdev: f64,
    /// The shortest sentence in words.
    pub shortest: usize,
}

/// Measure the sentence length spread.
pub fn rhythm(text: &str) -> Rhythm {
    let (masked, _spans) = protect(text);
    let mut lengths: Vec<usize> = Vec::new();
    for line in masked.lines() {
        let trimmed = line.trim_start();
        if trimmed.starts_with('|') || trimmed.starts_with('#') || trimmed.starts_with('-') {
            continue;
        }
        for sentence in sentences(line) {
            let words = sentence.split_whitespace().count();
            if words > 0 {
                lengths.push(words);
            }
        }
    }
    let count = lengths.len();
    if count == 0 {
        return Rhythm {
            sentences: 0,
            mean: 0.0,
            stdev: 0.0,
            shortest: 0,
        };
    }
    let total: usize = lengths.iter().sum();
    let mean = total as f64 / count as f64;
    let variance = lengths
        .iter()
        .map(|n| {
            let diff = *n as f64 - mean;
            diff * diff
        })
        .sum::<f64>()
        / count as f64;
    Rhythm {
        sentences: count,
        mean,
        stdev: variance.sqrt(),
        shortest: *lengths.iter().min().unwrap_or(&0),
    }
}

/// Confirm that no number, path or URL was lost by a repair.
pub fn verify_invariants(before: &str, after: &str) -> Vec<String> {
    let mut problems = Vec::new();
    for token in number_tokens(before) {
        if !after.contains(&token) {
            problems.push(format!("number lost: {token}"));
        }
    }
    for token in path_tokens(before) {
        if !after.contains(&token) {
            problems.push(format!("path lost: {token}"));
        }
    }
    for found in cached(&URL, r#"https?://[^\s)\]>"']+"#).find_iter(before) {
        if !after.contains(found.as_str()) {
            problems.push(format!("url lost: {}", found.as_str()));
        }
    }
    problems
}

fn number_tokens(text: &str) -> Vec<String> {
    Regex::new(r"\d+(?:\.\d+)?")
        .expect("number")
        .find_iter(text)
        .map(|m| m.as_str().to_string())
        .collect()
}

fn path_tokens(text: &str) -> Vec<String> {
    Regex::new(r"\b[\w.-]+/[\w./-]+\b")
        .expect("path")
        .find_iter(text)
        .map(|m| m.as_str().to_string())
        .collect()
}
