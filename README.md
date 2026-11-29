# Controle de Visitantes — Grupo G2

Projeto acadêmico de Engenharia de Software. Protótipo web em Python/Flask para cadastro, autorização e controle de entrada e saída de visitantes. As regras de negócio são centralizadas em `PortariaFacade` (padrão GoF Facade).

## Executar no Windows (PowerShell)

Na pasta que contém `app.py`, com Python instalado:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

Se o ambiente virtual já estiver ativo e as dependências instaladas, basta `python app.py`. Abra `http://127.0.0.1:5000/`. O link **Abrir painel do morador** abre a outra interface (`/morador`). Mantenha as duas abas abertas. Para parar o servidor, use Ctrl+C.

## Demonstrar as funcionalidades

1. Cadastre Maria Silva, CPF de exemplo `12345678909`, nascimento `1998-05-20`.
2. Selecione `Bloco A - 101` (Carlos Silva) e solicite autorização.
3. No painel do morador, autorize. Na portaria, confirme a entrada.
4. Confira a listagem de presentes, o horário de chegada e a permanência. Registre a saída e verifique o status Ausente e a remoção da lista.
5. Faça novas solicitações para demonstrar recusa e ausência de resposta após 180 segundos. A busca por CPF permite reutilizar o cadastro.

## Testes unitários

```powershell
python -m unittest discover -s tests -v
```

`tests/test_us04.py` contém os 27 testes originais. `resultado_testes_us04.txt` preserva o registro histórico de 25 aprovações e 2 falhas. `resultado_reteste_us04.txt` registra a nova execução após corrigir o tratamento de nomes em branco e CPF contendo letras (27 aprovações). Os testes originais não foram modificados. `resultado_verificacao_complementar.txt` documenta verificações adicionais de domínio e sintaxe/renderização de templates; não substitui o plano de testes da outra dupla.

## Estrutura e limitações

- `app.py`: aplicação web e rotas HTTP.
- `src/`: fachada, entidades, repositórios e serviços simulados.
- `templates/`: interfaces de portaria e morador; atualização por consultas periódicas de aproximadamente 1 segundo.
- `tests/`: testes unitários.
- `database/schema.sql`: script MySQL de criação do banco e tabelas; pode ser executado em um servidor MySQL pelo Workbench ou cliente SQL. A aplicação não se conecta ao banco nesta versão: os dados são mantidos em memória e são perdidos quando o servidor reinicia.
- `main.py`: demonstração de domínio no terminal, alternativa à interface web.

As unidades, os moradores e as notificações são simulados. Não há push nativo, autenticação ou isolamento por morador. O CPF é validado quanto ao formato e à rejeição de sequências repetidas, não quanto aos dígitos verificadores. O temporizador é verificado nas consultas e tentativas de resposta, sem processo independente em segundo plano. O protótipo é destinado à demonstração local, não a uso real de portaria.

## Auditoria da versão consolidada

Foram corrigidas duas falhas do cadastro, adicionadas mensagens junto ao campo inválido, atualização automática do painel do morador e documentação. A compilação Python, testes de domínio e renderização/sintaxe dos templates foram verificados. A aplicação Flask revisada e o script MySQL não foram executados no ambiente de auditoria (dependências/servidor indisponíveis); execute o roteiro local antes de entregar. Os testes de US-05/US-07 definidos pela dupla responsável devem ser integrados ao projeto final pelo grupo.
