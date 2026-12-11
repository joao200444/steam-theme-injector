<div align="center">

# Modsteam

**Injetor de tema para o cliente da Steam, com visual inspirado no Hydra Launcher.**

![Licença](https://img.shields.io/badge/licen%C3%A7a-AGPL--3.0-16b195?style=for-the-badge)
![Python](https://img.shields.io/badge/python-3.10%2B-121212?style=for-the-badge&logo=python&logoColor=16b195)
![Plataforma](https://img.shields.io/badge/plataforma-Windows-121212?style=for-the-badge&logo=windows&logoColor=16b195)
![Steam](https://img.shields.io/badge/Steam-CEF-121212?style=for-the-badge&logo=steam&logoColor=16b195)

</div>

---

## O que é

O Modsteam muda a aparência da interface da Steam sem instalar nada dentro dela. Ele se conecta à porta de depuração que o próprio cliente oferece e injeta CSS e JavaScript nas janelas.

Paleta: preto, cinza, verde e branco, com botões arredondados e mais robustos.

| Item | Cor |
| --- | --- |
| Fundo | `#121212` |
| Fundo escuro | `#0d0d0d` |
| Texto | `#f0f1f7` |
| Destaque | `#16b195` |
| Botão primário | `#f0f1f7` com texto escuro |

## Como funciona

1. A Steam é feita em Chromium (CEF). Com o arquivo `.cef-enable-debugging` na pasta dela, ela abre a porta `127.0.0.1:8080`.
2. O `injector.py` lista as janelas da Steam por essa porta.
3. Para cada janela, ele envia o CSS e os scripts usando o protocolo Chrome DevTools.
4. Ao salvar qualquer arquivo de tema, a interface atualiza em até 0,5 segundo.

## Instalação

**Requisitos**

- Windows
- Python 3.10 ou mais novo
- Steam instalada

**Passos**

```powershell
git clone https://github.com/SEU-USUARIO/modsteam.git
cd modsteam
iniciar.bat
```

Na primeira vez, o injetor cria o arquivo `.cef-enable-debugging` na pasta da Steam. Reinicie a Steam uma vez e deixe a janela do `iniciar.bat` aberta.

## Estrutura

| Caminho | Função |
| --- | --- |
| `iniciar.bat` | Instala a dependência e inicia o injetor |
| `injector.py` | Conecta nas janelas e injeta o tema |
| `core/cdp.py` | Cliente do protocolo Chrome DevTools |
| `themes/custom.css` | Visual: cores, botões, campos de texto |
| `scripts/recolor.js` | Troca as cores azuis fixas da Steam por verde e cinza |
| `scripts/custom.js` | Script livre para suas próprias mudanças |

## Personalizando

Edite `themes/custom.css` e salve. Não precisa reiniciar nada.

Variáveis principais:

| Variável | O que muda |
| --- | --- |
| `--color-accent-8` | Cor de destaque (verde) |
| `--color-dull-*` | Escala de cinzas dos fundos |
| `--color-text-body-*` | Cores de texto |

## Limitações

- A Loja e a Comunidade não recebem o tema.
- É necessário reiniciar a Steam uma vez após a primeira execução.
- Atualizações da Steam podem mudar nomes de classes e quebrar partes do tema.

## Desativar

Feche a janela do `iniciar.bat` e reinicie a Steam. A interface volta ao normal.

## Aviso

Projeto de fã, sem ligação com a Valve ou com o Hydra Launcher. Steam é marca da Valve Corporation.

## Licença

Distribuído sob a licença **AGPL-3.0**. Veja o arquivo `LICENSE`.
