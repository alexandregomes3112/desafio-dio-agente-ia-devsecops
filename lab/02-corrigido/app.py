"""Login de laboratório, versão corrigida. NÃO use em produção."""
import getpass
import hashlib
import hmac
import os
import sqlite3


def gerar_hash(senha, salt):
    # scrypt é lento e usa muita memória de propósito, para encarecer a força bruta.
    return hashlib.scrypt(senha.encode(), salt=salt, n=2**17, r=8, p=1, maxmem=2**28)


def criar_banco():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE usuarios (usuario TEXT PRIMARY KEY, salt BLOB, hash BLOB)")
    salt = os.urandom(16)
    # Senha fictícia de laboratório. Em um sistema real, nunca fica no código.
    conn.execute("INSERT INTO usuarios VALUES (?, ?, ?)",
                 ("admin", salt, gerar_hash("senha-de-laboratorio", salt)))
    return conn


def login(conn, usuario, senha):
    # Os valores vão separados do SQL e nunca são interpretados como comando.
    linha = conn.execute("SELECT salt, hash FROM usuarios WHERE usuario = ?",
                         (usuario,)).fetchone()
    # Calcula o hash mesmo sem usuário, para o tempo não revelar quem existe.
    salt, esperado = linha or (bytes(16), bytes(64))
    calculado = gerar_hash(senha, salt)
    return hmac.compare_digest(calculado, esperado) and linha is not None


if __name__ == "__main__":
    conn = criar_banco()
    usuario = input("Usuário: ")
    senha = getpass.getpass("Senha: ")
    print("Acesso liberado" if login(conn, usuario, senha) else "Acesso negado")
