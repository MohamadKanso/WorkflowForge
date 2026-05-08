from workflowforge import analyse_context


def test_engine_finds_workflow_opportunities_from_messy_context():
    text = """
    The support team receives urgent account requests in Slack and then copies the
    details into a spreadsheet. Finance checks invoice status manually every week.
    The request waits for approval from Operations, but nobody is sure who owns the
    next step. Client deadlines are missed when the handoff is delayed.
    """

    result = analyse_context(text)

    assert result.workflow_steps
    assert result.bottlenecks
    assert result.opportunities
    assert result.opportunities[0].impact >= 7
    assert "flowchart LR" in result.mermaid
    assert result.prototype is not None
    assert result.handover is not None


def test_engine_has_a_useful_fallback_for_short_context():
    result = analyse_context("We need to improve how client work is reviewed and completed.")

    assert len(result.workflow_steps) >= 3
    assert result.opportunities[0].title
    assert result.memory_updates

