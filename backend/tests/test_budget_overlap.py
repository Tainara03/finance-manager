import pytest
from pydantic import ValidationError
from app.api.budgets import Config


def test_shared_categories():
    destination = dict(name='Mesada', kind='despesa', category='Mesada', value=5)
    config = Config(destinations={'household': [destination, {**destination, 'name': 'Outra mesada'}]})
    assert len(config.destinations['household']) == 2


def test_percent_limit():
    destination = dict(name='Meta', kind='despesa', value=60)
    with pytest.raises(ValidationError):
        Config(destinations={'household': [destination, destination]})
