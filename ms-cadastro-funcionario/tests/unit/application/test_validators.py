from datetime import date, timedelta
from decimal import Decimal

import pytest

from app.application.exceptions import ValidationException
from app.application.validators import (
    CPFValidator,
    DataValidator,
    EmailValidator,
    SalarioValidator,
    StringValidator,
    TelefoneValidator,
)


@pytest.mark.parametrize(
    ("cpf", "expected"),
    [
        ("529.982.247-25", True),
        ("52998224725", True),
        ("111.111.111-11", False),
        ("123.456.789-00", False),
        ("1234567890", False),
        ("", False),
    ],
)
def test_cpf_validator_returns_expected_result(cpf, expected):
    assert CPFValidator.validate(cpf) is expected


def test_cpf_validator_raises_with_field_context():
    with pytest.raises(ValidationException) as error:
        CPFValidator.validate_and_raise("12345678900", field_name="documento")

    assert error.value.details["field"] == "documento"
    assert error.value.details["value"] == "12345678900"


@pytest.mark.parametrize(
    ("email", "expected"),
    [
        ("ana.silva+teste@empresa.com.br", True),
        ("a@b.co", True),
        ("sem-arroba.example.com", False),
        ("ana@empresa", False),
        ("", False),
    ],
)
def test_email_validator_returns_expected_result(email, expected):
    assert EmailValidator.validate(email) is expected


def test_email_validator_raises_with_custom_field():
    with pytest.raises(ValidationException) as error:
        EmailValidator.validate_and_raise("invalido", field_name="email_contato")

    assert error.value.details["field"] == "email_contato"
    assert error.value.details["value"] == "invalido"


@pytest.mark.parametrize(
    ("telefone", "expected"),
    [
        ("(11) 99999-9999", True),
        ("11 9999-9999", True),
        ("", True),
        ("1234", False),
        ("(11) 12345-6789", False),
    ],
)
def test_telefone_validator_returns_expected_result(telefone, expected):
    assert TelefoneValidator.validate(telefone) is expected


def test_telefone_validator_allows_missing_optional_value():
    TelefoneValidator.validate_and_raise(None)


def test_telefone_validator_raises_for_invalid_value():
    with pytest.raises(ValidationException) as error:
        TelefoneValidator.validate_and_raise("1234", field_name="telefone_comercial")

    assert error.value.details["field"] == "telefone_comercial"


def test_birth_date_validator_accepts_optional_and_recent_past_dates():
    assert DataValidator.validate_birth_date(None) is True
    assert DataValidator.validate_birth_date(date.today() - timedelta(days=1)) is True


def test_birth_date_validator_rejects_today_and_dates_over_120_years_old():
    today = date.today()
    too_old = today.replace(year=today.year - 121)

    assert DataValidator.validate_birth_date(today) is False
    assert DataValidator.validate_birth_date(too_old) is False


def test_admission_date_validator_accepts_optional_and_date_within_one_year():
    today = date.today()
    assert DataValidator.validate_admission_date(None) is True
    assert DataValidator.validate_admission_date(today) is True
    assert DataValidator.validate_admission_date(today + timedelta(days=300)) is True


def test_admission_date_validator_rejects_date_more_than_one_year_ahead():
    future_date = date.today().replace(year=date.today().year + 2)

    assert DataValidator.validate_admission_date(future_date) is False


def test_birth_date_raise_includes_custom_field_and_value():
    today = date.today()
    with pytest.raises(ValidationException) as error:
        DataValidator.validate_and_raise_birth_date(today, field_name="nascimento")

    assert error.value.details["field"] == "nascimento"
    assert error.value.details["value"] == str(today)


def test_admission_date_raise_includes_custom_field_and_value():
    today = date.today()
    future_date = today.replace(year=today.year + 2)

    with pytest.raises(ValidationException) as error:
        DataValidator.validate_and_raise_admission_date(
            future_date, field_name="admissao"
        )

    assert error.value.details["field"] == "admissao"
    assert error.value.details["value"] == str(future_date)


@pytest.mark.parametrize(
    ("salary", "expected"),
    [
        (None, True),
        (Decimal("1.00"), True),
        (Decimal("1000000.00"), True),
        (Decimal("0"), False),
        (Decimal("-1.00"), False),
        (Decimal("1.001"), False),
        (Decimal("1000000.01"), False),
    ],
)
def test_salary_validator_returns_expected_result(salary, expected):
    assert SalarioValidator.validate(salary) is expected


def test_salary_validator_raises_with_custom_field():
    with pytest.raises(ValidationException) as error:
        SalarioValidator.validate_and_raise(Decimal("-1.00"), field_name="remuneracao")

    assert error.value.details["field"] == "remuneracao"
    assert error.value.details["value"] == "-1.00"


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("Ana", True),
        ("  João  ", True),
        ("", False),
        ("A", False),
        ("12345", False),
        ("x" * 101, False),
    ],
)
def test_string_validator_checks_name_content_and_length(name, expected):
    assert StringValidator.validate_name(name) is expected


def test_string_validator_supports_custom_length_bounds():
    assert StringValidator.validate_name("AB", min_length=2, max_length=2) is True
    assert StringValidator.validate_name("ABC", min_length=2, max_length=2) is False


def test_string_validator_raises_with_custom_field_and_bounds():
    with pytest.raises(ValidationException) as error:
        StringValidator.validate_and_raise_name(
            "A", field_name="nome", min_length=2, max_length=40
        )

    assert error.value.details["field"] == "nome"
    assert error.value.details["value"] == "A"
