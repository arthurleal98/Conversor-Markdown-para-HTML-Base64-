# 📝 md_inline.py

`md_inline.py` é um script em Python que converte arquivos **Markdown (.md)** em **HTML único**, com todos os arquivos de mídia locais (imagens, vídeos, áudios, etc.) embutidos em **Base64**.  
Ele também adiciona automaticamente um **índice lateral interativo** (Table of Contents) com destaque do título atual conforme o usuário rola a página.

---

## 🚀 Recursos

- ✅ Conversão completa de Markdown para HTML5  
- 🖼️ Embutimento automático de imagens, vídeos e mídias locais usando Base64  
- 🧭 Geração de índice lateral fixo com links para cada seção  
- 📌 Destaque dinâmico do título atual conforme o scroll da página  
- ↕️ Botão para recolher/exibir índice lateral  
- 📄 Geração de um único arquivo HTML pronto para distribuição (sem dependências externas)  
- 🌐 Suporte a links, listas, tabelas e blocos de código

---

## 🧰 Requisitos

Antes de usar o script, instale as dependências necessárias:

```bash
pip install markdown beautifulsoup4
```

Versão recomendada do Python: **3.8+**

---

## 🛠️ Como usar

### 1. Conversão básica

Para converter um arquivo Markdown em HTML:

```bash
python md_inline.py caminho/arquivo.md
```

Isso irá gerar um arquivo `arquivo.inline.html` no mesmo diretório.

---

### 2. Definir o nome do arquivo de saída

Use o parâmetro `-o` para indicar um nome ou caminho diferente:

```bash
python md_inline.py caminho/arquivo.md -o saida.html
```

---

### 3. Definir o título da página HTML

Você pode personalizar o título que aparecerá na aba do navegador:

```bash
python md_inline.py caminho/arquivo.md --title "Relatório de Testes"
```

---

### 4. Modo silencioso

Para suprimir as mensagens de log:

```bash
python md_inline.py caminho/arquivo.md --quiet
```

---

## 🧭 Funcionalidades adicionais

### 📌 Índice lateral interativo
- Gera automaticamente links para todos os títulos (`#`, `##`, `###`, etc.).
- O índice acompanha a rolagem, destacando a seção atual.
- Há um botão para expandir/recolher o índice lateral.

### 🖼️ Evidências embutidas
- Todas as mídias locais (ex: `./img/evidencia.png`) são convertidas para Base64.
- O HTML final é **autossuficiente** — não precisa enviar pastas separadas.

---

## 🧪 Exemplo prático

Suponha que você tenha um arquivo `relatorio.md`:

```markdown
# Relatório de Testes

## Caso 1 — Login

Evidência:  
![Login](imagens/login.png)

## Caso 2 — Cadastro

```bash
curl -X POST http://api.exemplo.com/users
```
```

Execute:

```bash
python md_inline.py relatorio.md --title "Relatório QA"
```

Resultado: `relatorio.inline.html` com:
- Índice lateral para “Relatório de Testes”, “Caso 1” e “Caso 2”  
- Imagens embutidas em Base64  
- Código formatado corretamente

---

## 📂 Estrutura interna

- **inline_media** → Embute arquivos locais como Base64  
- **enhance_with_toc** → Gera índice lateral interativo  
- **build_html_document** → Monta o HTML final com CSS e JS  
- **convert_markdown** → Pipeline de conversão completa  
- **main** → Interface de linha de comando

---

## ⚠️ Limitações

- O script não faz download de imagens externas (HTTP/HTTPS).  
- Caminhos de mídia devem ser relativos ao diretório do arquivo Markdown.  
- Não converte arquivos `.md` com sintaxes não suportadas pelo `markdown` padrão.

---

## 📜 Licença

Este projeto é distribuído sob a licença **MIT**.  
Sinta-se livre para usar, modificar e compartilhar.
