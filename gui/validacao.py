import re
from datetime import datetime
from typing import Optional

from classes_banco import (
    CPF,
    Endereco,
)


class ValidacaoMixin:
    '''
    Validação dos dados digitados nos formulários de cadastro.
    '''
    # =========================================================================
    # VALIDAÇÕES DE CADASTRO
    # =========================================================================

    def _validar_formulario_usuario(
        self,
        dados_p: dict,
        dados_e: dict,
        eh_gerente: bool,
    ) -> tuple[bool, str, Optional[CPF], Optional[Endereco]]:
        if len(dados_p["nome"]) < 3:
            return False, "O nome completo deve ter pelo menos 3 caracteres.", None, None

        cpf_obj = CPF(dados_p["cpf"])
        if not cpf_obj.validar():
            return False, "CPF inválido! Verifique os 11 dígitos.", None, None

        ja_existe = (
            self._banco.buscar_gerente(cpf_obj.numero) is not None
            if eh_gerente
            else self._banco.buscar_cliente(cpf_obj.numero) is not None
        )
        if ja_existe:
            perfil = "gerente" if eh_gerente else "cliente"
            return False, f"Já existe um {perfil} cadastrado com este CPF.", None, None

        if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w{2,}$", dados_p["email"]):
            return False, "Formato de e-mail inválido (ex: nome@dominio.com).", None, None

        try:
            data_obj = datetime.strptime(dados_p["nascimento"], "%d/%m/%Y")
            if data_obj > datetime.now():
                return False, "A data de nascimento não pode ser no futuro.", None, None
        except ValueError:
            return False, "Data inválida! Use o formato DD/MM/AAAA.", None, None

        if eh_gerente and len(dados_p["matricula"]) < 2:
            return False, "A matrícula funcional deve ter pelo menos 2 caracteres.", None, None

        if len(dados_p["senha"]) < 3:
            return False, "A senha deve ter pelo menos 3 caracteres.", None, None

        if len(dados_e["rua"]) < 3:
            return False, "A rua/logradouro deve ter pelo menos 3 caracteres.", None, None

        if len(dados_e["numero"]) < 1:
            return False, "Informe o número do endereço (ou 'S/N').", None, None

        if len(dados_e["bairro"]) < 2:
            return False, "O bairro deve ter pelo menos 2 caracteres.", None, None

        if len(dados_e["cidade"]) < 2:
            return False, "A cidade deve ter pelo menos 2 caracteres.", None, None

        uf = dados_e["estado"].upper()
        if len(uf) != 2 or not uf.isalpha():
            return False, "UF inválida! Digite a sigla com 2 letras (ex: BA, SP, RJ).", None, None

        cep = re.sub(r"\D", "", dados_e["cep"])
        if len(cep) != 8:
            return False, "CEP inválido! Digite os 8 números do CEP.", None, None

        endereco_obj = Endereco(
            rua=dados_e["rua"],
            numero=dados_e["numero"],
            bairro=dados_e["bairro"],
            cidade=dados_e["cidade"],
            estado=uf,
            cep=cep,
        )
        return True, "", cpf_obj, endereco_obj