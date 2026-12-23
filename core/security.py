# Importa CryptContext da biblioteca passlib, usado para gerenciar algoritmos de hash de senhas
# de forma centralizada e extensível (permitindo trocar ou aposentar algoritmos no futuro).
from passlib.context import CryptContext

# Instancia o contexto de hashing configurando o 'bcrypt' como algoritmo principal.
# O bcrypt é adequado para senhas porque:
# 1) Gera um "salt" aleatório automaticamente para cada senha (mesma senha -> hashes diferentes);
# 2) É propositalmente lento (fator de custo/rounds), dificultando ataques de força bruta.
CRIPTO = CryptContext(
    schemes=["bcrypt"],
    # 'deprecated="auto"' marca esquemas antigos como obsoletos automaticamente caso você
    # adicione novos algoritmos na lista "schemes" futuramente, permitindo re-hash no login.
    deprecated="auto",
)


def verificar_senha(
    senha: str,  # Senha em texto puro digitada no momento do login
    hash_senha: str,  # Hash salvo no banco (não é criptografia reversível; contém algoritmo, custo, salt e hash)
) -> bool:
    """
    Compara a senha em texto puro informada pelo usuário com o hash armazenado no banco.
    Retorna True se a senha corresponder ao hash e False caso contrário.
    """
    # O passlib extrai o salt e o custo embutidos em 'hash_senha', aplica o mesmo cálculo
    # à 'senha' informada e faz a comparação de forma segura contra timing attacks.
    return CRIPTO.verify(senha, hash_senha)


def gerar_hash_senha(
    senha: str,  # Senha em texto puro informada no cadastro (ou troca de senha)
) -> str:
    """
    Gera e retorna o hash da senha para ser salvo no banco de dados.
    """
    # Gera um novo hash com salt aleatório a cada chamada e devolve a string formatada
    # que será persistida na coluna de senha do usuário.
    return CRIPTO.hash(senha)