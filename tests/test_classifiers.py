from src import fusion, llm, rules
from src.dataset import load_dataset

EMAILS = {e.id: e for e in load_dataset()}


def test_llm_matches_gold_on_every_email():
    for e in EMAILS.values():
        assert llm.classify(e).is_meeting == bool(e.gold_is_meeting), e.id


def test_rules_fooled_by_shipping_trap_llm_not():
    assert rules.classify(EMAILS["e13"]).is_meeting is True   # date+time -> false positive
    assert llm.classify(EMAILS["e13"]).is_meeting is False


def test_rules_fooled_by_promo_and_webinar():
    for tid in ("e16", "e18"):
        assert rules.classify(EMAILS[tid]).is_meeting is True
        assert llm.classify(EMAILS[tid]).is_meeting is False


def test_rules_misses_keywordless_invite():
    assert rules.classify(EMAILS["e10"]).is_meeting is False
    assert llm.classify(EMAILS["e10"]).is_meeting is True


def test_llm_handles_hebrew_construct_form_sadnat():
    # 'סדנת' (construct of 'סדנה') must still be detected as a meeting.
    assert llm.classify(EMAILS["e04"]).is_meeting is True


def test_llm_does_not_read_shabbat_inside_lashevet():
    x = llm.classify(EMAILS["e09"])  # 'לשבת' contains 'שבת' but is not Saturday
    assert x.is_meeting is True
    assert x.has_date is False


def test_llm_resolves_clear_invite_datetime_with_duration():
    x = llm.classify(EMAILS["e01"])
    assert x.has_date and x.has_time
    assert x.start_iso == "2026-06-24T14:00:00+03:00"
    assert x.end_iso == "2026-06-24T14:45:00+03:00"  # "45 minutes"


def test_llm_resolves_relative_tomorrow():
    x = llm.classify(EMAILS["e05"])  # ref date 2026-06-23 -> tomorrow = 06-24
    assert x.start_iso == "2026-06-24T13:00:00+03:00"


def test_llm_boundary_flags():
    assert llm.classify(EMAILS["e06"]).has_date is True
    assert llm.classify(EMAILS["e06"]).has_time is False
    assert llm.classify(EMAILS["e09"]).has_date is False


def test_fusion_confidence_high_when_agree():
    assert fusion.classify(EMAILS["e02"]).confidence >= 0.9


def test_fusion_confidence_lower_when_disagree():
    # rules=True, llm=False on the shipping trap -> disagreement
    assert fusion.classify(EMAILS["e13"]).confidence < 0.9


def test_strategies_registry():
    assert set(fusion.STRATEGIES) == {"rules", "llm", "hybrid"}
