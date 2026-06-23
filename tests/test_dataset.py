from src.dataset import load_dataset
from src.models import Category


def test_dataset_size():
    assert len(load_dataset()) == 18


def test_five_categories_present():
    cats = {e.gold_category for e in load_dataset()}
    assert cats == set(Category)


def test_ids_unique():
    ids = [e.id for e in load_dataset()]
    assert len(ids) == len(set(ids))


def test_meeting_label_consistency():
    meeting_cats = {Category.CLEAR_INVITE, Category.MISSING_TIME, Category.MISSING_DATE}
    for e in load_dataset():
        expected = e.gold_category in meeting_cats
        assert e.gold_is_meeting is expected, e.id
