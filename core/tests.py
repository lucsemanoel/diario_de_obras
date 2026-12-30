from base64 import b64encode

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Obra

DADOS = {
    "titulo": "Calçamento",
    "descricao": "Primeiro quarteirão",
    "data_obra": "2026-07-27",
    "status": "em-andamento",
}


class Base(TestCase):
    def setUp(self):
        User.objects.create_superuser("chefe", password="senha-de-teste")
        User.objects.create_user("comum", password="senha-de-teste")
        self.obra = Obra.objects.create(**DADOS)

    def entrar(self, usuario):
        return self.client.post(
            reverse("login"), {"username": usuario, "password": "senha-de-teste"}
        )


class PaginasTests(Base):
    def paginas(self):
        nomes = ("editar_obra", "excluir_obra", "revisar_obra")
        return [reverse("listar_obras"), reverse("cadastrar_obras")] + [
            reverse(nome, args=[self.obra.id]) for nome in nomes
        ]

    def test_paginas_exigem_login(self):
        for url in self.paginas():
            self.assertRedirects(self.client.get(url), f"/?next={url}")
        self.client.post(reverse("excluir_obra", args=[self.obra.id]))
        self.assertTrue(Obra.objects.filter(id=self.obra.id).exists())

    def test_superusuario_acessa_as_paginas(self):
        self.assertRedirects(self.entrar("chefe"), reverse("listar_obras"))
        for url in self.paginas():
            self.assertEqual(self.client.get(url).status_code, 200)

    def test_usuario_comum_nao_entra(self):
        self.assertContains(self.entrar("comum"), "não tem acesso ao sistema")
        self.assertNotIn("_auth_user_id", self.client.session)


class ApiTests(Base):
    def chamar(self, metodo, caminho, dados=None, usuario="chefe"):
        cabecalho = {}
        if usuario:
            chave = b64encode(f"{usuario}:senha-de-teste".encode()).decode()
            cabecalho = {"HTTP_AUTHORIZATION": f"Basic {chave}"}
        return getattr(self.client, metodo)(
            f"/api/v1/obras/{caminho}",
            dados,
            content_type="application/json",
            **cabecalho,
        )

    def test_api_exige_superusuario(self):
        rotas = [
            ("get", "listar/"),
            ("put", "adicionar/"),
            ("post", f"atualizar/{self.obra.id}/"),
            ("delete", f"remover/{self.obra.id}/"),
        ]
        for metodo, caminho in rotas:
            for usuario, codigo in ((None, 401), ("comum", 403)):
                resposta = self.chamar(metodo, caminho, DADOS, usuario)
                self.assertEqual(resposta.status_code, codigo)
        self.assertEqual(Obra.objects.count(), 1)

    def test_adicionar_atualizar_e_remover(self):
        nova = self.chamar("put", "adicionar/", DADOS)
        self.assertEqual(nova.status_code, 201)
        id = nova.json()["id"]
        mudada = self.chamar(
            "post", f"atualizar/{id}/", {**DADOS, "status": "concluida"}
        )
        self.assertEqual(mudada.status_code, 202)
        self.assertEqual(Obra.objects.get(id=id).status, "concluida")
        self.assertEqual(self.chamar("delete", f"remover/{id}/").status_code, 202)
        self.assertFalse(Obra.objects.filter(id=id).exists())

    def test_dados_invalidos_devolvem_400(self):
        for metodo, caminho in (
            ("put", "adicionar/"),
            ("post", f"atualizar/{self.obra.id}/"),
        ):
            resposta = self.chamar(metodo, caminho, {})
            self.assertEqual(resposta.status_code, 400)
            self.assertIn("titulo", resposta.json())

    def test_obra_que_nao_existe_devolve_404(self):
        self.assertEqual(self.chamar("post", "atualizar/999/", DADOS).status_code, 404)
        self.assertEqual(self.chamar("delete", "remover/999/").status_code, 404)

    def test_imagem_vem_com_endereco_completo(self):
        Obra.objects.update(imagem="imagens/obra.png")
        resposta = self.chamar("get", "listar/")
        self.assertEqual(
            resposta.json()[0]["imagem"], "http://testserver/media/imagens/obra.png"
        )
