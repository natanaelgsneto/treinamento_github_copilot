"""
Validadores customizados para os schemas Pydantic.

Este módulo contém validadores específicos para campos que requerem
validações customizadas além das fornecidas pelo Pydantic.
"""

from datetime import date
from decimal import Decimal
from typing import Optional
from email_validator import validate_email, EmailNotValidError

from app.domain.entities.value_objects import Cargo, Email, Telefone
from app.domain.exceptions.funcionario_exceptions import DadosInvalidosException
from app.domain.validation import (
    normalizar_departamento as normalizar_departamento_dominio,
    validar_data_admissao as validar_data_admissao_dominio,
    validar_nome_completo as validar_nome_completo_dominio,
    validar_salario as validar_salario_dominio,
)


class CustomValidators:
    """
    Classe com validadores customizados para campos específicos.
    
    Todos os métodos são estáticos para facilitar uso em validators do Pydantic.
    """
    
    @staticmethod
    def validar_nome_completo(nome: str) -> str:
        """
        Valida e normaliza nome completo.
        
        Aplica as regras do domínio e capitaliza o nome para apresentação.
        
        Args:
            nome: Nome a ser validado
            
        Returns:
            Nome validado e normalizado
            
        Raises:
            ValueError: Se o nome não atender aos critérios
        """
        try:
            nome_normalizado = validar_nome_completo_dominio(nome)
        except DadosInvalidosException as exc:
            raise ValueError(exc.message) from exc
        
        # Capitaliza adequadamente (primeira letra de cada palavra maiúscula)
        nome_formatted = nome_normalizado.title()
        
        # Trata casos especiais de preposições e artigos
        preposicoes = ['de', 'da', 'do', 'das', 'dos', 'e']
        palavras_formatadas = []
        
        for palavra in nome_formatted.split():
            if palavra.lower() in preposicoes and len(palavras_formatadas) > 0:
                palavras_formatadas.append(palavra.lower())
            else:
                palavras_formatadas.append(palavra)
        
        return ' '.join(palavras_formatadas)
    
    @staticmethod
    def validar_telefone_brasileiro(telefone: Optional[str]) -> Optional[str]:
        """
        Valida e normaliza telefone brasileiro.
        
        Formatos aceitos:
        - (11) 99999-9999
        - (11) 9999-9999
        - 11 99999-9999
        - 1199999999
        - 11999999999
        
        Args:
            telefone: Telefone a ser validado
            
        Returns:
            Telefone normalizado no formato (XX) XXXXX-XXXX ou (XX) XXXX-XXXX
            
        Raises:
            ValueError: Se o telefone não for válido
        """
        if not telefone:
            return None
        
        try:
            return Telefone(telefone).value
        except DadosInvalidosException as exc:
            raise ValueError(exc.message) from exc

    @staticmethod
    def normalizar_email(email: str) -> str:
        """Valida e normaliza o email pelo value object do domínio."""
        try:
            return Email(email).value
        except DadosInvalidosException as exc:
            raise ValueError(exc.message) from exc
    
    @staticmethod
    def validar_email_corporativo(email: str) -> str:
        """
        Valida email usando email-validator e aplica regras específicas.
        
        Args:
            email: Email a ser validado
            
        Returns:
            Email normalizado (lowercase)
            
        Raises:
            ValueError: Se o email não for válido
        """
        if not email or not isinstance(email, str):
            raise ValueError("Email é obrigatório")
        
        try:
            # Usa a biblioteca email-validator para validação completa
            validation_result = validate_email(email)
            email_normalizado = validation_result.email
            
            # Converte para minúsculo
            email_normalizado = email_normalizado.lower()
            
            # Validações adicionais específicas da empresa se necessário
            # Por exemplo, domínios não permitidos, etc.
            dominios_bloqueados = [
                'tempmail.com',
                '10minutemail.com',
                'guerrillamail.com'
            ]
            
            dominio = email_normalizado.split('@')[1]
            if dominio in dominios_bloqueados:
                raise ValueError(f"Domínio {dominio} não é permitido")
            
            return email_normalizado
            
        except EmailNotValidError as e:
            raise ValueError(f"Email inválido: {str(e)}")
    
    @staticmethod
    def normalizar_cargo(cargo: str) -> str:
        """
        Normaliza cargo removendo espaços extras e aplicando capitalização.
        
        Args:
            cargo: Cargo a ser normalizado
            
        Returns:
            Cargo normalizado
            
        Raises:
            ValueError: Se o cargo estiver vazio após normalização
        """
        try:
            return Cargo(cargo).value
        except DadosInvalidosException as exc:
            raise ValueError(exc.message) from exc
    
    @staticmethod
    def normalizar_departamento(departamento: Optional[str]) -> Optional[str]:
        """
        Normaliza departamento removendo espaços extras e aplicando capitalização.
        
        Args:
            departamento: Departamento a ser normalizado
            
        Returns:
            Departamento normalizado ou None
        """
        if not departamento or not departamento.strip():
            return None

        try:
            return normalizar_departamento_dominio(departamento)
        except DadosInvalidosException as exc:
            raise ValueError(exc.message) from exc
    
    @staticmethod
    def validar_data_admissao(data_admissao: date) -> date:
        """
        Valida data de admissão.
        
        Aplica as regras compartilhadas de data de admissão do domínio.
        
        Args:
            data_admissao: Data de admissão
            
        Returns:
            Data validada
            
        Raises:
            ValueError: Se a data não atender aos critérios
        """
        try:
            return validar_data_admissao_dominio(data_admissao)
        except DadosInvalidosException as exc:
            raise ValueError(exc.message) from exc
    
    @staticmethod
    def validar_data_nascimento(data_nascimento: Optional[date]) -> Optional[date]:
        """
        Valida data de nascimento.
        
        Regras:
        - Não pode ser futura
        - Pessoa não pode ter mais de 120 anos
        - Pessoa deve ter pelo menos 16 anos
        
        Args:
            data_nascimento: Data de nascimento
            
        Returns:
            Data validada ou None
            
        Raises:
            ValueError: Se a data não atender aos critérios
        """
        if not data_nascimento:
            return None
        
        hoje = date.today()
        
        # Não pode ser futura
        if data_nascimento > hoje:
            raise ValueError("Data de nascimento não pode ser futura")
        
        # Calcula idade
        idade = hoje.year - data_nascimento.year
        if (hoje.month, hoje.day) < (data_nascimento.month, data_nascimento.day):
            idade -= 1
        
        # Pessoa deve ter pelo menos 16 anos
        if idade < 16:
            raise ValueError("Funcionário deve ter pelo menos 16 anos")
        
        # Pessoa não pode ter mais de 120 anos
        if idade > 120:
            raise ValueError("Idade não pode ser superior a 120 anos")
        
        return data_nascimento
    
    @staticmethod
    def validar_salario(salario: Optional[Decimal]) -> Optional[Decimal]:
        """
        Valida valor de salário.
        
        Args:
            salario: Salário a ser validado
            
        Returns:
            Salário validado como Decimal ou None
            
        Raises:
            ValueError: Se o salário não for válido
        """
        try:
            return validar_salario_dominio(salario)
        except DadosInvalidosException as exc:
            raise ValueError(exc.message) from exc
