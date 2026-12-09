/**
 * ADSU — Guia de início (onboarding de primeiro contato)
 *
 * Abre sozinho na primeira visita e pode ser reaberto pelo botão "Como começar".
 * O conteúdo é versionado: quando a versão muda, o guia volta a aparecer.
 */
const ONBOARDING_VERSION = '1';
const ONBOARDING_KEY = 'adsu_onboarding_done';

const ONBOARDING_SLIDES = [
    {
        kicker: 'Primeiro dia',
        title: 'Você está começando do zero. Com método.',
        body: `
            <p>A ADSU não é um curso em vídeo. É um professor particular que conhece a grade
            inteira, o seu perfil e o que você já errou. Ele não entrega a resposta:
            ele te faz tentar.</p>
            <p>Seu progresso foi <strong>zerado</strong>: 0 aulas concluídas, 0 cartões de revisão,
            sequência em 0. Isso é proposital — hoje é o dia 1.</p>
            <div class="onb-highlight">O que você fizer nos próximos 90 dias vale mais do que os próximos 3 anos de faculdade.</div>
        `,
    },
    {
        kicker: 'O objetivo',
        title: 'Não é o certificado. É a vaga.',
        body: `
            <p>Uma amostra de vagas da área mostra o que o mercado pede:</p>
            <div class="onb-bars">
                ${[
                    ['Python', 52],
                    ['Inglês', 50],
                    ['SQL', 37],
                    ['Excel', 22],
                    ['Machine Learning', 22],
                    ['GenAI / LLM', 22],
                    ['Git / ETL', 17],
                ].map(([label, value]) => `
                    <div class="onb-bar-row">
                        <span class="onb-bar-label">${label}</span>
                        <span class="onb-bar-track"><span class="onb-bar-fill" style="width:${value}%"></span></span>
                        <span class="onb-bar-value">${value}%</span>
                    </div>
                `).join('')}
            </div>
            <p class="onb-muted">Amostra pequena e enviesada? Sim. Mas a ordem bate com OSSU, Microsoft
            Data Science for Beginners e roadmap.sh — e é a realidade do mercado.</p>
        `,
    },
    {
        kicker: 'Como a aula funciona',
        title: 'Você tenta antes de ver a resposta.',
        body: `
            <ol class="onb-steps">
                <li><strong>O mentor propõe um exercício</strong> antes de explicar tudo. Um por vez.</li>
                <li><strong>Você tenta</strong> — mesmo errado, mesmo incompleto, mesmo "não sei".</li>
                <li><strong>Ele dá uma dica</strong> na 1ª tentativa. A solução só aparece na 2ª.</li>
                <li><strong>Você conclui a aula</strong> e o conceito entra na fila de revisão espaçada.</li>
            </ol>
            <div class="onb-highlight">Regra do curso: 1ª tentativa → dica. 2ª tentativa → solução explicada. Nunca antes.</div>
        `,
    },
    {
        kicker: 'Rotina',
        title: '45 minutos por dia. Todos os dias úteis.',
        body: `
            <div class="onb-timeline">
                <div><span>5 min</span><strong>Revisões</strong><p>Cartões do dia. É o que impede esquecer.</p></div>
                <div><span>25 min</span><strong>Aula</strong><p>Um tópico. Sem pular para o próximo.</p></div>
                <div><span>10 min</span><strong>Exercício</strong><p>Digitar, errar, corrigir.</p></div>
                <div><span>5 min</span><strong>Registro</strong><p>Uma nota no Acervo com suas palavras.</p></div>
            </div>
            <p>São 61 aulas na grade. Uma por dia útil ≈ <strong>3 meses de base</strong>.
            A profundidade não vem do número de tópicos — vem dos 4 projetos.</p>
            <p class="onb-muted">Dia corrido? Faça 10 minutos. Sequência quebrada custa mais caro que aula curta.</p>
        `,
    },
    {
        kicker: 'As salas',
        title: 'Onde fica cada coisa.',
        body: `
            <div class="onb-grid">
                <div><strong>📊 Dashboard</strong><p>Progresso, sequência e próxima aula.</p></div>
                <div><strong>📖 Aulas</strong><p>Aula completa em 9 seções sobre um tópico.</p></div>
                <div><strong>📚 Acervo</strong><p>Seu PDF, URL ou trecho vira fonte do mentor.</p></div>
                <div><strong>🧪 Exercícios</strong><p>Prática com dica e correção semântica.</p></div>
                <div><strong>🔁 Revisões</strong><p>Cartões FSRS no dia certo de esquecer.</p></div>
                <div><strong>🏆 Projetos</strong><p>O que vira link no seu currículo.</p></div>
                <div><strong>🗺️ Roadmap</strong><p>A grade dos 4 semestres.</p></div>
                <div><strong>🧠 Mentor IA</strong><p>Dúvidas fora da aula, com contexto do curso.</p></div>
            </div>
        `,
    },
    {
        kicker: 'Acervo',
        title: 'Ensine o modelo com o seu material.',
        body: `
            <p>PDF, URL ou texto colado entram no <strong>Acervo</strong>. Antes de responder,
            o mentor consulta esse material e cita o título da fonte.</p>
            <ul class="onb-list">
                <li>Baixou um curso de estatística em PDF? Jogue no Acervo.</li>
                <li>Achou um artigo bom? Cole a URL.</li>
                <li>O site bloqueou a coleta? Cole o trecho manualmente.</li>
            </ul>
            <div class="onb-highlight">Isso não treina o modelo. Dá a ele uma biblioteca — e biblioteca não esquece.</div>
        `,
    },
    {
        kicker: 'A regra que decide',
        title: 'Se você pedir a resposta, o método morre.',
        body: `
            <ul class="onb-list">
                <li><strong>Peça dica, não solução.</strong> "Me dá só a primeira pista."</li>
                <li><strong>Escreva antes de perguntar.</strong> Código errado ensina mais que resposta certa.</li>
                <li><strong>Todo erro vira revisão.</strong> O que você erra hoje volta amanhã.</li>
            </ul>
            <p>O mentor foi instruído a não escrever o código do seu exercício. Se ele escorregar,
            cobre: <em>"me dá só a dica"</em>.</p>
            <div class="onb-highlight">Aprender a pensar é o que te contrata. Copiar solução é o que te deixa dependento de IA na entrevista.</div>
        `,
    },
    {
        kicker: 'Portfólio',
        title: '4 projetos. É isso que vai na entrevista.',
        body: `
            <div class="onb-projects">
                <div><span>1º semestre</span><strong>Do CSV ao insight</strong><p>Ler, limpar e responder 3 perguntas com um dataset real.</p></div>
                <div><span>2º semestre</span><strong>Dashboard público</strong><p>Um painel com link. O recrutador consegue abrir.</p></div>
                <div><span>3º semestre</span><strong>Churn de Clientes</strong><p>O projeto âncora: refazer à mão, entendendo cada linha.</p></div>
                <div><span>4º semestre</span><strong>LLM / RAG</strong><p>O diferencial que quase nenhum júnior tem.</p></div>
            </div>
            <p class="onb-muted">Portfólio &gt; certificado. Entrevistador pede link, não diploma.</p>
        `,
    },
    {
        kicker: 'Plano de 90 dias',
        title: 'Aplicar não é o fim. É o mês 3.',
        body: `
            <div class="onb-months">
                <div>
                    <span>Mês 1</span>
                    <strong>Base</strong>
                    <p>Python, arquivos/CSV, Excel, Git. Primeiro projeto publicado.</p>
                </div>
                <div>
                    <span>Mês 2</span>
                    <strong>Dados</strong>
                    <p>SQL, Pandas, estatística descritiva, dashboard com link.</p>
                </div>
                <div>
                    <span>Mês 3</span>
                    <strong>Prova</strong>
                    <p>Um modelo a fundo, currículo, LinkedIn e as primeiras 20 aplicações.</p>
                </div>
            </div>
            <p><strong>Ritmo:</strong> 45 min/dia → júnior em 6 a 9 meses. 2h/dia → 3 a 4 meses.
            O que não existe é esperar o curso acabar para começar a aplicar.</p>
        `,
    },
    {
        kicker: 'Seu primeiro dia',
        title: 'Três passos. Agora.',
        body: `
            <ol class="onb-steps">
                <li><strong>Abra o Mentor IA</strong> e mande: <em>"Vamos começar do começo. Iniciando o curso agora."</em></li>
                <li><strong>Responda o exercício</strong> que ele propuser, com o que você souber.</li>
                <li><strong>Se travar, escreva "não sei"</strong>. Isso também é resposta — e ele vai te dar a primeira pista.</li>
            </ol>
            <div class="onb-highlight">A primeira aula é "Variáveis, Tipos de Dados e Operações em Python". Nada de OOP, nada de recursão. Só o que se usa no dia 1 de trabalho.</div>
        `,
    },
    {
        kicker: 'O que não fazer',
        title: 'Os 5 erros que quebram o plano.',
        body: `
            <ul class="onb-list onb-list-danger">
                <li>Assistir aula sem digitar nada.</li>
                <li>Pular o exercício "porque entendeu".</li>
                <li>Pedir a solução antes da primeira tentativa.</li>
                <li>Estudar 6 horas num dia e sumir por cinco.</li>
                <li>Começar um projeto novo antes de terminar o atual.</li>
            </ul>
            <p class="onb-muted">Você não precisa de mais conteúdo. Precisa de constância e de provas do que sabe fazer.</p>
        `,
    },
    {
        kicker: 'Comece',
        title: 'Zero aulas. Zero cartões. Zero desculpas.',
        body: `
            <p>O contador está em 0 porque você pediu para começar do zero.
            A partir daqui, cada aula concluída, cada cartão revisado e cada projeto
            entregue é seu — e ninguém tira.</p>
            <div class="onb-highlight">A pergunta da entrevista não é "o que você estudou?". É "o que você construiu?".</div>
            <p class="onb-muted">Você pode reabrir este guia a qualquer momento em <strong>Como começar</strong>, no rodapé do menu.</p>
        `,
    },
];

class Onboarding {
    constructor() {
        this.index = 0;
        this.overlay = null;
        this.onKeyDown = this.handleKey.bind(this);
    }

    init() {
        const reopen = document.getElementById('btn-open-onboarding');
        if (reopen) {
            reopen.addEventListener('click', () => this.open(true));
        }

        if (localStorage.getItem(ONBOARDING_KEY) !== ONBOARDING_VERSION) {
            window.setTimeout(() => this.open(false), 700);
        }
    }

    open(force = false) {
        if (this.overlay) return;

        this.index = 0;
        this.overlay = document.createElement('div');
        this.overlay.className = 'onb-overlay';
        this.overlay.id = 'onboarding-overlay';
        this.overlay.setAttribute('role', 'dialog');
        this.overlay.setAttribute('aria-modal', 'true');
        this.overlay.setAttribute('aria-label', 'Guia de início da ADSU');
        this.overlay.innerHTML = `
            <div class="onb-shell">
                <div class="onb-topbar">
                    <div class="onb-brand"><span>🎓</span> ADSU · Guia de início</div>
                    <button class="onb-skip" type="button">Pular</button>
                </div>
                <div class="onb-progress"><span></span></div>
                <div class="onb-content" id="onb-content"></div>
                <div class="onb-footer">
                    <div class="onb-dots" id="onb-dots"></div>
                    <div class="onb-actions">
                        <button class="btn btn-secondary onb-prev" type="button">Anterior</button>
                        <button class="btn btn-primary onb-next" type="button">Próximo</button>
                    </div>
                </div>
            </div>
        `;
        document.body.appendChild(this.overlay);

        this.content = this.overlay.querySelector('#onb-content');
        this.progress = this.overlay.querySelector('.onb-progress span');
        this.dots = this.overlay.querySelector('#onb-dots');
        this.prevBtn = this.overlay.querySelector('.onb-prev');
        this.nextBtn = this.overlay.querySelector('.onb-next');
        this.skipBtn = this.overlay.querySelector('.onb-skip');

        this.prevBtn.addEventListener('click', () => this.prev());
        this.nextBtn.addEventListener('click', () => this.next());
        this.skipBtn.addEventListener('click', () => this.finish());
        this.overlay.addEventListener('click', (event) => {
            if (event.target === this.overlay) this.finish();
        });
        document.addEventListener('keydown', this.onKeyDown);

        this.render();
        window.setTimeout(() => this.nextBtn?.focus(), 60);
    }

    render() {
        const slide = ONBOARDING_SLIDES[this.index];
        const total = ONBOARDING_SLIDES.length;
        const isLast = this.index === total - 1;

        this.content.innerHTML = `
            <div class="onb-slide">
                <div class="onb-kicker">${slide.kicker}</div>
                <h2>${slide.title}</h2>
                <div class="onb-body">${slide.body}</div>
            </div>
        `;

        this.progress.style.width = `${((this.index + 1) / total) * 100}%`;

        this.dots.innerHTML = ONBOARDING_SLIDES.map((_, i) =>
            `<button type="button" class="onb-dot ${i === this.index ? 'active' : ''}" data-index="${i}" aria-label="Ir para o slide ${i + 1}"></button>`
        ).join('');
        this.dots.querySelectorAll('.onb-dot').forEach((dot) => {
            dot.addEventListener('click', () => this.go(Number(dot.dataset.index)));
        });

        this.prevBtn.style.visibility = this.index === 0 ? 'hidden' : 'visible';
        this.nextBtn.textContent = isLast ? 'Começar agora' : 'Próximo';
        this.nextBtn.classList.toggle('onb-start', isLast);

        this.content.querySelector('.onb-slide').classList.add('onb-enter');
    }

    go(index) {
        if (!this.overlay) return;
        this.index = Math.max(0, Math.min(index, ONBOARDING_SLIDES.length - 1));
        this.render();
    }

    next() {
        if (this.index >= ONBOARDING_SLIDES.length - 1) {
            this.finish(true);
            return;
        }
        this.go(this.index + 1);
    }

    prev() {
        this.go(this.index - 1);
    }

    handleKey(event) {
        if (!this.overlay) return;
        if (event.key === 'ArrowRight') {
            event.preventDefault();
            this.next();
        } else if (event.key === 'ArrowLeft') {
            event.preventDefault();
            this.prev();
        } else if (event.key === 'Escape') {
            this.finish();
        }
    }

    finish(startLesson = false) {
        localStorage.setItem(ONBOARDING_KEY, ONBOARDING_VERSION);
        document.removeEventListener('keydown', this.onKeyDown);
        if (this.overlay) {
            this.overlay.remove();
            this.overlay = null;
        }

        if (!startLesson) return;

        // Leva ao mentor com a mensagem de abertura já escrita (sem enviar sozinho).
        if (window.appRouter) {
            window.appRouter.navigateTo('page-mentor');
        }
        const input = document.getElementById('chat-input-text');
        if (input) {
            input.value = 'Vamos começar do começo. Iniciando o curso agora.';
            input.dispatchEvent(new Event('input'));
            input.focus();
        }
    }
}

document.addEventListener('DOMContentLoaded', () => {
    window.onboarding = new Onboarding();
    window.onboarding.init();
});
