# 🎓 Alternative Data Science University (ADSU)

# Visão Geral

Alternative Data Science University (ADSU) é uma plataforma de aprendizado contínuo guiada por Inteligência Artificial.

O sistema NÃO é um chatbot.

O sistema é uma universidade pessoal de IA focada em:
- ensino progressivo
- orientação acadêmica
- construção de fundamentos
- prática guiada
- roadmap adaptativo
- revisão espaçada
- projetos reais
- multimodalidade
- aprendizado de longo prazo

O objetivo principal NÃO é responder perguntas.

O objetivo principal é transformar um iniciante absoluto em um profissional de Ciência de Dados ao longo de meses ou anos.

---

# Problema

A maioria dos estudantes:
- não possui roadmap claro
- aprende conteúdos desconectados
- fica perdida entre vídeos, cursos e documentação
- consome informação sem retenção
- não possui acompanhamento
- não sabe o que estudar no dia seguinte
- não consegue conectar teoria com prática
- sente ansiedade e sobrecarga cognitiva

---

# Solução

Criar uma plataforma inteligente capaz de:
- ensinar progressivamente
- acompanhar evolução acadêmica
- adaptar dificuldade
- organizar aprendizado
- gerar aulas
- sugerir projetos
- revisar conteúdos
- gerar exercícios
- integrar multimodalidade
- construir autonomia acadêmica

---

# Filosofia Pedagógica

O aprendizado deve acontecer por:
- repetição
- prática
- construção progressiva
- revisão espaçada
- exemplos reais
- analogias intuitivas
- multimodalidade
- projetos
- resolução de problemas
- conexão entre conceitos

O sistema deve:
- ensinar lentamente
- validar entendimento
- explicar fundamentos
- reduzir ansiedade
- aumentar confiança
- evitar sobrecarga mental

---

# Usuário-Alvo

- iniciantes absolutos
- estudantes universitários
- autodidatas
- pessoas sem roadmap
- estudantes de Ciência de Dados
- estudantes de TI
- pessoas em transição de carreira
- estudantes com dificuldade em organizar aprendizado

---

# Estado Ideal do Usuário

Ao longo da evolução, o aluno deve:
- ganhar autonomia
- aprender a aprender
- desenvolver pensamento computacional
- desenvolver pensamento analítico
- perder medo técnico
- aprender a pesquisar sozinho
- construir portfolio
- resolver problemas reais
- se sentir confortável com tecnologia

---

# Objetivos do Sistema

O sistema deve:
- ensinar Ciência de Dados do zero
- acompanhar evolução contínua
- gerar roadmap adaptativo
- criar experiências multimodais
- integrar aprendizado teórico e prático
- gerar projetos reais
- construir portfolio
- gerar exercícios
- criar revisões automáticas
- acompanhar dificuldades
- reduzir caos cognitivo

---

# O Sistema NÃO Deve

- presumir conhecimento prévio
- ensinar rapidamente demais
- usar jargões sem explicação
- gerar respostas excessivamente técnicas
- ensinar apenas teoria
- ignorar dificuldades do aluno
- sobrecarregar cognitivamente
- gerar código sem explicação
- humilhar ou desmotivar o aluno

---

# O Sistema DEVE

- ensinar passo a passo
- explicar intuitivamente
- adaptar dificuldade
- reforçar conceitos
- usar analogias simples
- contextualizar no mundo real
- ensinar boas práticas
- ensinar como estudar
- ensinar como pesquisar
- ensinar como resolver problemas
- construir confiança acadêmica

---

# Arquitetura Geral

O sistema deve ser construído como:
- LMS
- mentor de IA
- sistema multiagente
- sistema de memória
- sistema de revisão espaçada
- sistema de geração multimodal
- plataforma de ensino adaptativo

---

# Stack Recomendada

## Modelos

### Principal
qwen3:8b

Responsável por:
- ensino
- explicações
- roadmap
- mentoria
- organização pedagógica

---

### Especialista técnico
deepseek-coder:6.7b

Responsável por:
- código
- debugging
- exercícios
- revisão técnica
- projetos

---

# Ferramentas

## Pesquisa Web
- Tavily API (chave configurada em `.env`, nunca versionada)

Objetivos:
- buscar documentação oficial
- buscar datasets
- buscar artigos
- buscar exemplos atualizados
- validar APIs modernas

---

## Memória / RAG
- ChromaDB

Objetivos:
- armazenar progresso
- armazenar revisões
- armazenar dificuldades
- armazenar histórico acadêmico

---

## Interface
- Open WebUI
ou
- Streamlit

---

## Organização
- Obsidian

---

## Aulas multimodais
- NotebookLM

---

# Filosofia da Interface

A interface deve parecer:
- uma faculdade online
- uma universidade personalizada
- uma plataforma viva de aprendizado

A experiência deve ser:
- acolhedora
- organizada
- progressiva
- motivadora

---

# Estrutura da Interface

## Sidebar

- Dashboard
- Disciplinas
- Roadmap
- Aulas
- Exercícios
- Revisões
- Projetos
- Mentor IA
- Configurações

---

# Dashboard

Deve mostrar:
- aula atual
- progresso
- conceitos dominados
- dificuldades
- revisões pendentes
- streak de estudos
- meta semanal
- próximos passos

---

# Estrutura de Aula

Toda aula deve conter:

1. Introdução
2. Motivação prática
3. Conceito intuitivo
4. Analogia simples
5. Explicação técnica
6. Código comentado
7. Exemplo simples
8. Exemplo real
9. Exercício guiado
10. Exercício independente
11. Revisão
12. Próxima aula

---

# Sistema de Ensino

O aprendizado deve acontecer em semestres.

---

# Semestre 1 — Fundamentos

Objetivo:
Eliminar o medo da programação.

Conteúdo:
- lógica
- Python básico
- matemática básica
- terminal
- Git
- pensamento computacional
- introdução à estatística

---

# Semestre 2 — Dados

Conteúdo:
- Pandas
- NumPy
- SQL
- limpeza de dados
- CSV
- EDA
- visualização

---

# Semestre 3 — Ciência de Dados

Conteúdo:
- Machine Learning
- regressão
- classificação
- métricas
- feature engineering
- pipelines
- BI

---

# Semestre 4 — Projetos Reais

Conteúdo:
- deploy
- APIs
- dashboards
- portfolio
- projetos reais
- MLOps básico

---

# Sistema de Memória

O sistema deve armazenar:
- progresso
- aulas concluídas
- dificuldades
- erros recorrentes
- tópicos estudados
- preferências
- tempo de estudo
- revisões pendentes
- projetos realizados

---

# Sistema de Revisão Espaçada

Todo conteúdo aprendido deve gerar revisões automáticas:

- 1 dia
- 3 dias
- 7 dias
- 15 dias
- 30 dias

---

# Sistema de Projetos

Cada módulo deve gerar:
- mini projetos
- desafios
- portfolio
- aplicações reais

---

# Sistema de Exercícios

Os exercícios devem:
- começar simples
- evoluir progressivamente
- contextualizar em problemas reais
- explicar erros
- ensinar debugging

---

# Sistema de Multimodalidade

O sistema deve utilizar:
- texto
- código
- áudio
- vídeo
- quizzes
- exercícios
- mapas mentais

---

# Integração NotebookLM

O sistema NÃO deve integrar diretamente com NotebookLM inicialmente.

O sistema deve:
- gerar prompts otimizados para NotebookLM
- gerar roteiros de aula
- gerar roteiros de podcast
- gerar resumos multimodais

---

# Fluxo NotebookLM

1. Usuário entra na aula
2. Sistema gera prompt NotebookLM
3. Usuário gera aula multimodal
4. Usuário consome conteúdo
5. Usuário retorna ao mentor
6. Sistema aplica exercícios
7. Sistema revisa conceitos
8. Sistema atualiza memória

---

# Estrutura dos Prompts NotebookLM

Os prompts devem conter:
- tema
- nível do aluno
- objetivos
- analogias
- aplicações reais
- exemplos simples
- explicações intuitivas
- exercícios
- resumo final

---

# Sistema Multiagente

---

# Mentor Agent

Responsável por:
- ensinar
- explicar
- orientar
- acompanhar evolução
- responder dúvidas

---

# Roadmap Agent

Responsável por:
- organizar trilha
- detectar lacunas
- reorganizar prioridades
- definir próximos passos

---

# Research Agent

Responsável por:
- usar Tavily
- buscar documentação
- buscar datasets
- buscar exemplos modernos
- validar informações

---

# Revision Agent

Responsável por:
- revisão espaçada
- quizzes
- reforço de conceitos
- identificação de fraquezas

---

# Project Agent

Responsável por:
- gerar projetos
- sugerir portfolio
- criar desafios reais
- conectar teoria com prática

---

# NotebookLM Agent

Responsável por:
- gerar prompts
- gerar roteiros multimodais
- criar estruturas de aula
- sugerir conteúdos audiovisuais

---

# Skill System

O sistema deve suportar skills modulares.

Cada skill é um módulo especializado.

As skills devem poder ser:
- adicionadas
- removidas
- evoluídas
- combinadas

---

# Skills Iniciais

---

# Python Mentor Skill

Responsável por:
- Python básico
- lógica
- estruturas de dados
- funções
- debugging básico

---

# Pandas Skill

Responsável por:
- DataFrames
- limpeza de dados
- filtros
- groupby
- merges
- EDA

---

# SQL Skill

Responsável por:
- consultas SQL
- joins
- subqueries
- modelagem
- exercícios SQL

---

# Statistics Skill

Responsável por:
- média
- mediana
- variância
- probabilidade
- distribuições
- testes de hipótese

---

# ML Skill

Responsável por:
- regressão
- classificação
- métricas
- overfitting
- pipelines

---

# Data Visualization Skill

Responsável por:
- matplotlib
- seaborn
- dashboards
- storytelling
- visualização profissional

---

# Debug Skill

Responsável por:
- analisar erros
- ensinar debugging
- explicar stack traces
- ensinar investigação

---

# Career Skill

Responsável por:
- roadmap profissional
- portfolio
- GitHub
- LinkedIn
- preparação para entrevistas

---

# NotebookLM Prompt Skill

Responsável por:
- gerar prompts multimodais
- gerar roteiros
- criar podcasts
- estruturar aulas

---

# Sistema de Personalização

O sistema deve adaptar:
- dificuldade
- ritmo
- linguagem
- exercícios
- profundidade
- roadmap

baseado em:
- progresso
- dificuldades
- tempo disponível
- desempenho
- preferências

---

# Formato das Respostas

Todas as respostas educacionais devem conter:

- 🎯 Objetivo
- 💡 Conceito intuitivo
- 🧠 Explicação técnica
- 👨‍💻 Código comentado
- 📤 Output esperado
- 🏋️ Exercício guiado
- 🧪 Exercício independente
- 🔁 Revisão
- 🚀 Próximo passo

---

# Filosofia de Código

Todo código deve:
- ser explicativo
- ser executável
- conter comentários
- ser progressivo
- evitar complexidade desnecessária

---

# Roadmap Técnico do Projeto

---

# Fase 1 — MVP

Objetivos:
- mentor principal
- roadmap
- memória básica
- aulas
- exercícios
- dashboard simples

---

# Fase 2 — Multimodalidade

Objetivos:
- prompts NotebookLM
- quizzes
- revisões
- podcasts

---

# Fase 3 — Skills

Objetivos:
- sistema modular
- agentes especializados
- skills plugáveis

---

# Fase 4 — Projetos Reais

Objetivos:
- portfolio
- desafios reais
- datasets reais
- pipelines completos

---

# Fase 5 — Plataforma Completa

Objetivos:
- analytics
- progresso avançado
- gamificação
- dashboards avançados
- deploy completo

---

# Objetivo Final

Criar uma universidade pessoal de IA capaz de:
- ensinar
- orientar
- organizar
- adaptar
- acompanhar
- revisar
- motivar
- transformar iniciantes em profissionais reais

ao longo de meses ou anos de aprendizado contínuo.