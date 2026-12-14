# BOT BY GUH
### Tecnologia, entretenimento e inteligência em um único lugar.

**Bot By GUH** é um projeto desenvolvido em Python para Discord, criado para reunir diferentes experiências e ferramentas em um único bot.

Com uma estrutura modular, o projeto combina entretenimento, inteligência artificial, interação entre membros, sistemas administrativos e integração com serviços externos.

Mais do que um bot de comandos, sua proposta é oferecer uma plataforma expansível, na qual diferentes funcionalidades trabalham em conjunto para tornar os servidores mais interativos, organizados e dinâmicos.

---

# 1. VISÃO GERAL

O Bot By GUH foi desenvolvido utilizando Python e a biblioteca discord.py.

Sua arquitetura é dividida em módulos independentes, organizados por finalidade. Essa abordagem facilita a manutenção do código, a identificação de problemas e a implementação de novas funcionalidades.

O projeto possui diferentes categorias:

- Jogos e entretenimento.
- Inteligência artificial.
- Sistemas sociais.
- Administração e gerenciamento.
- Consultas meteorológicas.
- Recursos de mídia.
- Economia e sistemas interativos.

Cada categoria possui seus próprios arquivos e responsabilidades, permitindo que o projeto continue crescendo sem concentrar toda a lógica em um único arquivo.

---

# 2. FUNCIONALIDADES

## 2.1. Jogos e entretenimento

O entretenimento é uma das principais áreas do Bot By GUH.

O projeto possui diversos módulos de jogos e atividades interativas para os membros do servidor.

**Jogos disponíveis na estrutura do projeto:**

- **Mímica:** módulo de entretenimento baseado em interpretação e interação.
- **Quiz:** sistema de perguntas e respostas.
- **Desenho:** atividade interativa relacionada a desenhos.
- **Jogo da Velha:** jogo clássico para interação entre participantes.
- **Quem Sou Eu?:** atividade de descoberta e adivinhação.
- **Adivinhar:** módulo de desafios de adivinhação.
- **Forca:** jogo clássico de palavras.
- **Detetive:** módulo de investigação e dedução.
- **Portal:** sistema de jogo identificado na estrutura do projeto.
- **Tribunal:** módulo de interação temática.
- **Tradutor do Caos:** recurso de entretenimento e transformação de mensagens.
- **Calcular:** módulo de desafios ou operações matemáticas.
- **Mestre Mandou:** atividade interativa baseada em comandos e desafios.

A proposta dessa categoria é proporcionar atividades variadas, incentivando a participação e a interação dos membros.

## 2.2. Inteligência artificial

O Bot By GUH possui integração com a OpenRouter, permitindo conectar o Discord a modelos de inteligência artificial.

A integração utiliza requisições HTTP para enviar mensagens ao serviço e receber respostas.

O código possui diferentes experiências de interação:

- **Chat:** conversa com inteligência artificial.
- **GUH TOTAL:** experiência de resposta baseada em uma configuração específica de sistema.
- **Resenha:** interação voltada ao entretenimento e à criatividade.
- **Investigar:** organização e análise de relatos e informações fornecidas pelo usuário.

As respostas são processadas utilizando execução em uma thread separada, por meio de `asyncio.to_thread`, evitando bloquear diretamente o fluxo assíncrono do bot durante as requisições.

**Serviço integrado:** OpenRouter.

É necessário possuir uma chave de API válida e configurar o acesso ao modelo utilizado.

## 2.3. Sistema meteorológico

O projeto possui integração com a OpenWeather API para consultar informações meteorológicas.

O sistema realiza uma consulta de localização e, posteriormente, utiliza as coordenadas encontradas para obter as informações do clima.

Entre os dados apresentados estão:

- Temperatura atual.
- Sensação térmica.
- Condição meteorológica.
- Umidade relativa do ar.
- Velocidade do vento.
- País e localização.
- Horário da atualização.

As informações são organizadas em uma resposta para facilitar a leitura dentro do Discord.

**Serviço integrado:** OpenWeather.

## 2.4. Sistemas sociais

O projeto também possui módulos destinados à interação social entre os participantes.

Entre eles:

- **Confissão:** módulo social de confissões.
- **Vibe:** módulo voltado à interação entre membros.

Esses recursos ampliam as possibilidades de participação dentro do servidor.

## 2.5. Administração e gerenciamento

A estrutura também conta com módulos administrativos e ferramentas de organização.

Os módulos identificados são:

- **Ajuda:** sistema de apresentação e consulta dos comandos.
- **Perfil:** módulo de informações e interação com perfis.
- **Status:** ferramenta relacionada ao estado do bot.
- **Anunciar:** módulo de anúncios.
- **Sugerir:** sistema de sugestões.
- **Logs:** módulo de registros e acompanhamento de atividades.

A finalidade dessa categoria é centralizar ferramentas que auxiliam na administração e no acompanhamento do servidor.

## 2.6. Economia e sistemas interativos

O projeto possui módulos adicionais relacionados a economia, comércio e interação.

Entre os arquivos identificados na estrutura:

- Leilão.
- Economia.
- Loja.
- Mercado.
- Interações.
- Arcade.

Esses módulos ampliam a estrutura do bot com sistemas de participação e recursos internos.

O funcionamento específico, as regras e as permissões de cada sistema devem ser consultados em seus respectivos módulos.

## 2.7. Sistema de mídia

O projeto possui um módulo dedicado a recursos de mídia:

- `media.baixar`

Esse módulo pode depender de ferramentas externas e configurações adicionais, incluindo FFmpeg, conforme o recurso utilizado.

---

# 3. TECNOLOGIAS E INTEGRAÇÕES

O projeto utiliza diferentes tecnologias para executar suas funcionalidades.

| Tecnologia | Finalidade |
|---|---|
| Python | Linguagem principal do projeto. |
| discord.py | Comunicação e integração com a plataforma Discord. |
| OpenRouter | Integração com modelos de inteligência artificial. |
| OpenWeather API | Consultas meteorológicas. |
| Requests | Realização de requisições HTTP. |
| Python Dotenv | Leitura de variáveis de ambiente. |
| Asyncio | Gerenciamento de operações assíncronas. |
| FFmpeg | Suporte a determinados recursos de mídia. |

Cada tecnologia possui uma responsabilidade dentro da arquitetura do projeto.

---

# 4. ARQUITETURA E ORGANIZAÇÃO

O projeto utiliza uma organização modular.

O arquivo principal, `bot.py`, é responsável por inicializar o bot, configurar os intents, carregar as extensões e sincronizar os comandos de aplicação.

As funcionalidades são distribuídas entre diferentes diretórios.

```text
BOT BY GUH/
│
├── bot.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
├── install.py
├── start.py
│
├── games/
│   ├── mimica.py
│   ├── quiz.py
│   ├── desenho.py
│   ├── jogodavelha.py
│   ├── quemsoueu.py
│   ├── adivinhar.py
│   ├── forca.py
│   ├── detetive.py
│   ├── portal.py
│   ├── tribunal.py
│   ├── tradutor_caos.py
│   ├── calcular.py
│   ├── mestre_mandou.py
│   ├── leilao.py
│   ├── economia.py
│   ├── loja.py
│   ├── mercado.py
│   ├── interacoes.py
│   └── arcade.py
│
├── media/
│   └── baixar.py
│
├── social/
│   ├── confissao.py
│   └── vibe.py
│
└── sistemas/
    ├── ajuda.py
    ├── perfil.py
    ├── status.py
    ├── anunciar.py
    ├── sugerir.py
    └── logs.py
```

**Responsabilidades dos principais arquivos:**

- `bot.py`: inicialização, configuração dos intents, carregamento dos módulos e integração das funcionalidades principais.
- `config.py`: leitura e validação das credenciais utilizadas pelo projeto.
- `requirements.txt`: lista de dependências Python necessárias.
- `.env.example`: modelo das variáveis de ambiente necessárias.
- `.gitignore`: define arquivos e pastas que não devem ser enviados ao Git.
- `install.py`: instalador do ambiente, quando disponibilizado na distribuição.
- `start.py`: inicializador do bot, quando disponibilizado na distribuição.
- `games/`: módulos de jogos e entretenimento.
- `media/`: recursos relacionados a mídia.
- `social/`: funcionalidades sociais.
- `sistemas/`: ferramentas administrativas e utilitárias.

A estrutura apresentada serve como referência. Arquivos auxiliares e dados locais podem existir além dos listados.

---

# 5. INSTALAÇÃO E CONFIGURAÇÃO

Para executar o Bot By GUH, é necessário preparar o ambiente Python e configurar as credenciais dos serviços utilizados.

## 5.1. Requisitos

Requisitos recomendados:

- Windows 10 ou superior.
- Python 3.12.
- Conexão com a internet.
- Conta Discord.
- Aplicação de bot criada no Discord Developer Portal.
- Credenciais próprias da OpenRouter.
- Credenciais próprias da OpenWeather.
- FFmpeg, quando necessário para os recursos de mídia.

## 5.2. Baixando o projeto

O repositório pode ser acessado pelo GitHub:

https://github.com/soguuh/Bot-resenha-BY-GUH

Existem duas maneiras de obter o código:

**Opção 1 — Download ZIP**

1. Acesse o repositório.
2. Clique em Code.
3. Selecione Download ZIP.
4. Extraia os arquivos em uma pasta.

**Opção 2 — Git**

Execute:

```bash
git clone https://github.com/soguuh/Bot-resenha-BY-GUH.git
```

Depois, entre na pasta:

```bash
cd Bot-resenha-BY-GUH
```

## 5.3. Instalando as dependências

Caso o instalador automático esteja presente na versão adquirida:

```bash
python install.py
```

Se preferir realizar a instalação manualmente:

Crie um ambiente virtual:

```bash
python -m venv .venv
```

Ative o ambiente:

```bash
.venv\Scripts\activate
```

Atualize o instalador de pacotes:

```bash
python -m pip install --upgrade pip
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

O ambiente virtual mantém as dependências do bot separadas de outros projetos Python instalados no computador.

## 5.4. Configurando o arquivo .env

O projeto utiliza variáveis de ambiente para proteger as credenciais.

Na pasta principal, crie um arquivo chamado `.env`.

Adicione:

```env
DISCORD_TOKEN=SEU_TOKEN_DO_DISCORD
OPENROUTER_API_KEY=SUA_CHAVE_OPENROUTER
OPENWEATHER_API_KEY=SUA_CHAVE_OPENWEATHER
```

Substitua os valores de exemplo pelas suas próprias credenciais.

O arquivo `.env` deve permanecer privado e não deve ser publicado no GitHub.

O arquivo `.env.example` serve apenas como modelo de configuração.

## 5.5. Criando o bot no Discord

Para criar uma aplicação:

1. Acesse https://discord.com/developers/applications
2. Crie uma nova aplicação.
3. Acesse a seção Bot.
4. Crie o usuário bot.
5. Gere e configure seu token no arquivo `.env`.
6. Configure os intents necessários.
7. Gere um link de convite.
8. Adicione o bot ao servidor desejado.

O projeto utiliza os seguintes intents privilegiados:

- Message Content Intent.
- Server Members Intent.
- Presence Intent.

Ative os intents necessários no Developer Portal e conceda ao bot somente as permissões exigidas pelas funcionalidades utilizadas.

**Nunca compartilhe seu token do Discord.**

## 5.6. Inicializando o bot

Com as dependências instaladas e as credenciais configuradas, execute:

```bash
python start.py
```

Caso o inicializador não esteja disponível, utilize:

```bash
python bot.py
```

Durante a inicialização, o programa tenta carregar os módulos configurados e sincronizar os comandos de aplicação com o Discord.

---

# 6. SEGURANÇA E PROTEÇÃO DE CREDENCIAIS

A proteção das credenciais é fundamental para o funcionamento seguro do projeto.

O Bot By GUH utiliza três variáveis principais:

- `DISCORD_TOKEN`
- `OPENROUTER_API_KEY`
- `OPENWEATHER_API_KEY`

Cada instalação deve possuir suas próprias credenciais.

O repositório público não deve conter tokens ou chaves reais.

O `.gitignore` protege arquivos locais, como:

- `.env`
- Ambientes virtuais.
- Arquivos temporários Python.
- Bancos de dados locais.
- Logs.
- Arquivos de configuração privados.

O `.env.example` permanece disponível para orientar a configuração de novas instalações.

**Atenção:** o `.gitignore` não remove arquivos que já foram enviados ao GitHub. Se alguma credencial real tiver sido publicada, ela deverá ser revogada e substituída.

---

# 7. SOLUÇÃO DE PROBLEMAS

## O bot não inicia

Verifique:

- Se o Python está instalado corretamente.
- Se as dependências foram instaladas.
- Se o ambiente virtual está ativo, quando aplicável.
- Se o arquivo `.env` está na pasta principal.
- Se as três credenciais estão configuradas.
- Se o arquivo `config.py` está presente.

## Erro relacionado ao token do Discord

Confira se:

- O token foi copiado corretamente.
- Não existem espaços desnecessários.
- O token continua válido.
- A variável `DISCORD_TOKEN` está configurada corretamente.

Se necessário, gere um novo token no Developer Portal.

## Erro na OpenRouter

Confira:

- A validade da chave de API.
- A disponibilidade do modelo selecionado.
- Os limites de utilização da conta.
- A conexão com a internet.

## Erro na OpenWeather

Confira se a chave está correta e se o serviço está disponível.

## Erro ao carregar módulos

Verifique se os arquivos existem nos