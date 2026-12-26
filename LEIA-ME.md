# ONTERA V5.0 MOBILE — PWA

Aplicativo web instalável, para Android e iPhone, com os módulos completos da versão ONTERA WEB V3.6.4 e compatibilidade com o banco usado pelo DESKTOP CLASSIC V4.1.5.

**O ZIP é o projeto para hospedagem, não um APK.** O aplicativo é instalado pelo endereço HTTPS depois de publicar o servidor. Não substitua os arquivos do WEB ou do Classic por estes arquivos.

## 1. O que está incluído

- Painel financeiro adaptado à tela pequena, com cartões de parcelas, pesquisa e filtros.
- Clientes e credores: cadastro, pesquisa, edição de clientes, documentos e selfies por anexo.
- Empréstimos: pesquisa por nome/CPF/CNPJ, cronograma manual, validação da soma e bloqueio por atraso.
- Consulta de contratos: emissão e download do termo de confissão de dívida, nota promissória e PDF combinado.
- Financeiro: baixas, encargos, descontos, histórico, estornos e controle de caixa.
- Renegociação: novo acordo, vínculo com dívida original e ativação após a confirmação das assinaturas.
- Autentique: solicitar assinaturas, consultar signatários e links, acompanhar documentos.
- Relatórios existentes e exportação Excel.
- Manifesto PWA, ícones Android/iPhone, service worker, aviso offline e instruções para instalação.
- Servidor Docker (Streamlit interno + Nginx); configuração para um serviço Render separado.

O modelo de contrato é o mesmo utilizado no desenvolvimento do WEB/Classic, inclusive as últimas exclusões de texto solicitadas. Se você alterou o arquivo modelo.docx manualmente na sua instalação, mantenha uma cópia e use o seu modelo atualizado, com os mesmos campos.

## 2. Antes de publicar

1. Faça backup do seu banco PostgreSQL/Supabase e mantenha WEB e Classic nas versões indicadas.
2. Tenha acesso às configurações atuais do WEB: DATABASE_URL, ADMIN_PASSWORD e AUTENTIQUE_API_TOKEN.
3. O Mobile utiliza o MESMO DATABASE_URL. Não crie outro banco para a operação real. Se possível, teste a publicação primeiro em uma cópia de homologação sem dados pessoais.
4. Nunca inclua a URI com senha, tokens, arquivos de secrets ou dados de clientes no GitHub.
5. Use uma senha de acesso forte. O Mobile mantém o usuário ADMIN e a senha definida no servidor. A V5.0 não introduz contas individuais, permissões por operador nem autenticação multifator. O bloqueio temporário de tentativas nesta versão é compartilhado pelo processo do Mobile.

## 3. Publicar o PWA (opção Render)

O serviço usa Docker e precisa de HTTPS e WebSocket. O arquivo render.yaml prepara um novo serviço de TESTE no Render. O plano gratuito tem limitações de recursos e pode suspender o serviço por inatividade; não é recomendado pelo provedor para produção. Para utilizar com dados financeiros reais, escolha infraestrutura adequada e revise a segurança. Você pode também hospedar este mesmo Docker em outro serviço compatível com HTTPS, processos persistentes e WebSocket.

### A. GitHub

1. Extraia o ZIP no computador.
2. Crie um novo repositório PRIVADO, por exemplo ontera-mobile-v5.
3. Faça upload de todos os arquivos e pastas extraídos na raiz do repositório (app.py, Dockerfile, run_server.py, nginx.conf.template, requirements.txt, modelo.docx, mobile.css, render.yaml, pwa/ e .streamlit/).
   - No GitHub, confira especialmente se a pasta .streamlit contém config.toml.
   - Os arquivos .gitignore e .dockerignore também devem ser mantidos.
4. Salve (Commit changes). NÃO altere seu repositório WEB atual.

### B. Render

1. Acesse https://dashboard.render.com/ e entre na sua conta.
2. Escolha New > Blueprint e conecte o novo repositório GitHub. A definição render.yaml cria apenas um novo serviço web Docker.
   - Alternativa: New > Web Service, selecione o repositório, runtime Docker, Health Check Path /healthz.
3. Configure as variáveis de ambiente no painel do serviço, não no GitHub:
   - DATABASE_URL: copie o valor exato que já funciona no seu WEB (sem as aspas do TOML).
   - ADMIN_PASSWORD: a senha de acesso desejada. Para usar a mesma senha, copie a atual.
   - AUTENTIQUE_API_TOKEN: copie o token que já está funcionando no WEB.
   - PORT: Render define automaticamente; não precisa alterar.
4. Aguarde a compilação e o status de execução. Abra a URL HTTPS que aparecer no painel.
5. Entre como ADMIN. Verifique que o painel e uma consulta de cliente existente exibem os mesmos dados do WEB/Classic. Se o banco estiver vazio ou diferente, confira a configuração antes de cadastrar qualquer registro.
6. A rota /healthz verifica a disponibilidade do servidor Streamlit. O teste de acesso ao dashboard é que confirma a conexão real com o banco.

A aplicação usa a mesma estrutura PostgreSQL, com as migrações compatíveis que já existiam. Não há importação, duplicação de clientes, nova base de produção ou migração destrutiva.

## 4. Instalar no celular

Depois de a URL HTTPS funcionar:

**Android — Chrome**
1. Abra o endereço do Mobile.
2. No menu do navegador, escolha instalar o aplicativo ou adicioná-lo à tela inicial.
3. Confirme a instalação/criação do atalho.

**iPhone — Safari**
1. Abra o endereço no Safari.
2. Toque no botão Compartilhar.
3. Escolha Adicionar à Tela de Início.
4. Se aparecer a opção Abrir como App da Web, habilite-a e confirme Adicionar.

O navegador e o sistema operacional controlam os nomes e a disponibilidade do menu de instalação. O aplicativo abrirá pelo ícone ONTERA; não é necessário publicar nas lojas.

## 5. Como funciona a atualização compartilhada

- Os clientes, contratos, parcelas, documentos, baixas e acordos são gravados diretamente no PostgreSQL central. Quando uma transação é confirmada, ela fica disponível para qualquer versão.
- O painel Mobile consulta o banco a cada 30 segundos enquanto a sessão e a tela estão abertas; as abas de assinatura/renegociação mantêm a consulta periódica do Autentique a cada 3 minutos, como no WEB.
- Em outras telas, toque em ATUALIZAR ou reabra o módulo para buscar o estado atual. Não há recarregamento global automático enquanto você está preenchendo um formulário.
- O WEB e o Classic mantêm seu comportamento atual de atualização; não precisam ser substituídos pelo Mobile.
- O Mobile depende de internet. Sem conexão, exibe aviso; o service worker guarda apenas ícones e a página pública offline. Não grava pagamentos offline, não guarda cópia da base nem armazena PDFs no cache do PWA.
- Arquivos baixados manualmente podem ficar nos downloads do aparelho. Proteja-os. Para compartilhar um PDF, baixe-o e use o recurso de compartilhamento do celular.
- Ainda não há notificações push, assinaturas em segundo plano com o app fechado, nem sincronização instantânea por eventos entre telas.
- Se houver queda durante uma gravação, confirme o registro no sistema antes de tentar de novo.

## 6. Teste local opcional (Docker)

Para testar no próprio computador antes de publicar, instale Docker e abra um terminal na pasta extraída. Crie um arquivo .env apenas localmente a partir do .env.example, preenchendo as configurações do ambiente de teste. Não faça commit do .env.

    docker build -t ontera-mobile .
    docker run --rm --env-file .env -p 127.0.0.1:8080:8080 ontera-mobile

Abra http://localhost:8080 no próprio computador. O acesso de celulares fora dele é pelo endereço HTTPS de hospedagem. A execução direta com streamlit run app.py é apenas para desenvolvimento; não serve o manifesto/service worker do PWA.

## 7. Validação realizada

Foram conferidos:
- Sintaxe Python e JavaScript.
- Compatibilidade das funções compartilhadas, SQL de renegociação, filtros e modelo de PDF.
- Simulações de busca por nome/CPF/CNPJ nos módulos; seleção de homônimos; emissão de empréstimo, bloqueio por atraso, validação de saldo e limpeza.
- Autenticação, limite de tentativas, navegação, cálculo dos cartões e escape de dados em HTML.
- Geração de PDFs com dados fictícios e posição das assinaturas no documento combinado.
- Manifesto, ícones, configuração do servidor e teste simulado do cache isolado do service worker.

Limitações: este ambiente não tinha Docker/Nginx operacional, Streamlit nem o banco de produção. Por isso não foi possível executar a imagem completa, confirmar a URL real, verificar visualmente em Android/iPhone ou realizar a integração real com PostgreSQL/Autentique. Faça esse teste antes de colocar em uso. Não houve alteração no banco de produção ou nas versões WEB/Classic.

Referências oficiais:
- Hospedagem Render: https://render.com/docs/web-services
- Configuração de variáveis: https://render.com/docs/configure-environment-variables
- Limitações do plano gratuito: https://render.com/docs/free
- Aplicativos web no Chrome: https://support.google.com/chrome/answer/9658361
- iPhone: https://support.apple.com/guide/iphone/iphea86e5236/ios
