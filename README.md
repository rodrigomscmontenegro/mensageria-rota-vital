# Rota Vital — Mensageria

Atividade Individual 2 — Mensageria

- Instituição: CESAR School
- Curso: Análise e Desenvolvimento de Sistemas
- Disciplina: Infraestrutura de Software
- Semestre: 2026.2

## 1. Objetivo

Implementar uma comunicação assíncrona utilizando uma fila
compatível com o Amazon SQS, simulando a emissão de guias
de transporte para as requisições hospitalares do Rota Vital.

O projeto demonstra a publicação de mensagens, o processamento
por consumidores independentes, a confirmação após o processamento
e a reentrega de mensagens em caso de falha.

## 2. Caminho escolhido

Foi utilizado o Caminho A, com o ElasticMQ executado localmente
em um container Docker.

O ElasticMQ implementa uma API compatível com o Amazon SQS,
permitindo realizar os experimentos sem uma conta AWS e sem
custos de infraestrutura em nuvem.

## 3. Tecnologias utilizadas

- Python 3.14.7
- Docker Desktop
- ElasticMQ
- AWS CLI v2
- Boto3
- Python-dotenv
- Git e GitHub

## 4. Arquitetura

O produtor publica requisições hospitalares na fila `guias`.
Os consumidores recebem essas mensagens, simulam a geração
das guias de transporte e removem da fila somente as mensagens
processadas com sucesso.

```mermaid
flowchart LR
    P[Produtor] --> F[Fila guias - ElasticMQ]
    F --> A[Consumidor A]
    F --> B[Consumidor B]
    A -. Falha e reentrega .-> F
    B -. Falha e reentrega .-> F
```

O produtor envia 21 mensagens:

- 20 requisições válidas, identificadas de R-001 a R-020.
- 1 requisição inválida, sem o campo `requisicaoId`.

A mensagem inválida não é removida pelo consumidor e volta
a ficar disponível após o visibility timeout.

## 5. Estrutura do projeto

```text
mensageria-rota-vital/
├── evidencias/
│   ├── 01-elasticmq-iniciado.png
│   ├── 02-container-executando.png
│   ├── 03-fila-configurada.png
│   ├── 04-produtor-mensagens.png
│   ├── 05-consumidor-unico.png
│   ├── 06-reentrega-mensagem.png
│   ├── 07-consumidor-a.png
│   └── 08-consumidor-b.png
├── .env.example
├── .gitignore
├── config.py
├── consumidor.py
├── produtor.py
├── requirements.txt
└── README.md
```

- `config.py`: centraliza a configuração da conexão com a fila.
- `consumidor.py`: recebe, processa e confirma as mensagens.
- `produtor.py`: publica as requisições hospitalares.
- `.env.example`: modelo das variáveis de ambiente.
- `requirements.txt`: dependências do projeto.
- `evidencias/`: registros dos experimentos realizados.

## 6. Como executar

### 6.1. Pré-requisitos

- Python
- Docker Desktop em execução
- AWS CLI v2
- Git

Os comandos abaixo foram executados no Windows PowerShell.

### 6.2. Clonar o repositório

```powershell
git clone https://github.com/rodrigomscmontenegro/mensageria-rota-vital.git
cd mensageria-rota-vital
```

### 6.3. Configurar o ambiente virtual

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 6.4. Configurar as variáveis de ambiente

```powershell
Copy-Item .env.example .env
```

O arquivo `.env` deve conter:

```env
SQS_ENDPOINT_URL=http://localhost:9324
AWS_DEFAULT_REGION=us-east-1
AWS_ACCESS_KEY_ID=x
AWS_SECRET_ACCESS_KEY=x
SQS_QUEUE_NAME=guias
```

As credenciais utilizadas são fictícias e destinadas
exclusivamente ao ambiente local.

O arquivo `.env` não é versionado no Git.

### 6.5. Iniciar o ElasticMQ

Em um terminal, execute:

```powershell
docker run --rm -p 127.0.0.1:9324:9324 softwaremill/elasticmq-native
```

O container deve permanecer em execução durante os experimentos.

A porta foi vinculada ao endereço de loopback para restringir
o acesso ao ambiente local.

### 6.6. Criar a fila

Em outro terminal, configure as credenciais fictícias do AWS CLI:

```powershell
$env:AWS_ACCESS_KEY_ID="x"
$env:AWS_SECRET_ACCESS_KEY="x"
$env:AWS_DEFAULT_REGION="us-east-1"
```

Crie a fila:

```powershell
aws sqs create-queue --queue-name guias --attributes VisibilityTimeout=15 --endpoint-url http://localhost:9324
```

Consulte os atributos da fila:

```powershell
aws sqs get-queue-attributes --queue-url http://localhost:9324/000000000000/guias --attribute-names All --endpoint-url http://localhost:9324
```

O visibility timeout deve estar configurado em 15 segundos.

### 6.7. Executar com um consumidor

Em um terminal, execute:

```powershell
.\.venv\Scripts\python.exe consumidor.py
```

Em outro terminal, execute:

```powershell
.\.venv\Scripts\python.exe produtor.py
```

O consumidor deverá processar as 20 mensagens válidas.
A mensagem inválida permanecerá na fila e será recebida
novamente após o visibility timeout.

### 6.8. Executar com dois consumidores

Encerre o consumidor anterior utilizando Ctrl+C.

Para isolar os experimentos, remova as mensagens restantes
da fila local:

```powershell
aws sqs purge-queue --queue-url http://localhost:9324/000000000000/guias --endpoint-url http://localhost:9324
```

Consulte novamente os atributos da fila e confirme que
os contadores de mensagens estão zerados antes de continuar.

Esse comando deve ser utilizado exclusivamente na fila
local de testes.

Abra dois terminais independentes e execute em ambos:

```powershell
.\.venv\Scripts\python.exe consumidor.py
```

Com os dois consumidores ativos, execute o produtor
em um terceiro terminal:

```powershell
.\.venv\Scripts\python.exe produtor.py
```

Observe a distribuição das mensagens entre os processos
e as tentativas de reentrega da mensagem inválida.

### 6.9. Encerrar a execução

Utilize Ctrl+C nos terminais dos consumidores e,
posteriormente, no terminal do ElasticMQ.

O container será removido automaticamente devido
à opção `--rm`.

## 7. Resultados dos experimentos

Os experimentos foram realizados em 01/12/2026.

### 7.1. Experimento com um consumidor

| Indicador | Resultado |
|---|---|
| PID do consumidor | 33068 |
| Mensagens enviadas | 21 |
| Guias geradas | 20 |
| Mensagens inválidas | 1 |
| Recebimentos da mensagem inválida | 42 |
| Reentregas da mensagem inválida | 41 |
| Ordem observada | R-001 até R-020 |
| Duplicações de guias observadas | Nenhuma |

As 20 requisições válidas foram processadas em ordem crescente.
A mensagem inválida continuou retornando à fila, com o atributo
`ApproximateReceiveCount` aumentando a cada recebimento.

### 7.2. Experimento com dois consumidores

| Indicador | Consumidor A | Consumidor B |
|---|---|---|
| PID | 34524 | 28376 |
| Guias processadas | 10 | 10 |
| Participação | 50% | 50% |
| Requisições | Ímpares | Pares |
| Ordem individual | Crescente | Crescente |

O consumidor A processou as requisições ímpares,
de R-001 até R-019.

O consumidor B processou as requisições pares,
de R-002 até R-020.

Não foram observadas duplicações entre as 20 guias válidas.

A mensagem inválida alternou entre os consumidores,
conforme registrado nas evidências:

| ApproximateReceiveCount | Consumidor |
|---|---|
| 1 | A |
| 2 | B |
| 3 | A |
| 4 | B |

A distribuição equilibrada foi um resultado observado neste
experimento, e não uma garantia das filas SQS Standard.

## 8. Perguntas

### 8.1. Por que o consumidor só apaga a mensagem depois de
processar? O que aconteceria se apagasse antes?

O consumidor só deve apagar a mensagem depois de confirmar
que o processamento foi concluído com sucesso. Dessa forma,
caso aconteça alguma falha durante a execução, a mensagem
continua na fila e pode ser processada novamente.

Se a mensagem fosse apagada antes do processamento e
ocorresse uma falha, a requisição poderia ser perdida,
pois não estaria mais disponível na fila.

No contexto do Rota Vital, isso poderia resultar em uma
requisição hospitalar sem a geração da guia de transporte.

### 8.2. Com dois consumidores, como as mensagens se dividiram?
A ordem foi mantida? O que a documentação do SQS diz sobre
ordem nas filas padrão?

No experimento, cada consumidor processou 10 das 20 mensagens
válidas. O consumidor A recebeu as requisições ímpares,
enquanto o consumidor B recebeu as requisições pares.

A ordem crescente foi mantida individualmente em cada
consumidor. Entretanto, como os processos executaram de forma
independente e os registros não possuem timestamps, não é
possível confirmar a ordem global de conclusão.

As filas SQS Standard oferecem ordenação por melhor esforço
(best-effort ordering). Isso significa que as mensagens
geralmente são entregues na ordem de envio, mas essa ordem
não é garantida.

A divisão de 50% para cada consumidor também não é garantida.

### 8.3. A fila padrão garante entrega pelo menos uma vez,
e a mesma mensagem pode chegar duas vezes. O que isso exige
do consumidor? Como torná-lo idempotente?

A entrega pelo menos uma vez significa que uma mesma
mensagem pode ser recebida mais de uma vez. Por isso,
o consumidor precisa estar preparado para processar
mensagens duplicadas sem gerar efeitos indesejados.

No Rota Vital, eu utilizaria o campo `requisicaoId`
como identificador único da requisição.

Antes de gerar uma guia, o consumidor verificaria se já
existe uma guia associada àquele identificador. Também
utilizaria uma restrição de unicidade no banco de dados
para evitar duplicações caso dois consumidores tentassem
processar a mesma requisição simultaneamente.

Assim, uma mensagem recebida novamente não resultaria
na criação de outra guia para a mesma requisição.

A implementação atual simula a geração das guias e
não possui persistência ou controle de idempotência.

### 8.4. Explique o visibility timeout com o que foi observado
na mensagem inválida. Para que serve uma DLQ?

O visibility timeout é o período durante o qual uma mensagem
recebida fica temporariamente invisível para outros consumidores,
permitindo que o consumidor atual realize o processamento.

Neste projeto, esse período foi configurado em 15 segundos.

Como a mensagem inválida não possuía o campo `requisicaoId`,
o processamento falhou e a mensagem não foi removida da fila.

Após o visibility timeout, ela voltou a ficar disponível.
Isso foi observado pelo aumento do atributo
`ApproximateReceiveCount`.

No experimento com dois consumidores, também foi possível
observar a mesma mensagem sendo recebida por processos
diferentes.

Os registros confirmam a reentrega, mas não foi realizada
uma medição precisa do intervalo entre os recebimentos.

Uma Dead Letter Queue (DLQ) serve para armazenar mensagens
que não conseguiram ser processadas após uma quantidade
configurada de recebimentos.

Isso evita que mensagens problemáticas permaneçam sendo
processadas indefinidamente e permite investigar as falhas
separadamente.

A DLQ não foi implementada neste projeto, pois é uma
funcionalidade opcional da atividade.

### 8.5. No Rota Vital, qual a diferença entre o hospital
chamar a emissão de guia diretamente (síncrono) e passar
por uma fila (assíncrono)? O que se ganha e o que se perde?

Na comunicação síncrona, o hospital envia uma requisição
diretamente ao serviço responsável pela emissão da guia
e aguarda uma resposta com o resultado do processamento.

Caso o serviço esteja indisponível ou demore para responder,
o hospital pode receber um erro ou sofrer um timeout.

Na comunicação assíncrona, a requisição é publicada em uma
fila e o processamento acontece posteriormente, sem que
o hospital precise aguardar a emissão da guia na mesma chamada.

A principal vantagem é o desacoplamento entre os serviços.
Também é possível distribuir o processamento entre vários
consumidores, absorver picos de requisições e realizar novas
tentativas em caso de falha.

Por outro lado, a emissão da guia deixa de ter uma resposta
imediata. Também aumenta a complexidade do sistema, pois
é necessário acompanhar o status das requisições, tratar
duplicações e monitorar possíveis falhas.

No Rota Vital, o hospital poderia receber uma confirmação
de que a requisição foi aceita e consultar posteriormente
o status da emissão da guia.

## 9. Evidências

| Evidência | Descrição |
|---|---|
| [01 - ElasticMQ iniciado](evidencias/01-elasticmq-iniciado.png) | Inicialização do servidor e criação da fila |
| [02 - Container executando](evidencias/02-container-executando.png) | Container ativo no Docker |
| [03 - Fila configurada](evidencias/03-fila-configurada.png) | Atributos da fila e visibility timeout |
| [04 - Produtor](evidencias/04-produtor-mensagens.png) | Publicação das 21 mensagens |
| [05 - Consumidor único](evidencias/05-consumidor-unico.png) | Processamento das 20 guias |
| [06 - Reentrega](evidencias/06-reentrega-mensagem.png) | Recebimentos sucessivos da mensagem inválida |
| [07 - Consumidor A](evidencias/07-consumidor-a.png) | Processamento das requisições ímpares |
| [08 - Consumidor B](evidencias/08-consumidor-b.png) | Processamento das requisições pares |

## 10. Uso de IA

Foi utilizado o ChatGPT, da OpenAI, como ferramenta de
apoio durante o desenvolvimento da atividade.

A ferramenta auxiliou na configuração do ambiente,
na organização do projeto, na externalização das
variáveis de ambiente, na interpretação dos resultados,
no versionamento com Git e na elaboração da documentação.

As orientações foram validadas por meio da verificação
da sintaxe dos arquivos Python, da conexão com o ElasticMQ
e da execução prática dos experimentos com um e dois
consumidores.

Também foram verificadas a quantidade de mensagens
processadas, a distribuição entre os consumidores e
a reentrega da mensagem inválida.

Os resultados apresentados neste README foram obtidos
durante a execução local do projeto e estão registrados
na pasta de evidências.

## 11. Referências

- [ElasticMQ](https://github.com/softwaremill/elasticmq)
- [AWS CLI v2](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)
- [Amazon SQS - Standard Queues](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues.html)
- [Amazon SQS - Visibility Timeout](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html)
- [Amazon SQS - Dead Letter Queues](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html)