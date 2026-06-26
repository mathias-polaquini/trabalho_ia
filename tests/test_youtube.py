"""Testa o wrapper de YouTube com mock do youtube-transcript-api."""

from src import config
from src.sources import youtube


def test_slug():
    assert youtube._slug("Exemplo Despachante de Vistos!") == "exemplo-despachante-de-vistos"


def test_whitelist_carrega():
    wl = youtube.carregar_whitelist()
    assert wl["pais"] == "US"
    assert any(c.get("confiavel") for c in wl["canais"])


def test_placeholders_sao_ignorados():
    # A whitelist de exemplo só tem video_ids "SUBSTITUA_..." -> nada baixado.
    assert youtube.coletar_transcricoes() == []


def test_coleta_com_mock(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "YOUTUBE_DIR", tmp_path)
    monkeypatch.setattr(youtube.config, "YOUTUBE_DIR", tmp_path)
    monkeypatch.setattr(
        youtube,
        "carregar_whitelist",
        lambda: {
            "canais": [
                {
                    "nome": "Canal Teste",
                    "confiavel": True,
                    "videos": [{"video_id": "abc123", "tipo_visto": "B2"}],
                }
            ]
        },
    )
    monkeypatch.setattr(youtube, "_baixar_transcricao",
                        lambda vid, langs: "dica de exemplo sobre vínculo")

    criados = youtube.coletar_transcricoes()
    assert len(criados) == 1
    conteudo = list(tmp_path.glob("*.txt"))[0].read_text(encoding="utf-8")
    assert "# tipo_visto: B2" in conteudo
    assert "dica de exemplo" in conteudo
