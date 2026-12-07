//! The port must match the Python reference byte for byte over 200 cases.

use serde::Deserialize;

#[derive(Deserialize)]
struct Case {
    input: String,
    expected: String,
}

fn corpus() -> Vec<Case> {
    let raw = include_str!("fixtures/golden.json");
    serde_json::from_str(raw).expect("golden corpus parses")
}

#[test]
fn the_port_matches_the_reference_over_200_cases() {
    let cases = corpus();
    assert_eq!(cases.len(), 200, "the corpus holds 200 cases");

    let mut failures: Vec<String> = Vec::new();
    for (index, case) in cases.iter().enumerate() {
        let (got, _findings) = xv_voice::apply(&case.input);
        if got != case.expected {
            failures.push(format!(
                "case {index}\n  in       {:?}\n  expected {:?}\n  got      {:?}",
                case.input, case.expected, got
            ));
        }
    }
    assert!(
        failures.is_empty(),
        "{} of 200 cases differ:\n{}",
        failures.len(),
        failures
            .iter()
            .take(6)
            .cloned()
            .collect::<Vec<_>>()
            .join("\n")
    );
}

#[test]
fn no_number_or_path_is_lost_by_a_repair() {
    for case in corpus() {
        let (got, _) = xv_voice::apply(&case.input);
        let lost = xv_voice::verify_invariants(&case.input, &got);
        assert!(lost.is_empty(), "case {:?} lost {:?}", case.input, lost);
    }
}

#[test]
fn a_clean_document_has_no_hard_findings() {
    let (_, findings) = xv_voice::apply("The build is green. The tests pass.");
    assert!(findings.is_empty(), "{findings:?}");
}

#[test]
fn rhythm_reports_a_zero_spread_for_one_sentence() {
    let metrics = xv_voice::rhythm("The build is green.");
    assert_eq!(metrics.sentences, 1);
    assert_eq!(metrics.stdev, 0.0);
}

#[test]
fn a_table_row_is_not_a_long_sentence() {
    let row = "| a | b | this table row carries many words and it must not be scored as a sentence at all |";
    let (_, findings) = xv_voice::apply(row);
    assert!(
        !findings.iter().any(|f| f.code == "VOICE_LONG_SENTENCE"),
        "{findings:?}"
    );
}
