"""
Serviços da aplicação para orquestração de casos de uso complexos.

Esta camada contém serviços que coordenam múltiplos casos de uso
ou implementam lógica de aplicação mais complexa que não se encaixa
em um único caso de uso.
"""

import logging
from typing import Any, Dict, Optional

from app.application.dto.requests import (
    CriarFuncionarioRequest,
    BuscarFuncionarioRequest,
    ListarFuncionariosRequest,
    AtualizarFuncionarioRequest,
    ExcluirFuncionarioRequest
)
from app.application.dto.responses import FuncionarioResponse, ListarFuncionariosResponse
from app.application.use_cases import (
    CriarFuncionarioUseCase,
    BuscarFuncionarioUseCase,
    ListarFuncionariosUseCase,
    AtualizarFuncionarioUseCase,
    ExcluirFuncionarioUseCase
)
from app.domain.entities.value_objects import Email
from app.domain.repositories.funcionario_repository import AbstractFuncionarioRepository


class FuncionarioApplicationService:
    """
    Serviço de aplicação para operações relacionadas a funcionários.
    
    Coordena a execução dos casos de uso e implementa operações
    mais complexas que envolvem múltiplos casos de uso.
    """
    
    def __init__(self, funcionario_repository: AbstractFuncionarioRepository):
        self.logger = logging.getLogger(self.__class__.__name__)
        self._funcionario_repository = funcionario_repository
        
        # Inicializar casos de uso
        self._criar_funcionario_use_case = CriarFuncionarioUseCase(funcionario_repository)
        self._buscar_funcionario_use_case = BuscarFuncionarioUseCase(funcionario_repository)
        self._listar_funcionarios_use_case = ListarFuncionariosUseCase(funcionario_repository)
        self._atualizar_funcionario_use_case = AtualizarFuncionarioUseCase(funcionario_repository)
        self._excluir_funcionario_use_case = ExcluirFuncionarioUseCase(funcionario_repository)
    
    async def criar_funcionario(self, request: CriarFuncionarioRequest) -> FuncionarioResponse:
        """
        Cria um novo funcionário no sistema.
        
        Args:
            request: Dados do funcionário a ser criado
            
        Returns:
            Dados do funcionário criado
        """
        self.logger.info(f"Iniciando criação de funcionário: {request.nome_completo}")
        
        response = await self._criar_funcionario_use_case.execute(request)
        self.logger.info(f"Funcionário {response.nome_completo} criado com sucesso")
        return response

    async def email_disponivel(self, email: str) -> bool:
        """Retorna se o email normalizado ainda não está cadastrado."""
        normalized_email = Email(email).value
        return await self._funcionario_repository.buscar_por_email(normalized_email) is None
    
    async def buscar_funcionario(self, funcionario_id: str) -> FuncionarioResponse:
        """
        Busca um funcionário por ID.
        
        Args:
            funcionario_id: ID do funcionário
            
        Returns:
            Dados do funcionário encontrado
        """
        self.logger.info(f"Iniciando busca de funcionário: {funcionario_id}")
        
        request = BuscarFuncionarioRequest(funcionario_id=funcionario_id)
        
        response = await self._buscar_funcionario_use_case.execute(request)
        self.logger.info(f"Funcionário {response.nome_completo} encontrado")
        return response
    
    async def listar_funcionarios(
        self,
        departamento: Optional[str] = None,
        cargo: Optional[str] = None,
        ativo: Optional[bool] = None,
        limite: int = 50,
        offset: int = 0
    ) -> ListarFuncionariosResponse:
        """
        Lista funcionários com filtros opcionais.
        
        Args:
            departamento: Filtro por departamento (opcional)
            cargo: Filtro por cargo (opcional)
            ativo: Filtro por status ativo/inativo (opcional)
            limite: Número máximo de resultados
            offset: Número de registros para pular
            
        Returns:
            Lista paginada de funcionários
        """
        self.logger.info(
            f"Iniciando listagem de funcionários - "
            f"Departamento: {departamento}, Cargo: {cargo}, Ativo: {ativo}, "
            f"Limite: {limite}, Offset: {offset}"
        )
        
        request = ListarFuncionariosRequest(
            departamento=departamento,
            cargo=cargo,
            ativo=ativo,
            limite=limite,
            offset=offset
        )
        
        response = await self._listar_funcionarios_use_case.execute(request)
        self.logger.info(f"Listagem concluída: {len(response.funcionarios)} funcionários retornados")
        return response
    
    async def atualizar_funcionario(
        self,
        funcionario_id: str,
        dados_atualizacao: Dict[str, Any]
    ) -> FuncionarioResponse:
        """
        Atualiza dados de um funcionário.
        
        Args:
            funcionario_id: ID do funcionário
            dados_atualizacao: Dicionário com os campos a serem atualizados
            
        Returns:
            Dados do funcionário após atualização
        """
        self.logger.info(f"Iniciando atualização de funcionário: {funcionario_id}")
        
        request = AtualizarFuncionarioRequest(
            funcionario_id=funcionario_id,
            email=dados_atualizacao.get("email"),
            data_admissao=dados_atualizacao.get("data_admissao"),
            nome_completo=dados_atualizacao.get('nome_completo'),
            telefone=dados_atualizacao.get('telefone'),
            cargo=dados_atualizacao.get('cargo'),
            departamento=dados_atualizacao.get('departamento'),
            salario=dados_atualizacao.get('salario'),
            ativo=dados_atualizacao.get('ativo'),
        )
        
        response = await self._atualizar_funcionario_use_case.execute(request)
        self.logger.info(f"Funcionário {response.nome_completo} atualizado com sucesso")
        return response
    
    async def excluir_funcionario(
        self,
        funcionario_id: str,
        exclusao_fisica: bool = False
    ) -> bool:
        """
        Exclui um funcionário do sistema.
        
        Args:
            funcionario_id: ID do funcionário
            exclusao_fisica: Se deve fazer exclusão física (padrão é lógica)
            
        Returns:
            True se a exclusão foi bem-sucedida
        """
        exclusion_type = "física" if exclusao_fisica else "lógica"
        self.logger.info(f"Iniciando exclusão {exclusion_type} de funcionário: {funcionario_id}")
        
        request = ExcluirFuncionarioRequest(
            funcionario_id=funcionario_id,
            exclusao_fisica=exclusao_fisica
        )
        
        success = await self._excluir_funcionario_use_case.execute(request)
        if success:
            self.logger.info(f"Exclusão {exclusion_type} concluída com sucesso")
        return success
