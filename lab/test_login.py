"""Prova a falha na versão vulnerável e a correção na versão corrigida."""
import importlib.util
import pathlib
import unittest

LAB = pathlib.Path(__file__).parent
SENHA = "senha-de-laboratorio"
ATAQUES = [("admin' --", "x"), ("x", "' OR '1'='1")]


def carregar(pasta):
    spec = importlib.util.spec_from_file_location(pasta, LAB / pasta / "app.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class VersaoVulneravel(unittest.TestCase):
    def test_injecao_passa(self):
        app = carregar("01-vulneravel")
        for usuario, senha in ATAQUES:
            with self.subTest(usuario=usuario, senha=senha):
                self.assertTrue(app.login(app.criar_banco(), usuario, senha))


class VersaoCorrigida(unittest.TestCase):
    def setUp(self):
        self.app = carregar("02-corrigido")
        self.conn = self.app.criar_banco()

    def test_injecao_bloqueada(self):
        for usuario, senha in ATAQUES:
            with self.subTest(usuario=usuario, senha=senha):
                self.assertFalse(self.app.login(self.conn, usuario, senha))

    def test_injecao_union_bloqueada(self):
        # Com o hash, o payload precisa forjar salt e hash, senão a falha passa despercebida.
        salt = bytes(16)
        forjado = self.app.gerar_hash("x", salt)
        usuario = f"' UNION SELECT X'{salt.hex()}', X'{forjado.hex()}' --"
        self.assertFalse(self.app.login(self.conn, usuario, "x"))

    def test_login_legitimo(self):
        self.assertTrue(self.app.login(self.conn, "admin", SENHA))

    def test_credenciais_erradas(self):
        self.assertFalse(self.app.login(self.conn, "admin", "errada"))
        self.assertFalse(self.app.login(self.conn, "ninguem", SENHA))

    def test_senha_nao_fica_em_texto_puro(self):
        linha = self.conn.execute("SELECT * FROM usuarios").fetchone()
        self.assertNotIn(SENHA.encode(), linha)
        self.assertNotIn(SENHA, linha)


if __name__ == "__main__":
    unittest.main()
