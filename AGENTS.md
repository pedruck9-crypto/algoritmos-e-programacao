# Instruções para agentes

Estas regras se aplicam a todo o repositório. Antes de editar, leia o README, o código relacionado, os testes e o `pyproject.toml`.

## Escopo e preservação

- Preserve o CRUD existente e suas rotas e contratos, salvo pedido explícito e testes que documentem a mudança.
- Trate “Vingadores: Ultimato” conforme o comportamento real: a regra atual cria o registro quando já existe ao menos uma credencial demonstrativa e uma mídia; a inicialização preenche a imagem ausente sem substituir imagem personalizada. Consulte `db.py` e os testes antes de mudar essa regra.
- Não transforme planejamento do README em alegação de funcionalidade implementada. Autenticação, autorização por proprietário, PostgreSQL, armazenamento durável, filas, cotas e chamadas de IA só são implementados quando houver código e testes correspondentes.
- Faça mudanças pequenas, modulares e compatíveis com o padrão atual. Evite dependências e infraestrutura sem benefício demonstrável para o escopo.
- Não sobrescreva trabalho existente. Confira a branch e as alterações pendentes antes de editar; publique somente na branch explicitamente autorizada.

## Segurança

- Nunca adicione tokens, senhas, chaves de API, dados pessoais ou segredos a código, testes, documentação, logs ou commits.
- Não faça chamadas pagas ou de rede para provedores de IA nos testes. Use um provedor simulado; testes comuns devem ser determinísticos e sem custo.
- Não afirme que credenciais demonstrativas autenticam usuários: hoje elas não criam login nem protegem rotas.
- Para mudanças futuras de autenticação, derive identidade no servidor, verifique propriedade no servidor e teste acesso entre contas. Ocultar controles na interface não é autorização.
- Não registre segredos ou detalhes internos em erros voltados ao usuário.
- Não solicitar chaves pessoais da OpenAI na versão pública sem autorização contratual.
-Utilizar contas de serviço com o princípio do menor privilégio (Least Privilege).
-Manter credenciais exclusivamente no ambiente protegido do servidor.
-Separar a implementação da IA das regras de negócio do CRUD.
-Permitir a substituição do provedor de imagens.
-Utilizar provedores simulados nos testes automatizados.
-Verificar os termos de uso antes de integrar novos provedores.
-Não utilizar tokens de autenticação como credenciais de geração sem suporte oficial.

## Verificação e revisão

- Ao mudar comportamento, acrescente testes de regressão que falhem antes da correção e passem depois; isole o banco com arquivo temporário.
- Mantenha testes separados por responsabilidade e use nomes que descrevam o comportamento observado.
- Diferencie checks configurados e executados de ferramentas apenas planejadas; informe limitações e resultados reais.
- Análise estática complementa testes e revisão humana; não prova ausência de defeitos.
- Toda mudança exige revisão humana antes de ser considerada pronta. Confira diff, documentação, segurança e compatibilidade antes de publicar.
 ## Política de custos do projeto

- O orçamento operacional atual é de R$ 0,00.
- Priorizar ferramentas e serviços gratuitos.
- Não contratar serviços pagos sem autorização
  expressa do proprietário do projeto.
- Não habilitar recargas automáticas.
- Não realizar chamadas pagas durante os testes.
- Utilizar um provedor simulado de IA na versão
  online pública.
- Manter a integração com APIs pagas desabilitada
  por padrão.
- Permitir credenciais próprias apenas no ambiente
  local controlado pelo usuário.
- Verificar os limites dos planos gratuitos.
- Impedir operações pagas não autorizadas.
- Documentar qualquer possível custo futuro.
