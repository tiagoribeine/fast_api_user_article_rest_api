# used to manage password hashing algorithms
from passlib.context import CryptContext

# Instantiates the hashing context configuring 'bcrypt' as the primary algorithm.
# bcrypt is suitable for passwords because:
# 1) It automatically generates a random salt for each password (same password -> different hashes);
# 2) It is intentionally slow (cost factor/rounds), making brute-force attacks harder.
CRIPTO = CryptContext(
    schemes=["bcrypt"],
    # 'deprecated="auto"' automatically marks older schemes as deprecated if you
    # add new algorithms to the "schemes" list later, enabling re-hashing on login.
    deprecated="auto",
)


def verificar_senha(
    senha: str,  # Plain-text password entered at login
    hash_senha: str,  # Hash stored in the database (not reversible encryption; contains algorithm, cost, salt, and hash)
) -> bool:
    """
    Compares the plain-text password provided by the user against the hash stored in the database.
    Returns True if the password matches the hash and False otherwise.
    """
    # passlib extracts the salt and cost embedded in 'hash_senha', applies the same calculation
    # to the provided 'senha', and performs a timing-attack-safe comparison.
    return CRIPTO.verify(senha, hash_senha)


def gerar_hash_senha(
    senha: str,  # Plain-text password provided during registration (or password change)
) -> str:
    """
    Generates and returns the password hash to be saved in the database.
    """
    # Generates a new hash with a random salt on each call and returns the formatted string
    # that will be persisted in the user's password column.
    return CRIPTO.hash(senha)
