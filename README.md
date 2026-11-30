# Controle de Visitantes — Grupo G2

Projeto acadêmico de Engenharia de Software. Protótipo web em Python/Flask para cadastro, autorização e controle de entrada e saída de visitantes. As regras de negócio são centralizadas em `PortariaFacade` (padrão GoF Facade).

## Executar no Windows (PowerShell)

Na pasta que contém `app.py`, com Python instalado e MySQL configurado:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
```

Antes de iniciar o app, execute `database/schema.sql` no MySQL Workbench ou em outro cliente SQL. O script cria as tabelas e três unidades de demonstração. Configure as variáveis abaixo no PowerShell, ajustando usuário e senha ao seu MySQL:

```powershell
$env:DB_HOST = "127.0.0.1"
$env:DB_PORT = "3306"
$env:DB_USER = "root"
$env:DB_PASSWORD = "sua_senha"
$env:DB_NAME = "controle_visitantes"
.venv\Scripts\python.exe app.py
```

Com o ambiente virtual já ativo, configure as variáveis e execute `python app.py`. Abra `http://127.0.0.1:5000/`. O resultado da notificação simulada aparece na própria tela da portaria. Para parar o servidor, use Ctrl+C.

## Demonstrar as funcionalidades

1. Cadastre Maria Silva, CPF de exemplo `12345678909`, nascimento `1998-05-20`.
2. Selecione `Bloco A - 101` (Carlos Silva) e solicite autorização.
3. A notificação mock escolhe aleatoriamente entre autorização, recusa e ausência de resposta. Se autorizar, confirme a entrada na portaria; se não houver resposta, aguarde até 180 segundos para ver a orientação de tentar pelo interfone.
4. Faça novas solicitações para observar os outros resultados; a busca por CPF permite reutilizar o cadastro.
5. Confira a listagem de presentes, o horário de chegada e a permanência. Registre a saída e verifique o status Ausente e a remoção da lista.

## Testes unitários

```powershell
python -m unittest discover -s tests -v
```

`tests/test_us04.py` contém os 27 testes originais. `resultado_testes_us04.txt` preserva o registro histórico de 25 aprovações e 2 falhas. `resultado_reteste_us04.txt` registra a nova execução após corrigir o tratamento de nomes em branco e CPF contendo letras (27 aprovações). Os testes originais não foram modificados. `resultado_verificacao_complementar.txt` documenta verificações adicionais de domínio e sintaxe/renderização de templates; não substitui o plano de testes da outra dupla.

## Estrutura e limitações

- `app.py`: aplicação web e rotas HTTP.
- `src/`: fachada, entidades, repositórios e serviços simulados.
- `templates/`: interface da portaria, que atualiza as solicitações por consultas periódicas de aproximadamente 1 segundo.
- `tests/`: testes unitários.
- `database/schema.sql`: script MySQL de criação do banco, tabelas e unidades de demonstração. A aplicação Flask usa MySQL para cadastro, busca, visitas, status e unidades. As notificações são simuladas em memória e reconstruídas a partir dos dados da visita quando necessário. Os testes que instanciam `PortariaFacade()` continuam usando repositórios em memória.
- `main.py`: demonstração de domínio no terminal, alternativa à interface web.

As unidades de demonstração ficam no banco; notificações não são persistidas nem enviadas por push. A notificação mock sorteia autorização, recusa ou ausência de resposta; esta última encerra após 180 segundos quando a portaria consulta as solicitações. Não existe interface ou interação simulada de morador. O CPF é validado quanto ao formato e à rejeição de sequências repetidas, não quanto aos dígitos verificadores. Não há processo independente em segundo plano. O protótipo é destinado à demonstração local, não a uso real de portaria.

## Auditoria da versão consolidada

Foram corrigidas duas falhas do cadastro, adicionadas mensagens junto ao campo inválido e atualização automática do painel da portaria. A aplicação Flask usa os repositórios MySQL quando iniciada por `app.py`; a criação do schema e a execução integrada ainda precisam ser verificadas em uma máquina com MySQL configurado. Os testes unitários que instanciam `PortariaFacade()` continuam isolados em memória.
