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
