# CRUD de Filmes e Séries — evolução com IA e autenticação

**Status desta branch: planejamento de funcionalidades futuras.**

A branch `Crud_com_imagens_geradas_por_ia_e_autenticacao` parte do CRUD de portfólio e reúne o plano para adicionar contas de usuários, permissões, PostgreSQL, armazenamento persistente de imagens e geração opcional de capas com IA.

Este README documenta a proposta. Autenticação, integração com IA, fila de tarefas e PostgreSQL ainda não estão implementados. Os esboços em Python abaixo são ilustrativos e dependem de serviços e funções que precisam ser desenvolvidos.

Projeto de estudo de **Pedro Lucas Pereira Rolim**, estudante de Sistemas de Informação na UNDB, desenvolvido a partir da disciplina de **Algoritmos e Programação**, ministrada por **Rondineli Seba Salomão**. Esta evolução amplia o escopo acadêmico original.

## Navegação

- [Versão principal](https://github.com/pedruck9-crypto/algoritmos-e-programacao/tree/main).
- [Branch de portfólio](https://github.com/pedruck9-crypto/algoritmos-e-programacao/tree/Crud_portf%C3%B3lio).
- [Documentação do CRUD atual](docs/DOCUMENTACAO-PORTFOLIO.md): instalação, execução, API, testes e Docker.
- [Exercícios das aulas](AULAS/README.md).

## O que já existe na base desta branch

- API FastAPI para criar, listar, consultar, atualizar e excluir mídias.
- Filtros e paginação na API.
- Interface HTML, CSS e JavaScript.
- SQLite com SQLModel.
- Capas SVG geradas por código, com alternativa para imagens ausentes ou quebradas.
- Cadastro automático de “Vingadores: Ultimato”, com o pôster configurado.
- Geração de credenciais demonstrativas com senha armazenada como hash.
- Testes automatizados e configuração Docker.

As credenciais demonstrativas existentes não autenticam visitantes nem protegem as rotas. O modelo atual chamado `Usuario` representa esses registros demonstrativos; ele precisará ser separado das futuras contas reais ou migrado explicitamente.

## Funcionalidades futuras

| Funcionalidade | Resultado esperado | Situação |
|---|---|---|
| PostgreSQL | Persistir contas, mídias e tarefas em banco durável. | Planejada |
| Cadastro e login | Identificar o usuário e iniciar uma sessão. | Planejada |
| Autorização | Permitir que cada pessoa altere apenas seu catálogo e suas tarefas. | Planejada |
| Sessão e logout | Expirar acessos e encerrar sessões de forma controlada. | Planejada |
| Armazenamento de imagens | Guardar as capas geradas fora do disco temporário da Vercel. | Planejada |
| Botão “Criar capa com IA” | Solicitar uma ilustração a partir de título, gênero e sinopse. | Planejada |
| Fila de geração | Processar imagens sem depender da duração de uma requisição web. | Planejada |
| Acompanhamento e recuperação | Mostrar progresso, falhas e opção de tentar novamente. | Planejada |
| Limites de geração | Controlar uso simultâneo, repetição de cliques e orçamento. | Planejada |
| Chaves individuais de API | Permitir que cada usuário configure a própria chave, em uma etapa posterior. | Planejada |

## Fluxo futuro de capa com IA

Este é um esboço de arquitetura e não descreve uma capacidade ativa. A versão pública está bloqueada no frontend e backend: a rota responde 503 sem chamar provedores. Não enviar chaves nem solicitações de geração ao domínio público.

No uso local futuro, o usuário executará o serviço localmente com sua própria chave e será responsável pelos custos que solicitar. A chave permanece no ambiente local controlado pelo usuário; o browser pode falar com o backend local, mas a chave e os pedidos não podem ser retransmitidos pelo servidor público. Enquanto a integração local não existir, o recurso também não estará disponível localmente.

Quando autorizada e disponível, a sequência local planejada é: usuário seleciona uma mídia, o adapter local valida o arquivo/cota e pede uma edição ao provedor escolhido pelo usuário; a prévia é aplicada apenas após confirmação. A capa atual deve permanecer se houver falha. Não executar processamento em fila pública nem armazenar chaves de usuário na nuvem.
## Serviço de IA e uso de chaves

A API de imagens da OpenAI é uma possibilidade de provedor para um futuro adapter local e, muito adiante, uma integração administrativa separada. Nenhum modelo, credencial, conta paga ou chamada de API está configurado nesta branch. O usuário da execução local será responsável pelos custos das imagens que solicitar usando a própria conta/chave.

Uma chave pessoal só poderá ser configurada no ambiente local do usuário, nunca enviada ao domínio público, solicitada pela interface online, armazenada no banco da aplicação pública ou gravada no Git/logs. A documentação e exemplos devem usar valores vazios/fictícios. O adapter administrativo futuro permanecerá desativado por padrão e só pode ser habilitado após decisão explícita sobre orçamento e menor privilégio.

A chave local requer um mecanismo de configuração local explícito e seguro quando a funcionalidade for implementada. O arquivo de segredo não será versionado; o Compose publicado não encaminhará essa chave ao serviço online nem a containers públicos. Nenhum segredo real ou integração foi criado nesta etapa.
## Esboço em Python: solicitar e acompanhar geração

**Exemplo conceitual, não executável como está.** Funções de autenticação, acesso ao banco e fila ainda precisam ser implementadas. Este bloco não deve substituir a API atual antes de existir essa infraestrutura.

```python
from fastapi import Depends, FastAPI

app = FastAPI()


@app.post("/midias/{midia_id}/capa-ia", status_code=202)
def solicitar_capa(
    midia_id: int,
    usuario=Depends(obter_usuario_autenticado),
):
    # Consultar pelo ID e pelo proprietário evita acesso ao catálogo de terceiros.
    midia = buscar_midia_do_usuario(midia_id, usuario.id)
    verificar_permissao_para_ia(usuario)
    verificar_cota_e_tarefa_em_andamento(usuario.id, midia.id)

    # Registrar a tarefa e reservar a cota de forma consistente no servidor.
    tarefa = registrar_e_enfileirar_geracao(
        midia_id=midia.id,
        usuario_id=usuario.id,
    )
    return {"tarefa_id": tarefa.id, "status": "aguardando"}


@app.get("/tarefas/{tarefa_id}")
def consultar_tarefa(
    tarefa_id: str,
    usuario=Depends(obter_usuario_autenticado),
):
    tarefa = buscar_tarefa_do_usuario(tarefa_id, usuario.id)
    return {
        "status": tarefa.status,
        "imagem_url": tarefa.imagem_url,
        "mensagem": tarefa.mensagem_publica,
    }
```

A identificação do usuário deve vir da sessão validada pelo servidor, nunca de um `usuario_id` enviado livremente pelo navegador. Além dessa rota de IA, as rotas existentes de criação, atualização e exclusão também precisarão verificar o proprietário.

## Esboço em Python: processo de geração

**Pseudocódigo de um worker separado da requisição web.** A fila deve ser durável; iniciar uma tarefa somente na memória da função web não garante que ela termine na Vercel.

```python
def processar_geracao(tarefa_id: str):
    tarefa = carregar_e_reservar_tarefa(tarefa_id)

    try:
        midia = buscar_midia_do_usuario(
            tarefa.midia_id, tarefa.usuario_id
        )
        marcar_tarefa(tarefa.id, "gerando")
        descricao = montar_descricao_da_capa(midia)

        # A chave é obtida no servidor; ela não vai no conteúdo da fila.
        chave = obter_chave_protegida_para_geracao(tarefa.usuario_id)
        imagem = gerar_imagem_no_provedor(
            chave_api=chave,
            descricao=descricao,
        )

        referencia = salvar_imagem_em_armazenamento_persistente(imagem)
        salvar_resultado_para_aprovacao(tarefa.id, referencia)
        marcar_tarefa(tarefa.id, "concluida")
    except ErroDeGeracao:
        registrar_falha_sem_segredos(tarefa.id)
        marcar_tarefa(tarefa.id, "falhou")
```

Será necessário definir timeout, tentativas limitadas, recuperação de tarefas interrompidas e destino de arquivos gerados que não forem aplicados. Erros exibidos ao visitante não devem revelar chaves nem detalhes internos do provedor.

## PostgreSQL e estrutura dos dados

PostgreSQL é o banco persistente proposto. A configuração atual ainda usa SQLite e `DB_PATH`; apenas criar uma variável `DATABASE_URL` não muda o funcionamento do código existente.

A migração precisará adaptar a criação do engine SQLModel, instalar o driver escolhido para PostgreSQL, configurar conexões para o ambiente de implantação e criar migrações de esquema versionadas, por exemplo com Alembic.

| Entidade planejada | Dados principais |
|---|---|
| Conta | ID, identificação de login única, hash da senha e datas. |
| Mídia | Campos atuais, ID do proprietário e referência da capa aplicada. |
| Tarefa de geração | ID, proprietário, mídia, estado, datas, tentativas e referência do resultado. |
| Credencial do provedor | Proprietário, provedor e segredo protegido ou referência ao serviço de segredos. |

Antes de migrar, planejar como tratar as tabelas existentes e copiar os dados que precisarem ser preservados. Os registros de credenciais demonstrativas não devem virar contas autenticáveis automaticamente.

PostgreSQL guarda os registros e referências; os arquivos das imagens ficam em armazenamento persistente próprio para arquivos. Salvar imagens apenas em `/tmp` não garante sua conservação.

## Autenticação e autorização

- Criar cadastro e login com validação no servidor.
- Armazenar apenas o hash das senhas de contas, com biblioteca apropriada para senhas.
- Escolher sessões ou tokens; para uma sessão em cookie, configurar `HttpOnly`, `Secure`, `SameSite` e proteção contra CSRF conforme o fluxo adotado.
- Implementar expiração, logout e tratamento de tentativas excessivas de login.
- Garantir autorização em todas as operações de mídia, chave e tarefa.
- Adicionar recuperação de conta e confirmação de contato antes de ampliar o uso público, se fizerem parte dos requisitos.

Esconder um botão na interface não substitui a autorização da rota no servidor.

## Configuração futura do ambiente

Os exemplos abaixo são conceituais e a aplicação atual não lê essas variáveis. `LOCAL_IMAGE_API_KEY` destina-se exclusivamente a uma futura execução local, em arquivo ignorado pelo Git ou mecanismo local equivalente. Não definir nem enviar essa variável à Vercel, preview público, GitHub Actions ou banco hospedado.

```dotenv
# Exemplo conceitual local; ainda não consumido pela aplicação
LOCAL_IMAGE_API_KEY=
IMAGE_MODEL=
```

A chave administrativa de eventual serviço futuro será independente da chave pessoal local, mantida em ambiente protegido com menor privilégio e permanecerá ausente/desabilitada até aprovação explícita de orçamento. Nenhuma dessas credenciais está configurada nesta branch. Não existe hoje fluxo de segredo no Docker Compose; isso deverá ser implementado e testado antes de qualquer uso local de IA.
## Ordem sugerida de implementação

1. Concluir e testar o CRUD atual sem degradar o comportamento existente.
2. Definir limites internos e alertas locais, mantendo falha fechada quando o armazenamento gratuito atingir cota.
3. Projetar a execução local via Docker e um Adapter Pattern com adapters local, administrativo futuro e simulado.
4. Implementar primeiro o adapter simulado e testes sem rede; depois, somente se aprovado, a integração local sob chave do usuário.
5. Manter a rota pública permanentemente indisponível enquanto o orçamento do projeto for R$ 0,00.
6. Só avaliar uma conta administrativa da OpenAI após decisão explícita de orçamento; não criar contas ou credenciais nesta fase.
7. Reavaliar planos gratuitos nas documentações oficiais antes de contratar ou implantar qualquer serviço; não habilitar cobranças automáticas.
## Critérios para considerar a versão pronta

- Um visitante sem login não consegue solicitar gerações pagas.
- Um usuário não acessa nem modifica mídias, tarefas ou chaves de outra conta.
- Cliques repetidos não disparam cobranças duplicadas para a mesma solicitação.
- Falhas e timeouts mantêm a capa existente e permitem recuperação controlada.
- Dados e imagens continuam disponíveis após reiniciar ou implantar a aplicação.
- Não há segredos no repositório, nos logs ou nas respostas da API.
- O CRUD e a regra de “Vingadores: Ultimato” continuam funcionando.
- Testes cobrem autenticação, autorização, persistência e o fluxo de geração com provedor simulado; chamadas pagas ficam separadas dos testes automáticos comuns.
- A documentação informa custos, limitações e quais funcionalidades estão efetivamente disponíveis.

## Referências para a implementação

- [API de geração de imagens da OpenAI](https://developers.openai.com/api/docs/guides/image-generation).
- [Segurança no FastAPI](https://fastapi.tiangolo.com/tutorial/security/).
- [Documentação do SQLModel](https://sqlmodel.tiangolo.com/).
- [Documentação do PostgreSQL](https://www.postgresql.org/docs/).
- [Documentação do Alembic](https://alembic.sqlalchemy.org/en/latest/).

O desenvolvimento pode avançar em entregas pequenas. O README deve ser atualizado à medida que cada recurso sair do planejamento e passar a funcionar.


## Qualidade, análise estática e revisão

O trabalho nesta branch seguirá uma sequência inspirada na palestra de Lauren Tan:

1. **Codebase:** entender a estrutura, os padrões e o comportamento já existente.
2. **Static analysis:** executar verificações automáticas compatíveis com o código.
3. **Prose:** manter README e instruções claras e coerentes com o que o código realmente faz.
4. **Human review:** revisar as mudanças, os resultados e as limitações antes de integrar.

As camadas se complementam: análise estática encontra classes de problemas previstas por regras; testes exercitam comportamentos escolhidos; revisão humana avalia contexto, riscos e decisões. Nenhuma delas prova, sozinha, que o sistema está correto. Problemas recorrentes devem virar regras verificáveis ou testes de regressão.

### Ferramentas

| Ferramenta | Uso proposto | Situação nesta branch |
|---|---|---|
| Ruff | Lint e formatação/análise Python. | Planejada; não configurada ainda. |
| ESLint | Análise do JavaScript. O script atual está embutido em `index.html`; separar esse código progressivamente facilita lint e manutenção. | Planejada; não configurada ainda. |
| Semgrep | Regras de segurança e padrões específicos do projeto, adicionadas conforme necessidade. | Planejada; não configurada ainda. |
| Pytest | Testes da API, validação, persistência e regressões do CRUD. | Configurado no projeto; ampliado nesta branch. |
| GitHub Actions | Executar automaticamente pytest e testes Node em push e pull request. | Configurado em `.github/workflows/tests.yml`. |
| SonarQube | Métricas adicionais de qualidade e manutenção quando o projeto justificar essa infraestrutura. | Opcional para etapa posterior. |

Ruff e ESLint não entendem automaticamente todas as regras de negócio. Semgrep depende das regras e dos padrões que conseguir reconhecer. Testes cobrem apenas cenários escritos, e CI apenas automatiza os comandos configurados. SonarQube pode acrescentar métricas, mas não substitui testes, análise de segurança ou revisão humana.

### Cobertura testada e planejada

Os testes atuais do CRUD verificam criação, listagem, busca por ID, edição, exclusão, filtros, paginação, validações, respostas 404, persistência no banco SQLite temporário e a regra de “Vingadores: Ultimato” (criação condicional, ausência de duplicatas em chamadas sequenciais e preservação/preenchimento da capa). Os testes das capas continuam cobrindo geração SVG e tratamento de URLs/imagens no navegador.

Continuam **planejados, não implementados nem testados**: cadastro/login de contas reais, sessão/logout, autorização e isolamento entre proprietários, migração e persistência PostgreSQL, armazenamento durável de imagens, fila e recuperação de tarefas, cotas/idempotência, falhas e timeouts do provedor, proteção de segredos e geração com provedor simulado. Quando essas funcionalidades forem desenvolvidas, seus testes devem usar serviços simulados e nunca efetuar chamadas pagas nos testes comuns.

## Política de custos e limites dos provedores

**Orçamento operacional aprovado: R$ 0,00.** Priorizar serviços gratuitos e ferramentas de código aberto. Não contratar planos pagos, iniciar testes gratuitos que exijam pagamento posterior, adicionar método de pagamento, habilitar recarga automática ou permitir uso sob demanda. Se uma cota acabar, a função deve ficar temporariamente indisponível até a próxima janela gratuita ou até uma decisão explícita de orçamento. Não migrar automaticamente para plano pago.

Os limites gratuitos são cotas externas sujeitas a alteração. Conferir os links oficiais antes de adotar ou publicar uma arquitetura; números abaixo verificados em **12/12/2026** e devem ser revalidados antes de configurar os serviços.

| Serviço/plano gratuito | Limites oficiais consultados | Efeito no projeto |
|---|---|---|
| Vercel Hobby | Limites mensais incluem 100 GB de transferência rápida, 1 milhão de requisições CDN e 1 milhão de invocações de funções; o limite da função também inclui 4 horas de CPU ativa e 360 GB-hora de memória provisionada. Ao exceder vários limites, o recurso pode ficar pausado até a janela de reinício. | Usar apenas dentro das cotas Hobby; não migrar para Pro nem ativar consumo adicional. Este plano não garante disponibilidade contínua sem limites. |
| Neon Postgres Free | 100 CU-horas por projeto/mês, 1 GB de armazenamento PostgreSQL por projeto, 5 GB de transferência de rede por projeto, até 2 CU e 10 branches por projeto. Ao atingir CU-horas ou transferência, o compute é suspenso até o próximo período; acima do limite de armazenamento, gravações que aumentem o banco falham. | Se a cota for atingida, pausar escrita ou tornar o recurso temporariamente indisponível. Não atualizar o plano automaticamente. Neon também oferece produtos separados; não ativar AI Gateway, Object Storage ou Functions pagos/creditados. |
| Vercel Blob em Hobby | Inclui 1 GB/mês de armazenamento médio, 10 mil operações simples/mês, 2 mil operações avançadas/mês e 10 GB de transferência Blob/mês. As cotas Hobby são compartilhadas com serviços Vercel relevantes; ao excedê-las, o Blob deixa de ficar acessível por até 30 dias, sem cobrança adicional de uso no Hobby. | O uso fica condicionado às cotas gratuitas e poderá falhar temporariamente. Não habilitar Pro ou uso adicional para restaurar o serviço. O limite interno de 200 KB por capa não é cota do provedor. |

Referências oficiais: [limites do Vercel Hobby](https://vercel.com/docs/plans/hobby), [preços e limites do Vercel Blob](https://vercel.com/docs/vercel-blob/usage-and-pricing), [preços e cotas Neon](https://neon.com/pricing). A existência de uma camada gratuita não torna todo uso ilimitado nem garante que preços e condições permaneçam iguais.

### Limites internos propostos

Estes são parâmetros de produto para planejar e testar; **não são quotas oficiais** de Vercel, Neon ou OpenAI, nem estão implementados nesta versão:

| Limite interno | Proposta | Situação |
|---|---:|---|
| Contas reais | 50 contas | Planejado |
| Mídias por usuário | 100 mídias | Planejado |
| Arquivo de capa | Até 200 KB por capa armazenada | Planejado |
| Alternativas | Uma capa alternativa por mídia | Planejado |
| Processamento de imagem | Até 5 por usuário por dia quando o serviço estiver disponível | Planejado |
| Chamadas a APIs pagas na versão pública | 0 | Regra de produto; bloqueio público implementado |

### Capas com IA: versão local e versão pública

- **Local:** está planejado permitir que o próprio usuário configure sua chave no ambiente local protegido por ele, reaproveitando o Docker Compose. A chave não deve entrar no Git, no navegador em páginas públicas, nos logs ou em qualquer solicitação ao domínio público. O backend local deverá fazer a chamada ao provedor; o usuário é responsável pelos custos que solicitar diretamente. Nenhuma chave real ou integração local foi configurada nesta branch.
- **Online:** a interface exibe **“Melhorar capa com IA”** desabilitado e informa a restrição de orçamento. A rota pública `POST /midias/{midia_id}/capa-ia` responde indisponível sem chamar provedor, inclusive quando chamada diretamente. A versão pública não coleta chaves pessoais e não realiza chamadas pagas. Essa proteção no servidor é independente do botão desabilitado.
- **Conta administrativa futura:** uma conta de serviço OpenAI é somente uma possibilidade futura, permanece desabilitada e não tem credencial configurada. Qualquer habilitação exige decisão explícita sobre orçamento; não faz parte do orçamento atual de R$ 0,00.

### Arquitetura futura de provedores

Quando a geração for desenvolvida, aplicar o **Adapter Pattern**: uma interface pequena para gerar/editar capa, com implementações separadas para execução local, integração administrativa futura e provedor falso dos testes. Regras de catálogo, validação, autorização, cotas e armazenamento permanecem no domínio da aplicação, sem depender de SDK de um provedor específico. A versão online pública deve usar o bloqueio/indisponibilidade ou um adapter simulado, nunca o adapter pago. Usar o princípio do menor privilégio para qualquer credencial futura.

## Qualidade e segurança: requisitos adicionais

Manter a sequência **Codebase → Static Analysis → Prose → Human Review**, como camadas complementares. Ruff, ESLint e Semgrep continuam planejados; pytest e GitHub Actions estão configurados; SonarQube permanece complementar e futuro. Uma falha/limite gratuito deve levar a indisponibilidade temporária, nunca a uma cobrança automática.

O teste da rota pública deve enviar uma requisição HTTP direta e confirmar resposta de indisponibilidade e zero chamadas ao adapter. O teste não deve possuir chave real nem acessar rede ou serviço pago.
