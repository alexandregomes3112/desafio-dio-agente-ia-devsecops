"""Login de laboratório, corrigido com consulta parametrizada. NÃO use em produção."""
import sqlite3


def criar_banco():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE usuarios (usuario TEXT PRIMARY KEY, senha TEXT)")
    conn.execute("INSERT INTO usuarios VALUES ('admin', 'senha-de-laboratorio')")
    return conn


def login(conn, usuario, senha):
    # Os valores vão separados do SQL e nunca são interpretados como comando.
    sql = "SELECT usuario FROM usuarios WHERE usuario = ? AND senha = ?"
    return conn.execute(sql, (usuario, senha)).fetchone() is not None


if __name__ == "__main__":
    conn = criar_banco()
    usuario = input("Usuário: ")
    senha = input("Senha: ")
    print("Acesso liberado" if login(conn, usuario, senha) else "Acesso negado")
