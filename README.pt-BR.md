# Agent Survival Kit

[English](README.md) · [Demonstração](https://slopesweb.github.io/agent-survival-kit/)

Sua sessão de IA terminou no meio de uma tarefa? Confira se a branch, o commit, os arquivos alterados e a área de preparação continuam como estavam. O programa usa Python 3.10+ e Git. Funciona localmente.

Em uma pasta nova, experimente com um clone descartável.

```sh
git clone https://github.com/slopesweb/agent-survival-kit.git
cd agent-survival-kit
python3 survival.py checkpoint --next "Revisar os testes"
python3 survival.py recover
echo teste > demo.txt
python3 survival.py handoff
```

O primeiro resultado deve ser **MATCH**. Depois da alteração, **DRIFT** e código 2 indicam que você precisa revisar o trabalho. Confira o resultado antes de enviá-lo ao próximo agente.

Cada checkpoint preserva o registro anterior no histórico local. Use `history` para listar os registros e `recover --id ID` para comparar uma versão anterior. Ele guarda metadados e sua anotação em texto simples. Mantenha backups separados e nunca escreva senhas ou tokens na anotação.

[EXTUTIL](https://extutil.com/) · [slopesweb@gmail.com](mailto:slopesweb@gmail.com) · [WhatsApp +55 77 99944-8117](https://wa.me/5577999448117)

## Novidades da v0.3.0

No Windows, Linux, macOS ou WSL, rode `python3 survival.py watch` em outro terminal. O monitor verifica o projeto a cada 30 segundos e conserva até 20 registros automáticos. Para interromper, use Ctrl+C.

Depois de uma queda, rode `python3 survival.py recover --auto` antes de reiniciar o monitor. Gere o painel com `python3 survival.py dashboard --auto > ../recovery.html`. O relatório contém dados locais em texto simples. Ele não restaura arquivos nem inclui alterações posteriores à última captura.

[Experimentar o painel](https://slopesweb.github.io/agent-survival-kit/recovery.html) · [Configurar Codex e Claude Code](GUIDE.md#native-command-hooks)

## Versão 0.4.0

Instale com `python -m pip install ".[vault]"` no clone do kit em um ambiente virtual. O monitor aceita Windows nativo. Após uma interrupção, confira `agent-survival recover --auto` antes de executar `agent-survival watch --resume`.

O backup criptografado é opcional e manual. Na raiz do projeto, use `agent-survival backup ../trabalho.ask arquivo.py` para salvar um arquivo alterado. Confira o conteúdo com `agent-survival restore ../trabalho.ask`. A extração exige uma pasta nova. Guarde a senha separadamente.

[Painel de projetos](https://slopesweb.github.io/agent-survival-kit/portfolio.html) · [Guia de transferência privada](GUIDE.md#optional-private-github-transfer)

## Agent Survival Desktop 0.6.0

[Windows x64](https://github.com/slopesweb/agent-survival-kit/releases/download/v0.6.0/Agent-Survival-Kit-0.6.0-Windows-x86_64.zip) · [Linux x64](https://github.com/slopesweb/agent-survival-kit/releases/download/v0.6.0/Agent-Survival-Kit-0.6.0-Linux-x86_64.tar.gz) · [macOS Apple Silicon](https://github.com/slopesweb/agent-survival-kit/releases/download/v0.6.0/Agent-Survival-Kit-0.6.0-macOS-arm64.zip)

Extraia a pasta completa e abra AgentSurvival. O Python já vem incluído. É preciso ter o Git instalado. Os pacotes não têm assinatura de editor nem notarização da Apple. Confira o [SHA-256](https://github.com/slopesweb/agent-survival-kit/releases/download/v0.6.0/SHA256SUMS.txt) e os [requisitos](DESKTOP.md).

[Simular uma recuperação](https://slopesweb.github.io/agent-survival-kit/desktop.html) · [Notas da versão](https://github.com/slopesweb/agent-survival-kit/releases/tag/v0.6.0)

![Histórico do aplicativo com divergência no projeto de exemplo](docs/images/timeline.png)

Para instalar pelo código-fonte, com Git e Python 3.12 instalados, execute `python install.py` no clone do kit. A instalação baixa as dependências em um ambiente isolado. Abra uma pasta Git confiável, escolha os arquivos alterados e ative o Auto Vault. A cada 30 segundos, o aplicativo verifica os caminhos autorizados. A senha precisa ser informada de novo após sair.

O assistente compara os arquivos e extrai cópias em uma pasta nova. O histórico de checkpoints contém metadados. A restauração de conteúdo exige um arquivo criptografado criado anteriormente.

![Comparação do cálculo atual com a versão salva no cofre](docs/images/recovery.png)
