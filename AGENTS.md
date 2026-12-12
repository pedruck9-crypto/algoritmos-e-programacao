# Instruções para agentes

Leia o README, o código relevante, os testes e o `pyproject.toml` antes de alterar o projeto. Verifique a branch remota e preserve alterações existentes.

## Preservar o projeto

- Preserve as rotas, contratos e comportamento do CRUD existente salvo pedido explícito e testes que documentem a mudança.
- Preserve a regra atual de “Vingadores: Ultimato”: criação condicional e preenchimento da imagem ausente sem substituir uma capa personalizada; confira `db.py` e os testes.
- Não transforme planos em afirmações de recursos implementados. Identifique claramente cada capacidade como implementada, parcialmente implementada ou planejada.
- Prefira mudanças pequenas, modulares e testáveis; evite dependências e serviços desnecessários.

## Política financeira

- O orçamento operacional é **R$ 0,00**. Priorize serviços gratuitos e ferramentas abertas.
- Não contrate serviços pagos, não adicione cartão, não habilite recarga automática, trials com risco de conversão ou consumo sob demanda sem autorização explícita do proprietário.
- Se uma quota gratuita acabar, falhe de forma segura e deixe o recurso temporariamente indisponível; não faça upgrade automático.
- Diferencie as cotas internas propostas das cotas publicadas pelos provedores e verifique a documentação oficial vigente antes de modificar a arquitetura.

## IA, credenciais e segurança

- A geração pública de imagens deve permanecer desabilitada no frontend **e** bloqueada no backend. Requisições diretas à rota também precisam retornar indisponibilidade sem chamar provedor.
- Não colete chaves pessoais de API na versão pública. Nunca encaminhe uma chave pessoal para o servidor público.
- A geração local com chave própria é futura: manter a chave somente no ambiente local controlado pelo usuário (por exemplo, configuração local ignorada pelo Git/Docker local). Avisar que o usuário assume os custos das chamadas locais que solicitar.
- Uma conta de serviço administrativa é futura e desabilitada. Não criar conta, adicionar credenciais ou ativar integração paga sem autorização e decisão de orçamento explícitas.
- Nunca grave segredos em código, documentação, commits, testes, imagens, logs ou respostas.
- Use o princípio do menor privilégio. Não confunda senha de usuário, token de sessão e chave de API.
- Separe o domínio do CRUD de provedores com o Adapter Pattern. Preveja adapters local, administrativo futuro e simulado; testes usam exclusivamente o simulado e sem rede/custos.
- Não trate botão oculto/desabilitado como autorização ou bloqueio suficiente: impor a política no servidor.

## Limites internos propostos

Não são quotas de provedor nem capacidades já existentes: até 50 contas, 100 mídias por usuário, 200 KB por capa armazenada, uma capa alternativa por mídia e até cinco processamentos por usuário por dia quando disponíveis. A versão pública tem limite de zero chamadas a APIs pagas.

## Qualidade e revisão

- Preserve a metodologia Codebase → Static Analysis → Prose → Human Review; as camadas se complementam.
- Ruff, ESLint e Semgrep seguem planejados até que estejam efetivamente configurados. Pytest e GitHub Actions estão configurados. SonarQube é complementar e futuro.
- Ao alterar comportamento, acrescente testes de regressão, isole o SQLite em arquivo temporário e execute os checks disponíveis.
- Para a rota pública de geração, teste requisição HTTP direta, estado indisponível e zero chamadas ao adapter. Não use rede nem chave real.
- Revise diff, segurança, documentação e resultados antes de publicar. Não afirme cobertura ou sucesso que não tenha sido verificado.
- Publique somente na branch explicitamente autorizada; nunca altere `main` para concluir esse trabalho.
