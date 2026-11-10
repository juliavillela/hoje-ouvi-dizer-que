---
description:
created: 2026-11-08
modified:
draft: true
---
## Estrutura
- Como deve ser a estrutura do repo para incluir, fora do vault, uma pasta `scripts` (ou semelhante) que roda scripts em python modificando, verificando arquivos do vault (pasta `content`)?
	- provavelmente seria importante ter um .venv específico para essa parte em python da aplicação. Não sei como estruturar os arquivos de forma organizada. 
- seria interessante ter um arquivo como `constants.py` em que nome de pastas, prefixo de arquivos, etc estivesse estabelecido em código. Isso facilita a manutenção dos scripts mediante alteração de nomeclatura (seria só atualizar no mesmo arquivo de constantes)
## Automatizações

### Remover fundo branco de certas imagens:
imagens de avatar em `perfis-e-plataformas` são prints que eu tiro do instagram manualmente. Seria positivo ter um script provavelmente usando pillow, que removesse o fundo branco, fizesse o crop correto da imagem (apenas incluindo recorte sem fundo branco); e padronizasse para um tamanho específico.

### Reduzir tamanho dos arquivos salvos em `anexos`.
Esse vault tende a acumular mts prints. seria bom pensar em uma estratégia para manter o tamanho dos arquivos o menor possível, evitando sobrecarregar o repo no github.

### Scraping de notícias
ainda estou em dúvida sobre essa aqui. Pode ser útil, para assuntos sensíveis, guardar o scraping das notícias citadas direto do site. Entretanto, esse é um conteúdo que não pode ser publicado na íntegra. E pode gerar arquivos demais à toa. Talvez seja positivo criar o script, mas aciona-lo de forma direcionada e não em varredura completa do vault.
Uma outra opção seria automatizar o scraping para archive online e aí linkar o archive.

### scraping de instituições
para instiuições públicas (ministérios, tribunais) pode ser útil. Não é prioridade.
### páginas de pessoas geradas por script (nomeclatura @Nome):
Para cada pessoa citada em artigos existentes, identificado pelo padrão [[@Nome da Pessoa]], deve ser criada a página corresponde em pessoas. Essa página deve ser preenchida exclusivamente com scraping de APIs pré-aprovadas, sem geração de texto por IA.
- **Fontes**: API wikipedia,  API pública do TSE (no caso de políticos). 
- **Formato**: 
	1. metadados: os campos devem corresponder ao template [[base]], `created` deve ser preenchido com yyyy-mm-dd de acordo com a data do scraping. em acaso de atualização, preencher `modified` no mesmo formato.
	2. foto extraída da wikipedia; ou TSE se não tiver na wikipedia; "foto não encontrada", se não existir nenhum.
	3. `wikipedia`: resumo da wikipedia (a definir formato baseado no formato do json de resposta da API)
	4. `TSE`: resumo extraído do TSE, se houver (a definir formato baseado nos formato do json de resposta da API)

#### visual/template da página: 

imagem inserida

- **nome completo**: nome completo da pessoa
- **categoria**: qual é a ocupação/relevância da pessoa aqui (ex: intelectual / área de estudo; político / cargo ; funcionário público / cargo ; jornalista / especialidade, etc - idealmente de uma lista padronizada de palavras para ser indexável)

> [!quote] Wikipedia
> %%resumo extraído da wikipedia%%

> [!quote] TSE
> %%informações obtidas do tse%%


### Limpeza, padronização e verificação
- Pode ser interessante tipificar em código a estrutura dos arquivos por página. parseando entre campos específicos e obrigatórios.
	- isso possibilitaria verificar de forma automática quais arquivos estão incompletos, gerando possivelmente um `private/pending.md` com o link dos arquivos e o que está faltando/parece suspeito.
- Pode ser interessante ter uma estrutura de migrations para os metadados -> ao invés de mudar um template, altera o código relativo ao template e isso atualizaria tbm todas as páginas que usam o template. (possivelmente necessário adicionar um marcador específico presente toda vez que um template é copiado, isso permitiria identificar os arquivos que usam esse template; outra opção seria vincular `constants.py` cada template a uma página ou prefixo - acho que essa opção é melhor)
- a pasta `acontecimentos/` (que to pensando em renomear para `caderno`) é a que mais vem sofrendo com inconsistência de nomeclatura. Potencial de script de normalização (ex: remover caracteres especias, substituir espaço por `-`;  tudo minúsculo). Nessa pasta seria ok porque ela já tem `title` como metadado que substitui o nome do arquivo na exibição.
- `modified` precisa ser adicionado? daria pra comparar o conteúdo com o que está no remoto do git, teve mudança relevante (critério a definir)? então tá faltando atualizar no modified.