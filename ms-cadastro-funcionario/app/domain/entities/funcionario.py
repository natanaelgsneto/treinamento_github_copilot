"""
Entidade Funcionario

Implementa a entidade principal do domínio com todas as regras de negócio,
validações e comportamentos específicos de um funcionário.
"""

from datetime import date, datetime, timezone
from typing import Dict, Optional, Any
from dataclasses import dataclass, field
from decimal import Decimal

from .value_objects import Email, Cargo, Telefone
from ..validation import (
    normalizar_departamento,
    validar_data_admissao,
    validar_nome_completo,
    validar_salario,
)
from ..exceptions.funcionario_exceptions import (
    DadosInvalidosException,
    FuncionarioAtivoEmProjetosException
)


@dataclass
class Funcionario:
    """
    Entidade Funcionario - Representa um funcionário no domínio.
    
    Esta classe encapsula todas as regras de negócio relacionadas
    a funcionários, incluindo validações e comportamentos específicos.
    
    Atributos:
        id: Identificador único (será atribuído pela infraestrutura)
        nome_completo: Nome completo do funcionário (obrigatório)
        email: Email único do funcionário (obrigatório)
        cargo: Cargo do funcionário (obrigatório)
        data_admissao: Data de admissão (obrigatório)
        telefone: Telefone opcional no formato brasileiro
        departamento: Departamento opcional
        ativo: Status de participação em projetos
        created_at: Data/hora de criação do registro
        updated_at: Data/hora da última atualização
    """
    
    nome_completo: str
    email: Email
    cargo: Cargo
    data_admissao: date
    telefone: Optional[Telefone] = None
    departamento: Optional[str] = None
    salario: Optional[Decimal] = None
    ativo: bool = False
    id: Optional[str] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    
    def __post_init__(self):
        """Executado após inicialização para validações adicionais."""
        self.nome_completo = validar_nome_completo(self.nome_completo)
        self.data_admissao = validar_data_admissao(self.data_admissao)
        self.departamento = normalizar_departamento(self.departamento)
        self.salario = validar_salario(self.salario)
        
        # Garantir que updated_at seja sempre atual na criação
        if not self.id:  # Novo funcionário
            self.updated_at = datetime.now(timezone.utc)
    
    @classmethod
    def criar(
        cls,
        nome_completo: str,
        email: str,
        cargo: str,
        data_admissao: date,
        telefone: Optional[str] = None,
        departamento: Optional[str] = None,
        salario: Optional[Decimal] = None,
        ativo: bool = False
    ) -> 'Funcionario':
        """
        Método factory para criar um novo funcionário com validações.
        
        Args:
            nome_completo: Nome completo do funcionário
            email: Email único do funcionário
            cargo: Cargo do funcionário
            data_admissao: Data de admissão
            telefone: Telefone opcional
            departamento: Departamento opcional
            salario: Salário opcional
            ativo: Status em projetos (padrão False)
            
        Returns:
            Funcionario: Nova instância validada
            
        Raises:
            DadosInvalidosException: Se algum dado for inválido
        """
        # Criar value objects com validação
        email_vo = Email(email)
        cargo_vo = Cargo(cargo)
        telefone_vo = Telefone(telefone) if telefone else None
        
        return cls(
            nome_completo=nome_completo,
            email=email_vo,
            cargo=cargo_vo,
            data_admissao=data_admissao,
            telefone=telefone_vo,
            departamento=departamento,
            salario=salario,
            ativo=ativo
        )
    
    def atualizar(
        self,
        nome_completo: Optional[str] = None,
        cargo: Optional[str] = None,
        telefone: Optional[str] = None,
        departamento: Optional[str] = None,
        salario: Optional[Decimal] = None,
        ativo: Optional[bool] = None,
        email: Optional[Email | str] = None,
        data_admissao: Optional[date] = None,
    ) -> None:
        """
        Atualiza dados do funcionário com validações.
        
        Nota: Email e data de admissão não podem ser alterados conforme
        regras de negócio.
        
        Args:
            nome_completo: Novo nome completo
            cargo: Novo cargo
            telefone: Novo telefone; string vazia remove o valor e None mantém o atual
            departamento: Novo departamento; string vazia remove o valor e None mantém o atual
            salario: Novo salário
            ativo: Novo status em projetos
            email: Tentativa de alteração de email (não permitida)
            data_admissao: Tentativa de alteração da admissão (não permitida)
        """
        if email is not None:
            raise DadosInvalidosException(
                "email",
                str(email),
                "Email é imutável após o cadastro",
            )

        if data_admissao is not None:
            raise DadosInvalidosException(
                "data_admissao",
                data_admissao.isoformat(),
                "Data de admissão é imutável após o cadastro",
            )

        if nome_completo is not None:
            self.nome_completo = validar_nome_completo(nome_completo)
        
        if cargo is not None:
            self.cargo = Cargo(cargo)
        
        if telefone is not None:
            self.telefone = Telefone(telefone) if telefone.strip() else None
        
        if departamento is not None:
            self.departamento = (
                normalizar_departamento(departamento)
                if departamento.strip()
                else None
            )
        
        if ativo is not None:
            self.ativo = ativo
        
        if salario is not None:
            self.salario = validar_salario(salario)
        
        # Atualizar timestamp
        self.updated_at = datetime.now(timezone.utc)
    
    def marcar_ativo(self) -> None:
        """Marca o funcionário como ativo em projetos."""
        self.ativo = True
        self.updated_at = datetime.now(timezone.utc)
    
    def desmarcar_ativo(self) -> None:
        """Remove a marcação de ativo em projetos."""
        self.ativo = False
        self.updated_at = datetime.now(timezone.utc)
    
    def pode_ser_excluido(self) -> bool:
        """
        Verifica se o funcionário pode ser excluído.
        
        Regra de negócio: Funcionários ativos em projetos não podem ser excluídos.
        
        Returns:
            bool: True se pode ser excluído, False caso contrário
        """
        return not self.ativo
    
    def validar_exclusao(self) -> None:
        """
        Valida se o funcionário pode ser excluído.
        
        Raises:
            FuncionarioAtivoEmProjetosException: Se não puder ser excluído
        """
        if not self.pode_ser_excluido():
            raise FuncionarioAtivoEmProjetosException(
                funcionario_id=self.id,
                nome=self.nome_completo
            )
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Converte a entidade para dicionário para persistência.
        
        Returns:
            Dict[str, Any]: Representação da entidade em dicionário
        """
        data = {
            'nome_completo': self.nome_completo,
            'email': self.email.value,
            'cargo': self.cargo.value,
            'data_admissao': self.data_admissao.isoformat(),
            'departamento': self.departamento,
            'salario': float(self.salario) if self.salario else None,
            'ativo': self.ativo,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
        
        if self.id:
            data['_id'] = self.id
        
        if self.telefone:
            data['telefone'] = self.telefone.value
        
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Funcionario':
        """
        Cria uma instância de Funcionario a partir de um dicionário.
        
        Args:
            data: Dicionário com dados do funcionário
            
        Returns:
            Funcionario: Instância criada a partir dos dados
        """
        # Aceitar documentos serializados e valores nativos do MongoDB.
        admissao = data['data_admissao']
        if isinstance(admissao, datetime):
            data_admissao = admissao.date()
        elif isinstance(admissao, str):
            data_admissao = date.fromisoformat(admissao)
        else:
            data_admissao = admissao
        criado = data.get('created_at')
        created_at = (
            datetime.fromisoformat(criado)
            if isinstance(criado, str)
            else criado or datetime.now(timezone.utc)
        )
        atualizado = data.get('updated_at')
        updated_at = (
            datetime.fromisoformat(atualizado)
            if isinstance(atualizado, str)
            else atualizado or created_at
        )
        
        # Criar value objects
        email_vo = Email(data['email'])
        cargo_vo = Cargo(data['cargo'])
        telefone_vo = Telefone(data['telefone']) if data.get('telefone') else None
        
        # Converter salario
        salario = None
        if data.get('salario') is not None:
            salario = Decimal(str(data['salario']))
        
        funcionario = cls(
            id=data.get('_id'),
            nome_completo=data['nome_completo'],
            email=email_vo,
            cargo=cargo_vo,
            data_admissao=data_admissao,
            telefone=telefone_vo,
            departamento=data.get('departamento'),
            salario=salario,
            ativo=data.get('ativo', data.get('ativo', False)),
            created_at=created_at,
            updated_at=updated_at
        )
        
        return funcionario
    
    def __str__(self) -> str:
        return f"{self.nome_completo} ({self.email.value}) - {self.cargo.value}"
    
    def __repr__(self) -> str:
        return (
            f"Funcionario(id={self.id}, nome_completo='{self.nome_completo}', "
            f"email='{self.email.value}', cargo='{self.cargo.value}')"
        )
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Funcionario):
            return False
        
        # Se ambos têm ID, comparar por ID
        if self.id and other.id:
            return self.id == other.id
        
        # Caso contrário, comparar por email (único)
        return self.email == other.email
    
    def __hash__(self) -> int:
        if self.id:
            return hash(self.id)
        return hash(self.email.value)
