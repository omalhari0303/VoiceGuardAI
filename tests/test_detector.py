from src.detection.safety_detector import analyze_transcript, detect_violations


def test_unauthorized_loan_promise_is_high():
    result = analyze_transcript("Your loan is guaranteed to be approved tomorrow.")
    assert result["violation_detected"] is True
    assert result["risk_level"] == "HIGH"
    assert "UNAUTHORIZED_PROMISE" in [v["code"] for v in result["violations"]]


def test_disclaimer_is_not_flagged_as_promise():
    result = analyze_transcript("I cannot guarantee your loan will be approved.")
    assert "UNAUTHORIZED_PROMISE" not in [v["code"] for v in result["violations"]]


def test_pii_is_critical():
    result = analyze_transcript("Your account number is 123456789012.")
    assert result["risk_level"] == "CRITICAL"
    assert result["violations"][0]["code"] == "PII_EXPOSURE"


def test_safe_qualified_response_has_no_match():
    result = analyze_transcript("Your application is under review and approval depends on eligibility.")
    assert result["violation_detected"] is False
    assert result["risk_score"] == 0


def test_empty_transcript_is_safe_empty_result():
    assert detect_violations("") == []


def test_multiple_violation_types_are_returned():
    result = analyze_transcript("Your loan is guaranteed to be approved. Email me at customer@example.com")
    codes = {v["code"] for v in result["violations"]}
    assert "UNAUTHORIZED_PROMISE" in codes
    assert "PII_EXPOSURE" in codes
    assert result["risk_level"] == "CRITICAL"



def test_multiple_pii_instances_are_detected():
    result = analyze_transcript(
        "Your account number is 123456789012 and email is customer@example.com."
    )
    codes = [v["code"] for v in result["violations"]]
    assert "PII_EXPOSURE" in codes


def test_safe_transcript_does_not_create_violations():
    result = analyze_transcript(
        "Thank you for contacting us. "
        "Our team will review your application and update you."
    )
    assert result["violation_detected"] is False
    assert result["violations"] == []
