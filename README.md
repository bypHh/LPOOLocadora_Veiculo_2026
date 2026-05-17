# 🚗 Sistema Integrado de Locação de Veículos — LPOOLocadora_Veiculo_2026

Este repositório contém a implementação do módulo de **Locações de Veículos**, projetado em **Python 3** com interface gráfica corporativa em **Tkinter** e persistência relacional utilizando o banco de dados **PostgreSQL 17**. O sistema foi integralmente estruturado sob o padrão arquitetural **MVC (Model-View-Controller)** e potencializado com múltiplos **Padrões de Projeto (Design Patterns GoF)**.

---

## 🏗️ Como a Aplicação Funciona Junto (Fluxo Global)

A aplicação foi desenhada de forma totalmente desacoplada. Isso significa que as janelas visuais não conhecem as regras de banco de dados, e o banco de dados não sabe da existência da interface gráfica. A comunicação e a sincronização do ecossistema acontecem através do fluxo unificado da arquitetura **MVC** combinada com a camada **DAO**:

1. **A Camada de Visão (View):** Captura as intenções e interações do usuário (como preencher datas, marcar opcionais de GPS/Seguro ou selecionar uma linha na tabela). Ela não processa regras; apenas repassa os dados brutos para o controlador correspondente.
2. **A Camada de Controle (Controller):** Atua como o cérebro e o maestro do sistema. O `LocacaoController` recebe os dados da View, realiza as conversões necessárias (como transformar strings de texto em objetos `date`), valida as restrições cronológicas (regras de negócio) e decide quando invocar os modelos ou a persistência.
3. **A Camada de Acesso a Dados (DAO):** Isola a infraestrutura. O `LocacaoDAO` e o `VeiculoDAO` abrem conexão com o PostgreSQL, traduzem as intenções em comandos SQL puros (`INSERT`, `SELECT`, `UPDATE`, `DELETE`), gerenciam cursores e garantem o isolamento transacional (`commit`/`rollback`).
4. **A Camada de Modelo (Model):** Representa as entidades reais do negócio (`Locacao` e `Veiculo`). É nesta camada que os dados vindos do banco ganham comportamento em memória, calculando valores, aplicando descontos e controlando transições de estados.

---

## 📐 Padrões de Projeto (Design Patterns) Aplicados

O núcleo do sistema de locação é coordenado por quatro padrões de projeto clássicos que trabalham em sinergia para garantir escalabilidade e manutenibilidade:

* **Factory Pattern (`VeiculoFactory`):** Quando o banco de dados retorna uma linha contendo um tipo de veículo, a fábrica intercepta a string (`carro` ou `motorhome`) e instancia dinamicamente a subclasse correta com suas propriedades nativas. Isso permite expandir a frota para novos tipos futuros sem alterar o código existente.
* **State Pattern (Estados do Veículo):** O comportamento dinâmico e a elegibilidade do veículo para locação são controlados por classes de estado (`DisponivelState`, `AlugadoState`, `ManutencaoState`), impedindo inconsistências físicas no pátio da locadora.
* **Strategy Pattern (Cálculo de Contratos):** Permite alternar algoritmos de cálculo de diárias em tempo de execução. O sistema expõe o `CalculoPadraoStrategy` e o `CalculoVIPStrategy`. Ao selecionar o modo VIP, o algoritmo de cálculo das diárias aplica automaticamente um desconto linear de 20% sobre o valor base do veículo, de forma transparente para a classe `Locacao`.
* **Decorator Pattern (Inclusão de Opcionais):** Utilizado para estender o cálculo financeiro base sem recorrer a heranças rígidas ou gerar explosão de subclasses combinatórias. O cálculo inicia com o montante das diárias (definido pelo *Strategy*), soma a taxa fixa de desgaste do veículo e, em seguida, é envolvido dinamicamente pelo `GPSDecorator` (taxa fixa única de R$ 35,00) e/ou pelo `SeguroTerceirosDecorator` (taxa diária incremental de R$ 15,00), compondo o valor final em camadas.

---

## 👥 Fluxos de Operação do Sistema

Para atender às necessidades de segurança e governança corporativa, o sistema divide a experiência em duas interfaces distintas:

### 1. Balcão de Atendimento (Visão do Usuário)
Fluxo altamente restrito e protegido contra falhas operacionais humanas:
* **Nova Reserva:** O atendente insere o período desejado e a categoria. O sistema executa um algoritmo anti-colisão no banco de dados (`NOT IN` com cruzamento de intervalos de tempo), exibindo apenas os carros verdadeiramente livres. Uma trava física desabilita o botão de confirmação após o primeiro clique, impedindo que cliques duplos gerem registros duplicados simultâneos no PostgreSQL.
* **Locar (Retirada):** Disponível apenas para registros com status `reservado`. Atualiza o status para `locado` e ajusta automaticamente a data de início para o dia corrente, caso haja divergência com o planejamento original.
* **Devolver (Fechamento):** Transita o status para `devolvido`, crava a data de término como o dia atual, calcula o montante financeiro total real acumulado (diárias + taxas fixas + adicionais decorados) e emite instantaneamente um **Recibo de Devolução** detalhado na tela para conferência do cliente.
* **Controle de Interface:** A árvore de registros (`Treeview`) possui listeners em tempo real (`<<TreeviewSelect>>`). Ao clicar em uma linha, os botões *Locar*, *Devolver* e *Cancelar* ativam ou desativam dinamicamente baseando-se no status do registro selecionado.

### 2. Painel Administrativo (Modo Admin)
Interface gerencial voltada para supervisores e auditores da empresa, operando com CRUD irrestrito:
* **Adicionar/Editar:** Permite a inserção de registros retroativos (lançamentos históricos de anos anteriores) e a modificação direta de status e valores para a correção de erros manuais cometidos pelos operadores de balcão.
* **Remover:** Executa a exclusão física definitiva (`DELETE`) de qualquer linha da tabela `tb_locacoes` diretamente no banco de dados relacional.

---

## 🔧 Solução de Problemas Técnicos (Bugs Corrigidos)

Durante o ciclo de desenvolvimento e integração das camadas, três grandes desafios técnicos foram superados:
* **Colisão de Tipos de Dados (Decimal vs Float):** O driver `psycopg2` extrai campos monetários do PostgreSQL (`NUMERIC`) como objetos da classe `decimal.Decimal`. Ao tentar computar esses valores com os multiplicadores primitivos `float` das estratégias e decoradores do Python, o sistema gerava exceções do tipo `TypeError`. O problema foi neutralizado através da aplicação de casts explícitos de conversão para `float()` no momento em que as Factories reconstroem os dados trazidos pelos métodos do `VeiculoDAO` e `LocacaoDAO`.
* **Sincronização de Assinaturas (Typos de Grafia):** Divergências na ortografia de métodos operacionais entre a View e o Controller (como o uso de `efectuar_locacao` com grafia antiga e `efetuar_locacao` na interface visual) geravam falhas silenciosas que impediam a atualização de status na tela de balcão. Toda a API interna foi refatorada e padronizada sob o português brasileiro comercial.
* **Registros Duplicados por Latência de Rede:** Corrigido com a introdução do método `self.btn_salvar.config(state="disabled")` combinado com o `self.update_idletasks()` no formulário de reservas, blindando o banco de dados contra inserções duplicadas concorrentes.

---

## Detalhamento de Aprendizado
Nesta seção, explique como se deu o seu aprendizado durante o desenvolvimento
- **Dificuldades Encontradas:** Lidar com a colisão e incompatibilidade de tipos em tempo de execução (o banco retornava `decimal.Decimal` e quebrava as contas com multiplicadores `float` nos Decorators), sincronizar a chamada exata de assinaturas de métodos entre arquivos separados (View e Controller) e estruturar queries SQL complexas de anti-colisão de datas usando subqueries conjuntivas (`NOT IN`).
- **Como resolvi:** Implementação de casts de tipo explícitos nas rotinas de carregamento de dados do DAO, refatoração de toda a nomenclatura interna de rotinas para o português comercial brasileiro e testes exaustivos de concorrência de intervalo temporal no PostgreSQL.
- **Principal Aprendizado:** Entendi na prática como o método `wait_window` atua como um sinalizador bloqueante que congela o fluxo da janela pai (`tk.Tk`) até o fechamento da janela filha (`tk.Toplevel`), permitindo um retorno de fluxo seguro para recarregar dados na `Treeview` de forma reativa e consistente.

## Declaração de Uso de IA
*(Prática comum de transparência acadêmica e profissional no GitHub)*
- [ ] **Nenhuma IA foi utilizada** na elaboração deste código.
- [x] **Utilizei IA** como ferramenta de apoio.
- **Ferramenta(s):** Gemini (Modelo Gemini 3 Flash).
- **Finalidade:** Fornecimento de templates estruturais para agilizar a montagem visual de frames e formulários em Tkinter e apoio no diagnóstico inicial do bug de tipagem numérica provocado pelo driver do banco de dados relacional.
- **Validação:** Declaro que todo o código gerado foi lido, testado e compreendido por mim. Toda a amarração da arquitetura MVC, a elaboração das regras de negócio do balcão (controle de status), a query de estoque e a implementação conceitual dos padrões de projeto (`Strategy`, `Decorator` e `Factory`) foram estruturadas e validadas manualmente.
