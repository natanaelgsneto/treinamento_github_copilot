"""Regras de validação compartilhadas pelo domínio e pela apresentação."""

import re
from datetime import date, timedelta
from decimal import Decimal
from typing import Optional

from app.domain.exceptions.funcionario_exceptions import DadosInvalidosException


def validar_nome_completo(nome: str) -> str:
    if not nome or not isinstance(nome, str):
        raise DadosInvalidosException(
            "nome_completo",
            str(nome),
            "Nome completo deve ser uma string não vazia",
        )

    nome_limpo = " ".join(nome.split())
    if len(nome_limpo) < 5:
        raise DadosInvalidosException(
            "nome_completo",
            nome,
            "Nome completo deve ter pelo menos 5 caracteres",
        )

    if not re.fullmatch(r"[a-zA-ZÀ-ÿ\s\-']+", nome_limpo):
        raise DadosInvalidosException(
            "nome_completo",
            nome,
            "Nome deve conter apenas letras, espaços, hífens e apostrofes",
        )

    palavras = nome_limpo.split()
    if len(palavras) < 2:
        raise DadosInvalidosException(
            "nome_completo",
            nome,
            "Nome completo deve ter pelo menos 2 palavras",
        )

    if any(len(palavra) < 2 for palavra in palavras):
        raise DadosInvalidosException(
            "nome_completo",
            nome,
            "Cada palavra do nome deve ter pelo menos 2 caracteres",
        )

    return nome_limpo


def validar_data_admissao(data_admissao: date) -> date:
    if not isinstance(data_admissao, date):
        raise DadosInvalidosException(
            "data_admissao",
            str(data_admissao),
            "Data de admissão deve ser um objeto date válido",
        )

    hoje = date.today()
    if data_admissao > hoje:
        raise DadosInvalidosException(
            "data_admissao",
            data_admissao.isoformat(),
            "Data de admissão não pode ser futura",
        )

    data_minima = hoje - timedelta(days=50 * 365)
    if data_admissao < data_minima:
        raise DadosInvalidosException(
            "data_admissao",
            data_admissao.isoformat(),
            "Data de admissão não pode ser anterior a 50 anos",
        )

    return data_admissao


def normalizar_departamento(departamento: Optional[str]) -> Optional[str]:
    if not departamento:
        return departamento

    departamento_normalizado = " ".join(departamento.strip().split()).title()
    if len(departamento_normalizado) < 2:
        raise DadosInvalidosException(
            "departamento",
            departamento_normalizado,
            "Departamento deve ter pelo menos 2 caracteres",
        )

    return departamento_normalizado


def validar_salario(salario: Optional[Decimal]) -> Optional[Decimal]:
    if salario is not None and salario < 0:
        raise DadosInvalidosException(
            "salario",
            str(salario),
            "Salário não pode ser negativo e deve ser maior que zero",
        )
    if salario == 0:
        raise DadosInvalidosException(
            "salario",
            str(salario),
            "Salário deve ser maior que zero",
        )

    return salario
