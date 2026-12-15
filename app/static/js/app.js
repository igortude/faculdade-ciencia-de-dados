/**
 * ADSU — AI & Data Skills University
 * Core client-side JavaScript application logic, SPA router, and API integrations.
 * Phase 4: Memória & Pesquisa implementation.
 */

// =============================================================
// Markdown seguro — sanitiza a saída do modelo antes do innerHTML
// =============================================================
// O conteúdo exibido vem do modelo local e de material indexado (PDFs,
// páginas web). Sem sanitização, um trecho malicioso pode virar HTML
// executável (XSS) no navegador. Todo Markdown passa por aqui.
function escapeHtmlText(text) {
    return String(text == null ? '' : text)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

function renderMarkdown(md) {
    const text = (md == null) ? '' : String(md);
    let html;
    if (typeof marked !== 'undefined' && typeof marked.parse === 'function') {
        html = marked.parse(text);
    } else {
        return escapeHtmlText(text);
    }
    if (typeof DOMPurify !== 'undefined' && typeof DOMPurify.sanitize === 'function') {
        return DOMPurify.sanitize(html, { USE_PROFILES: { html: true } });
    }
    // Fallback: se o DOMPurify não carregar, exibe texto puro em vez de HTML.
    return escapeHtmlText(text);
}

/**
 * Lê um stream SSE da ADSU (`data: <trecho>\n\n`, encerrando com `data: [DONE]`).
 *
 * O pedaço que chegou cortado no meio de uma linha fica no buffer até o
 * próximo read: sem isso, um token partido entre dois chunks era perdido e a
 * aula terminava com frases faltando.
 *
 * Devolve o texto completo; `aoAtualizar` recebe o acumulado a cada frame.
 */
async function consumirSse(response, aoAtualizar) {
    const reader = response.body.getReader();
    const decoder = new TextDecoder('utf-8');
    let buffer = '';
    let texto = '';
    let terminou = false;

    while (!terminou) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const blocos = buffer.split('\n\n');
        buffer = blocos.pop();  // frame incompleto: espera o resto

        for (const bloco of blocos) {
            for (const linha of bloco.split('\n')) {
                if (!linha.startsWith('data: ')) continue;
                const token = linha.slice(6);
                if (token.trim() === '[DONE]') {
                    terminou = true;
                    break;
                }
                texto += token.replace(/\\n/g, '\n');
                if (aoAtualizar) aoAtualizar(texto);
            }
            if (terminou) break;
        }
    }

    return texto;
}

// Aviso flutuante usado por todas as telas. A mensagem entra como texto,
// nunca como HTML: algumas trazem o "detail" devolvido pelo servidor.
function mostrarAviso(message) {
    let container = document.getElementById('toast-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        Object.assign(container.style, {
            position: 'fixed', bottom: '20px', right: '20px', zIndex: '9999',
            display: 'flex', flexDirection: 'column', gap: '10px',
        });
        document.body.appendChild(container);
    }
    const toast = document.createElement('div');
    toast.className = 'streak-toast active';
    Object.assign(toast.style, { position: 'relative', bottom: '0', right: '0' });
    const texto = document.createElement('span');
    texto.className = 'toast-text';
    texto.textContent = String(message ?? '');
    toast.appendChild(texto);
    container.appendChild(toast);
    setTimeout(() => {
        toast.classList.remove('active');
        setTimeout(() => toast.remove(), 400);
    }, 3000);
}

// =============================================================
// AutoPair — bracket & quote auto-completion for code textareas
// =============================================================
class AutoPair {
    constructor() {
        this.pairs = {
            '{': '}',
            '[': ']',
            '(': ')',
            '"': '"',
            "'": "'"
        };
        this.structuralPairs = { '{': '}', '[': ']', '(': ')' };
        this.closers = new Set(Object.values(this.pairs));
        this.openers = new Set(Object.keys(this.pairs));
    }

    /** Attach auto-pair behavior to a textarea element. */
    attach(textarea) {
        if (!textarea) return;
        textarea.addEventListener('keydown', (e) => this._handleKeydown(e));
    }

    _handleKeydown(e) {
        const ta = e.target;
        const start = ta.selectionStart;
        const end   = ta.selectionEnd;
        const value = ta.value;
        const key   = e.key;

        // ── Tab → 4 spaces (prevent focus loss) ──────────────────────
        if (key === 'Tab') {
            e.preventDefault();
            this._insert(ta, start, end, '    ', 4);
            return;
        }

        // ── Auto-close opening delimiters ─────────────────────────────
        if (this.openers.has(key)) {
            // If text is selected, wrap selection with the pair
            if (start !== end) {
                e.preventDefault();
                const selected = value.substring(start, end);
                const closer = this.pairs[key];
                this._replaceSelection(ta, start, end, key + selected + closer, start + 1, end + 1);
                return;
            }

            // For quotes: if next char is already the same quote, just skip over
            if ((key === '"' || key === "'") && value[start] === key) {
                e.preventDefault();
                ta.setSelectionRange(start + 1, start + 1);
                return;
            }

            // Don't auto-close if next char is a word character (avoid breaking typing)
            const nextChar = value[start];
            if (nextChar && /\w/.test(nextChar) && key !== '"' && key !== "'") {
                return; // let browser handle normally
            }

            e.preventDefault();
            const closer = this.pairs[key];
            this._insert(ta, start, end, key + closer, 1);
            return;
        }

        // ── Skip over existing closing delimiter ─────────────────────
        if (this.closers.has(key) && start === end && value[start] === key) {
            // Only skip for structural pairs (not quotes, which may be mid-word)
            if (this.structuralPairs[this._openerOf(key)]) {
                e.preventDefault();
                ta.setSelectionRange(start + 1, start + 1);
                return;
            }
        }

        // ── Backspace: delete both chars if cursor is between a pair ──
        if (key === 'Backspace' && start === end && start > 0) {
            const prev = value[start - 1];
            const next = value[start];
            if (this.openers.has(prev) && this.pairs[prev] === next) {
                e.preventDefault();
                const before = value.substring(0, start - 1);
                const after  = value.substring(start + 1);
                ta.value = before + after;
                ta.setSelectionRange(start - 1, start - 1);
                ta.dispatchEvent(new Event('input'));
                return;
            }
        }

        // ── Enter: smart indent between structural pair ───────────────
        if (key === 'Enter' && start === end) {
            const prev = value[start - 1];
            const next = value[start];
            if (this.structuralPairs[prev] === next) {
                e.preventDefault();
                // Detect current line indentation
                const lineStart  = value.lastIndexOf('\n', start - 1) + 1;
                const currentLine = value.substring(lineStart, start);
                const indent      = currentLine.match(/^(\s*)/)[1];
                const inner       = indent + '    '; // 4-space indent
                const before = value.substring(0, start);
                const after  = value.substring(end);
                ta.value = before + '\n' + inner + '\n' + indent + after;
                // Place cursor at the indented inner line
                ta.setSelectionRange(start + 1 + inner.length, start + 1 + inner.length);
                ta.dispatchEvent(new Event('input'));
                return;
            }
        }
    }

    _openerOf(closer) {
        for (const [o, c] of Object.entries(this.pairs)) {
            if (c === closer) return o;
        }
        return null;
    }

    _insert(ta, start, end, text, cursorOffset) {
        const before = ta.value.substring(0, start);
        const after  = ta.value.substring(end);
        ta.value = before + text + after;
        ta.setSelectionRange(start + cursorOffset, start + cursorOffset);
        ta.dispatchEvent(new Event('input'));
    }

    _replaceSelection(ta, start, end, text, cursorStart, cursorEnd) {
        const before = ta.value.substring(0, start);
        const after  = ta.value.substring(end);
        ta.value = before + text + after;
        ta.setSelectionRange(cursorStart, cursorEnd);
        ta.dispatchEvent(new Event('input'));
    }
}

const autoPair = new AutoPair();

class AppRouter {
    constructor() {
        this.navItems = document.querySelectorAll('.nav-item');
        this.pageViews = document.querySelectorAll('.page-view');
        this.init();
    }

    init() {
        // Handle nav item clicks
        this.navItems.forEach(item => {
            item.addEventListener('click', (e) => {
                e.preventDefault();
                const targetId = item.getAttribute('data-target');
                this.navigateTo(targetId);
            });
        });

        // Load active page from localStorage or default to dashboard
        const cachedPage = localStorage.getItem('adsu_active_page') || 'page-dashboard';
        this.navigateTo(cachedPage);
    }

    navigateTo(pageId) {
        // Exit fullscreen classroom if navigating away from lessons
        if (pageId !== 'page-aulas' && window.lessonViewer) {
            window.lessonViewer.exitFullscreen();
        }

        // Save current exercise draft before navigating away
        if (pageId !== 'page-exercicios' && window.exerciseManager) {
            window.exerciseManager.saveCurrentDraft();
        }

        // Deactivate all nav items and pages
        this.navItems.forEach(item => item.classList.remove('active'));
        this.pageViews.forEach(view => view.classList.remove('active'));

        // Activate target page
        const targetPage = document.getElementById(pageId);
        if (targetPage) {
            targetPage.classList.add('active');
            
            // Highlight matching nav item
            const navItem = document.querySelector(`.nav-item[data-target="${pageId}"]`);
            if (navItem) {
                navItem.classList.add('active');
            }

            // Cache current state
            localStorage.setItem('adsu_active_page', pageId);

            // Execute page-specific initialization if available
            if (pageId === 'page-dashboard' && window.adsuApp) {
                window.adsuApp.loadDashboardStats();
            }
            if (pageId === 'page-revisoes' && window.revisionManager) {
                window.revisionManager.loadPendingReviews();
            }
            if (pageId === 'page-projetos' && window.projectManager) {
                window.projectManager.loadActiveProject();
            }
            if (pageId === 'page-acervo' && window.acervoManager) {
                window.acervoManager.load();
            }
        }
    }
}

class LessonViewer {
    constructor(app) {
        this.app = app;
        this.topicInput = document.getElementById('lesson-topic-input');
        this.generateBtn = document.getElementById('btn-generate-lesson');
        this.topicsList = document.getElementById('lesson-topics-list');
        this.emptyState = document.getElementById('lesson-empty-state');
        this.activeContainer = document.getElementById('lesson-active-container');
        this.titleText = document.getElementById('lesson-title-text');
        this.modelBadge = document.getElementById('lesson-model-badge');
        this.progressBar = document.getElementById('lesson-progress-bar');
        this.progressFill = this.progressBar ? this.progressBar.querySelector('.progress-fill') : null;
        this.streamOutput = document.getElementById('lesson-stream-output');
        this.actionBar = document.getElementById('lesson-action-bar');
        
        this.currentTopic = '';
        this.generatedContent = '';
        this.extractedExercises = [];

        this.versionBar = document.getElementById('lesson-version-bar');
        this.versionSelect = document.getElementById('lesson-version-select');
        this.newVersionBtn = document.getElementById('btn-new-lesson-version');
        this.versionHint = document.getElementById('lesson-version-hint');
        this.versions = [];
        this.versionsMax = 5;
        this.currentVersionId = null;
        this.currentVariant = 0;
        this.currentModule = 1;
        this.lessonAbort = null;  // requisição de aula em andamento

        this.courseSelect = document.getElementById('lesson-course-select');
        this.course = localStorage.getItem('adsu_selected_course') || 'data-science';
        this.currentCourse = this.course;

        this.audioBtn = document.getElementById('btn-listen-lesson');
        this.audioEl = document.getElementById('lesson-audio');
        this.voiceSelect = document.getElementById('lesson-voice-select');
        this.audioSource = null;   // URL (aula curada) ou blob: (texto livre)
        this.audioLoading = false;

        this.playerEl = document.getElementById('lesson-audio-player');
        this.seekEl = document.getElementById('audio-seek');
        this.timeAtualEl = document.getElementById('audio-time-atual');
        this.timeTotalEl = document.getElementById('audio-time-total');
        this.playBtn = document.getElementById('btn-audio-toggle');
        this.rateEl = document.getElementById('audio-rate');
        this.seekArrastando = false;

        this.init();
    }

    init() {
        if (this.generateBtn) {
            this.generateBtn.addEventListener('click', () => {
                const topic = this.topicInput.value.trim();
                if (topic) this.generateLesson(topic);
            });
        }
        
        // Listen to Escape key to exit fullscreen
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && this.activeContainer && this.activeContainer.classList.contains('fullscreen')) {
                this.toggleFullscreen();
            }
        });

        this.loadSuggestedTopics();

        if (this.courseSelect) {
            this.courseSelect.value = this.course;
            this.courseSelect.addEventListener('change', () => {
                this.course = this.courseSelect.value;
                localStorage.setItem('adsu_selected_course', this.course);
                this.loadSuggestedTopics();
                this.syncVoiceOptions(this.course);
                // Mantém o painel na mesma trilha do seletor
                this.app.loadStudentProgress();
                this.app.loadSuggestNext();
            });
        }

        if (this.voiceSelect) {
            // A voz depende do idioma da trilha: narração em inglês com voz de
            // português atrapalha justamente a aula de inglês técnico.
            this.syncVoiceOptions(this.course);
            this.voiceSelect.addEventListener('change', () => {
                localStorage.setItem(this.chaveVoz(this.course), this.voiceSelect.value);
                // Voz nova: descarta o áudio atual; o próximo play gera de novo,
                // já com a voz escolhida.
                this.stopAudio();
            });
        }

        this.conectarEventosAudio();
        this.initAudioPlayer();

        if (this.versionSelect) {
            this.versionSelect.addEventListener('change', () => this.trocarVersao());
        }
        if (this.newVersionBtn) {
            this.newVersionBtn.addEventListener('click', () => this.gerarNovaVersao());
        }

        const backdrop = document.getElementById('lesson-fullscreen-backdrop');
        if (backdrop) backdrop.addEventListener('click', () => this.exitFullscreen());
    }

    conectarEventosAudio() {
        // A fonte pode ser trocada por um elemento novo (streaming -> arquivo
        // com duração conhecida), então os eventos são ligados por elemento.
        if (!this.audioEl) return;
        const audio = this.audioEl;
        this.updateAudioLabel('🔊 Ouvir Aula');

        audio.addEventListener('playing', () => {
            this.updateAudioLabel('⏸ Pausar');
            this.mostrarPlayer();
            if (this.playBtn) this.playBtn.innerText = '⏸';
        });
        audio.addEventListener('pause', () => {
            if (!audio.ended) this.updateAudioLabel('▶️ Continuar');
            if (this.playBtn && !audio.ended) this.playBtn.innerText = '▶';
        });
        audio.addEventListener('ended', () => {
            this.updateAudioLabel('🔊 Ouvir Aula');
            if (this.playBtn) this.playBtn.innerText = '▶';
            if (this.seekEl) this.seekEl.value = '0';
            if (this.timeAtualEl) this.timeAtualEl.innerText = '0:00';
        });
        audio.addEventListener('error', () => {
            if (this.audioSource) this.app.showToast('🔇 Não foi possível carregar o áudio da aula.');
            this.audioLoading = false;
            this.pararDeAcompanharPreparo();
            this.updateAudioLabel('🔊 Ouvir Aula');
            this.esconderPlayer();
        });
        // `playbackRate` volta a 1 quando o <audio> recebe fonte nova.
        audio.addEventListener('loadedmetadata', () => {
            audio.playbackRate = parseFloat(this.rateEl && this.rateEl.value) || 1;
            this.atualizarBarraAudio();
        });
        audio.addEventListener('durationchange', () => this.atualizarBarraAudio());
        audio.addEventListener('timeupdate', () => this.atualizarBarraAudio());
    }

    initAudioPlayer() {
        if (!this.playerEl || !this.audioEl) return;

        if (this.rateEl) {
            const taxa = localStorage.getItem('adsu_audio_rate') || '1';
            this.rateEl.value = taxa;
            this.rateEl.addEventListener('change', () => {
                const valor = parseFloat(this.rateEl.value) || 1;
                this.audioEl.playbackRate = valor;
                localStorage.setItem('adsu_audio_rate', String(valor));
            });
        }

        if (this.playBtn) this.playBtn.addEventListener('click', () => this.toggleAudio());

        const voltar = document.getElementById('btn-audio-back');
        if (voltar) voltar.addEventListener('click', () => this.pularAudio(-10));

        const avancar = document.getElementById('btn-audio-forward');
        if (avancar) avancar.addEventListener('click', () => this.pularAudio(10));

        if (this.seekEl) {
            // Enquanto a barra é arrastada, o `timeupdate` não pode puxá-la de volta.
            this.seekEl.addEventListener('pointerdown', () => { this.seekArrastando = true; });
            this.seekEl.addEventListener('input', () => {
                if (!this.audioEl.duration) return;
                const segundos = (parseInt(this.seekEl.value, 10) / 1000) * this.audioEl.duration;
                if (this.timeAtualEl) this.timeAtualEl.innerText = this.formatarTempo(segundos);
            });
            const soltar = () => {
                this.seekArrastando = false;
                this.buscarAudio();
            };
            this.seekEl.addEventListener('change', soltar);
            this.seekEl.addEventListener('pointerup', soltar);
        }
    }

    acompanharPreparo(url, params) {
        // Enquanto o MP3 não está completo, o servidor responde em streaming:
        // o navegador não recebe tamanho, `duration` fica Infinity e a barra
        // não tem escala. Quando o arquivo fica pronto, a troca libera a barra.
        this.pararDeAcompanharPreparo();
        let tentativas = 0;

        this._audioWatch = setInterval(async () => {
            tentativas += 1;
            if (this.audioSource !== url || Number.isFinite(this.audioEl.duration) || tentativas > 150) {
                this.pararDeAcompanharPreparo();
                return;
            }
            try {
                const resposta = await fetch(`${this.app.baseUrl}/api/tts/ready?${params}`, { cache: 'no-store' });
                if (!resposta.ok) return;
                const dados = await resposta.json();
                if (dados.pronto) {
                    this.pararDeAcompanharPreparo();
                    await this.trocarParaArquivo(url);
                }
            } catch (e) {
                // Servidor ocupado: tenta de novo no próximo ciclo.
            }
        }, 2000);
    }

    pararDeAcompanharPreparo() {
        if (this._audioWatch) {
            clearInterval(this._audioWatch);
            this._audioWatch = null;
        }
    }

    async trocarParaArquivo(url) {
        if (!this.audioEl || this.audioSource !== url) return;
        if (Number.isFinite(this.audioEl.duration)) return;

        const posicao = this.audioEl.currentTime || 0;
        const tocando = !this.audioEl.paused && !this.audioEl.ended;
        const taxa = this.audioEl.playbackRate || 1;

        // Elemento novo em vez de trocar o `src` do que está tocando: o Chrome
        // tratava a troca como recarga e voltava para 0. Aqui o arquivo carrega
        // já na posição da escuta e só então substitui o streaming.
        const novo = document.createElement('audio');
        novo.id = 'lesson-audio';
        novo.preload = 'auto';
        novo.src = url;

        try {
            await new Promise((resolve, reject) => {
                novo.addEventListener('canplay', resolve, { once: true });
                novo.addEventListener('error', () => reject(new Error('áudio não carregou')), { once: true });
                novo.load();
            });
        } catch (e) {
            return;  // segue no streaming, sem barra de posição
        }

        if (this.audioSource !== url) return;  // trocou de aula durante o preparo

        novo.playbackRate = taxa;
        try {
            novo.currentTime = Math.min(posicao, novo.duration || posicao);
        } catch (e) {
            // Arquivo mais curto que a posição: começa do início.
        }

        const antigo = this.audioEl;
        antigo.pause();
        antigo.removeAttribute('src');
        antigo.load();
        antigo.replaceWith(novo);
        this.audioEl = novo;
        this.conectarEventosAudio();

        if (tocando) {
            try { await novo.play(); } catch (e) { /* pausa manual do aluno */ }
        }
        this.atualizarBarraAudio();
    }

    formatarTempo(segundos) {
        if (!Number.isFinite(segundos) || segundos < 0) return '0:00';
        const total = Math.floor(segundos);
        const horas = Math.floor(total / 3600);
        const minutos = Math.floor((total % 3600) / 60);
        const seg = String(total % 60).padStart(2, '0');
        if (horas) return `${horas}:${String(minutos).padStart(2, '0')}:${seg}`;
        return `${minutos}:${seg}`;
    }

    atualizarBarraAudio() {
        if (!this.audioEl) return;
        const duracao = this.audioEl.duration || 0;
        const conhecida = Number.isFinite(duracao) && duracao > 0;

        if (this.timeTotalEl) {
            this.timeTotalEl.innerText = conhecida ? this.formatarTempo(duracao) : '--:--';
        }
        if (this.seekEl) {
            // Streaming sem tamanho conhecido: a barra não tem escala ainda.
            this.seekEl.disabled = !conhecida;
            this.seekEl.title = conhecida
                ? 'Arraste para ir a qualquer ponto da aula'
                : 'A barra libera quando a narração terminar de ser preparada';
        }
        if (this.timeAtualEl) this.timeAtualEl.innerText = this.formatarTempo(this.audioEl.currentTime || 0);
        if (!conhecida || this.seekArrastando) return;
        if (this.seekEl) {
            this.seekEl.value = String(Math.round((this.audioEl.currentTime / duracao) * 1000));
        }
    }

    buscarAudio() {
        if (!this.audioEl || !this.audioEl.duration || !this.seekEl) return;
        const segundos = (parseInt(this.seekEl.value, 10) / 1000) * this.audioEl.duration;
        this.audioEl.currentTime = Math.max(0, Math.min(segundos, this.audioEl.duration));
        this.atualizarBarraAudio();
    }

    pularAudio(delta) {
        if (!this.audioEl || !Number.isFinite(this.audioEl.currentTime)) return;
        let destino = this.audioEl.currentTime + delta;
        // Sem duração conhecida (streaming), o limite é o próprio destino:
        // voltar 10 s continua funcionando, que é o caso de "repetir o trecho".
        if (Number.isFinite(this.audioEl.duration)) {
            destino = Math.min(destino, this.audioEl.duration);
        }
        this.audioEl.currentTime = Math.max(0, destino);
        this.atualizarBarraAudio();
    }

    mostrarPlayer() {
        if (this.playerEl) this.playerEl.style.display = 'flex';
    }

    esconderPlayer() {
        if (this.playerEl) this.playerEl.style.display = 'none';
    }

    updateAudioLabel(texto) {
        if (this.audioBtn) this.audioBtn.innerText = texto;
    }

    audioParams(voz) {
        return new URLSearchParams({
            course: this.currentCourse || this.course,
            semester: this.currentSemester ?? 0,
            topic: this.currentTopic || '',
            voice: voz || this.vozAtual()
        });
    }

    // Cada trilha guarda a própria voz: quem ouve IA em português e inglês
    // técnico em inglês não quer trocar a voz a cada mudança de trilha.
    chaveVoz(curso) {
        return `adsu_lesson_voice_${curso || this.course || 'data-science'}`;
    }

    vozAtual() {
        if (this.voiceSelect && this.voiceSelect.value) return this.voiceSelect.value;
        return this.course === 'technical-english' ? 'aria' : 'francisca';
    }

    syncVoiceOptions(curso) {
        if (!this.voiceSelect) return;
        const ingles = (curso || this.course) === 'technical-english';
        const vozes = ingles
            ? [['aria', 'Voz: Aria (en-US)'], ['guy', 'Voz: Guy (en-US)'], ['sonia', 'Voz: Sonia (en-GB)']]
            : [['francisca', 'Voz: Francisca'], ['antonio', 'Voz: Antônio'], ['thalita', 'Voz: Thalita']];
        this.voiceSelect.innerHTML = vozes
            .map(([valor, rotulo]) => `<option value="${valor}">${rotulo}</option>`)
            .join('');
        const salva = localStorage.getItem(this.chaveVoz(curso || this.course));
        this.voiceSelect.value = vozes.some(([valor]) => valor === salva) ? salva : vozes[0][0];
    }

    stopAudio() {
        if (!this.audioEl) return;
        this.pararDeAcompanharPreparo();
        this.audioEl.pause();
        this.audioEl.removeAttribute('src');
        this.audioEl.load();
        if (this.audioSource && this.audioSource.startsWith('blob:')) {
            URL.revokeObjectURL(this.audioSource);
        }
        this.audioSource = null;
        this.audioLoading = false;
        this.updateAudioLabel('🔊 Ouvir Aula');
        this.esconderPlayer();
        if (this.playBtn) this.playBtn.innerText = '▶';
        if (this.seekEl) this.seekEl.value = '0';
        if (this.timeAtualEl) this.timeAtualEl.innerText = '0:00';
        if (this.timeTotalEl) this.timeTotalEl.innerText = '0:00';
    }

    async toggleAudio() {
        if (!this.audioEl) return;

        // Já tem áudio carregado: só alterna play/pause.
        if (this.audioSource) {
            if (this.audioEl.paused) {
                try { await this.audioEl.play(); } catch (e) { console.error(e); }
            } else {
                this.audioEl.pause();
            }
            return;
        }

        if (!this.generatedContent) {
            this.app.showToast('📖 Abra uma aula antes de pedir a narração.');
            return;
        }

        const voz = this.vozAtual();

        // Aula curada é narrada pelo servidor, em streaming.
        const params = this.audioParams(voz);
        const url = `${this.app.baseUrl}/api/tts/lesson?${params}`;

        this.audioLoading = true;
        this.updateAudioLabel('⏳ Gerando áudio...');

        try {
            // warm responde se a aula é curada e, de quebra, já encomenda o áudio.
            const info = await fetch(`${this.app.baseUrl}/api/tts/warm?${params}`)
                .then(r => r.ok ? r.json() : { preparando: false });

            if (info.preparando) {
                this.audioSource = url;
                this.audioEl.src = url;
                await this.audioEl.play();
                if (!info.pronto) this.acompanharPreparo(url, params);
                return;
            }
        } catch (e) {
            // segue para o fallback
        }

        // Fallback: narra o texto que está na tela (aula gerada, não curada).
        try {
            const resposta = await fetch(`${this.app.baseUrl}/api/tts`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text: this.generatedContent, voice: voz })
            });
            if (!resposta.ok) throw new Error('TTS indisponível');

            const blob = await resposta.blob();
            this.audioSource = URL.createObjectURL(blob);
            this.audioEl.src = this.audioSource;
            await this.audioEl.play();
        } catch (e) {
            console.error('Falha na narração:', e);
            this.audioLoading = false;
            this.updateAudioLabel('🔊 Ouvir Aula');
            this.app.showToast('🔇 Narração indisponível agora. Verifique a internet e tente de novo.');
        }
    }

    async loadSuggestedTopics() {
        if (!this.topicsList) return;
        try {
            const response = await fetch(`${this.app.baseUrl}/api/lesson/topics?course=${encodeURIComponent(this.course)}`);
            if (!response.ok) throw new Error('Falha ao obter tópicos');
            const data = await response.json();
            
            this.topicsList.innerHTML = '';
            const stageLabel = data.stage_label || 'Semestre';
            const stageTitles = data.stage_titles || {};
            
            // Render suggested topics by stage/semester
            for (const sem in data.topics) {
                const group = document.createElement('div');
                group.className = 'topic-semester-group';
                
                const label = document.createElement('span');
                label.innerText = stageTitles[sem] || `${stageLabel} ${sem}`;
                group.appendChild(label);
                
                data.topics[sem].forEach(t => {
                    const item = document.createElement('div');
                    item.className = 'lesson-topic-item';
                    item.innerHTML = `<span class="topic-icon">${t.icon}</span> ${t.topic}`;
                    item.addEventListener('click', () => {
                        if (this.topicInput) {
                            this.topicInput.value = t.topic;
                            this.generateLesson(t.topic, parseInt(sem), t.module);
                        }
                    });
                    group.appendChild(item);
                });
                
                this.topicsList.appendChild(group);
            }
        } catch (error) {
            console.error('Erro ao carregar tópicos sugeridos:', error);
            this.topicsList.innerHTML = '<p style="font-size:12px;color:var(--color-danger);text-align:center;">Erro ao carregar tópicos.</p>';
        }
    }

    async generateLesson(topic, semester = 1, module = 1, course = null, variante = 0) {
        if (!this.activeContainer || !this.emptyState) return;

        const activeCourse = course || this.course;
        this.currentCourse = activeCourse;
        this.currentTopic = topic;
        this.currentModule = module || 1;
        this.generatedContent = '';
        this.extractedExercises = [];
        this.currentSemester = semester;
        this.currentVersionId = null;
        this.currentVariant = variante;
        this.versions = [];
        this.esconderVersoes();
        this.syncVoiceOptions(activeCourse);
        this.stopAudio();
        
        // Show loading / active view
        this.emptyState.style.display = 'none';
        this.activeContainer.style.display = 'flex';
        this.titleText.innerText = variante
            ? `Nova versão ${variante} de: ${topic}`
            : `Gerando: ${topic}`;
        this.streamOutput.innerHTML = '<div style="color:var(--text-muted)">Iniciando conexão com o Mentor...</div>';
        if (this.progressFill) {
            this.progressFill.style.width = '10%';
            this.progressBar.classList.add('animating');
        }
        if (this.actionBar) this.actionBar.style.display = 'none';
        if (this.generateBtn) this.generateBtn.disabled = true;

        // Auto detect model badge
        const isCode = this.app.detectCodeContext(topic);
        this.updateModelBadge(isCode ? 'coder' : 'mentor');

        // Uma geração por vez: se outra aula começa antes desta terminar, a
        // anterior é cancelada — evita gastar tokens e deixar a tela presa em
        // "Gerando" quando o clique dispara duas requisições.
        if (this.lessonAbort) this.lessonAbort.abort();
        const controle = new AbortController();
        this.lessonAbort = controle;

        try {
            const selectedModel = localStorage.getItem('adsu_selected_mentor_model');
            const payload = { topic, semester, module, course: this.currentCourse, variante };
            if (selectedModel) payload.model = selectedModel;

            const response = await fetch(`${this.app.baseUrl}/api/lesson/generate`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload),
                signal: controle.signal
            });

            if (!response.ok) throw new Error('Erro ao solicitar geração de aula');

            this.streamOutput.innerHTML = '';

            if (this.progressFill) this.progressFill.style.width = '30%';

            const accumulated = await consumirSse(response, (parcial) => {
                this.generatedContent = parcial;
                this.streamOutput.innerHTML = renderMarkdown(parcial);

                // Progressive highlight
                this.streamOutput.querySelectorAll('pre code').forEach((block) => {
                    hljs.highlightElement(block);
                });

                // Keep scroll near bottom during generation
                const panel = this.streamOutput.parentElement;
                panel.scrollTop = panel.scrollHeight;
            });

            // Success finalization
            if (this.progressFill) this.progressFill.style.width = '100%';
            this.progressBar.classList.remove('animating');
            if (this.actionBar) this.actionBar.style.display = 'flex';
            this.titleText.innerText = topic;

            // Durante o streaming o painel desce sozinho; ao terminar, volta ao
            // começo para a aula ser lida da primeira seção.
            if (this.streamOutput && this.streamOutput.parentElement) {
                this.streamOutput.parentElement.scrollTop = 0;
            }

            // Store generated sections for later indexing on completion
            this.currentSemester = semester;
            this.lessonSections = this.parseLessonSections(accumulated);
            
            // Show complete button
            const completeBtn = document.getElementById('btn-complete-lesson');
            if (completeBtn) completeBtn.style.display = 'inline-flex';
            
            // Set context for Mentor Chat
            this.app.setLessonContext(topic, accumulated);
            
            // Extract exercises from the generated text
            this.extractExercisesFromContent(accumulated);

            // Histórico: guarda esta explicação e mostra o seletor de versões.
            // Se a gravação falhar, a aula continua na tela normalmente.
            await this.salvarVersao(accumulated);
            await this.carregarVersoes();

        } catch (error) {
            // Cancelamento (outra aula começou) não é erro para o aluno.
            if (error.name === 'AbortError') return;
            console.error('Erro na geração da aula:', error);
            this.streamOutput.innerHTML = `<p style="color:var(--color-danger)">Erro na geração da aula. Verifique se o Ollama está ativo. Detalhes: ${error.message}</p>`;
            this.progressBar.classList.remove('animating');
            if (this.progressFill) this.progressFill.style.width = '0%';
        } finally {
            if (this.lessonAbort === controle) {
                this.lessonAbort = null;
                if (this.generateBtn) this.generateBtn.disabled = false;
            }
        }
    }

    esconderVersoes() {
        if (this.versionBar) this.versionBar.style.display = 'none';
        if (this.versionSelect) {
            this.versionSelect.innerHTML = '';
            this.versionSelect.disabled = false;
        }
        if (this.versionHint) this.versionHint.innerText = '';
    }

    async salvarVersao(conteudo) {
        if (!conteudo || !this.currentTopic) return null;
        try {
            const resposta = await fetch(`${this.app.baseUrl}/api/lesson/versions`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    topic: this.currentTopic,
                    course: this.currentCourse || 'data-science',
                    semester: this.currentSemester ?? 1,
                    module: this.currentModule || 1,
                    content: conteudo,
                    model: localStorage.getItem('adsu_selected_mentor_model') || null
                })
            });
            if (!resposta.ok) throw new Error(`HTTP ${resposta.status}`);
            const dados = await resposta.json();
            this.currentVersionId = dados.version.id;
            this.currentVariant = dados.version.variant;
            return dados.version;
        } catch (erro) {
            console.error('Falha ao guardar versão da aula:', erro);
            this.app.showToast('⚠️ Aula gerada, mas não deu para guardar no histórico de versões.');
            return null;
        }
    }

    async carregarVersoes() {
        if (!this.versionSelect || !this.currentTopic) return;
        const params = new URLSearchParams({
            topic: this.currentTopic,
            course: this.currentCourse || 'data-science'
        });
        try {
            const resposta = await fetch(`${this.app.baseUrl}/api/lesson/versions?${params}`);
            if (!resposta.ok) throw new Error(`HTTP ${resposta.status}`);
            const dados = await resposta.json();
            this.versions = dados.versions || [];
            this.versionsMax = dados.max || this.versionsMax;
            this.renderizarVersoes();
        } catch (erro) {
            console.error('Falha ao carregar versões da aula:', erro);
        }
    }

    renderizarVersoes() {
        if (!this.versionBar || !this.versionSelect) return;
        if (!this.versions.length) {
            this.esconderVersoes();
            return;
        }
        this.versionSelect.innerHTML = this.versions.map(v => {
            const rotulo = v.variant === 1 ? 'Versão 1 (original)' : `Versão ${v.variant}`;
            return `<option value="${v.id}">${rotulo} · ${this.formatarDataVersao(v.created_at)}</option>`;
        }).join('');
        if (this.currentVersionId) {
            this.versionSelect.value = String(this.currentVersionId);
        }
        this.versionBar.style.display = 'flex';
        if (this.versionHint) {
            const total = this.versions.length;
            this.versionHint.innerText = total >= this.versionsMax
                ? `${total} guardadas — a mais antiga sai na próxima`
                : `${total} de ${this.versionsMax} guardadas`;
        }
    }

    formatarDataVersao(iso) {
        const data = new Date(iso);
        if (Number.isNaN(data.getTime())) return '';
        const hoje = new Date();
        const hora = data.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });
        if (data.toDateString() === hoje.toDateString()) return hora;
        const dia = data.toLocaleDateString('pt-BR', { day: '2-digit', month: '2-digit' });
        return `${dia} ${hora}`;
    }

    gerarNovaVersao() {
        if (!this.currentTopic || (this.newVersionBtn && this.newVersionBtn.disabled)) return;
        const maiorSalva = this.versions.reduce(
            (maior, v) => Math.max(maior, v.variant || 0),
            this.currentVariant || 0
        );
        this.generateLesson(
            this.currentTopic,
            this.currentSemester ?? 1,
            this.currentModule || 1,
            this.currentCourse || 'data-science',
            maiorSalva + 1
        );
    }

    async trocarVersao() {
        if (!this.versionSelect) return;
        const id = parseInt(this.versionSelect.value, 10);
        if (!id || id === this.currentVersionId) return;
        await this.carregarVersao(id);
    }

    async carregarVersao(id) {
        if (!id) return;
        if (this.versionSelect) this.versionSelect.disabled = true;
        try {
            const resposta = await fetch(`${this.app.baseUrl}/api/lesson/versions/${id}`);
            if (!resposta.ok) throw new Error(`HTTP ${resposta.status}`);
            const versao = await resposta.json();

            this.stopAudio();
            this.currentVersionId = versao.id;
            this.currentVariant = versao.variant;
            this.currentTopic = versao.topic || this.currentTopic;
            this.currentCourse = versao.course || this.currentCourse;
            this.currentSemester = versao.semester;
            this.currentModule = versao.module;
            this.titleText.innerText = this.currentTopic;
            this.aplicarConteudoNoPainel(versao.content);
            if (this.versionSelect) this.versionSelect.value = String(versao.id);
        } catch (erro) {
            console.error('Falha ao abrir versão da aula:', erro);
            this.app.showToast('⚠️ Não foi possível abrir essa versão da aula.');
        } finally {
            if (this.versionSelect) this.versionSelect.disabled = false;
        }
    }

    aplicarConteudoNoPainel(conteudo) {
        this.generatedContent = conteudo;
        this.streamOutput.innerHTML = renderMarkdown(conteudo);
        this.streamOutput.querySelectorAll('pre code').forEach((block) => {
            hljs.highlightElement(block);
        });
        if (this.progressFill) this.progressFill.style.width = '100%';
        if (this.progressBar) this.progressBar.classList.remove('animating');
        if (this.actionBar) this.actionBar.style.display = 'flex';
        this.lessonSections = this.parseLessonSections(conteudo);
        const completeBtn = document.getElementById('btn-complete-lesson');
        if (completeBtn) completeBtn.style.display = 'inline-flex';
        this.app.setLessonContext(this.currentTopic, conteudo);
        this.extractExercisesFromContent(conteudo);
        if (this.streamOutput && this.streamOutput.parentElement) {
            this.streamOutput.parentElement.scrollTop = 0;
        }
    }

    updateModelBadge(modelType) {
        if (!this.modelBadge) return;
        if (modelType === 'coder') {
            this.modelBadge.className = 'lesson-model-badge coder';
            this.modelBadge.innerText = '⚡ Especialista';
        } else {
            this.modelBadge.className = 'lesson-model-badge mentor';
            this.modelBadge.innerText = '🧠 Mentor';
        }
    }

    extractExercisesFromContent(content) {
        // Agora usamos o parser robusto para obter as seções
        const parsedSections = this.parseLessonSections(content);
        
        let guidedStatement = parsedSections["🧪 Exercício Guiado"] || '';
        let independentStatement = parsedSections["🏆 Exercício Independente"] || '';

        // Conceito esperado genérico ("compreensão prática de X") deixava o
        // validador sem nada concreto para comparar. O objetivo da aula é o
        // resumo mais fiel do que o aluno deveria ter aprendido.
        const objetivo = (parsedSections["🎯 Objetivo da Aula"] || '').trim();
        const baseConceito = `${this.currentTopic}. ${objetivo}`.slice(0, 600);

        const exercises = [];
        
        if (guidedStatement) {
            exercises.push({
                id: 'guided-1',
                type: 'guided',
                topic: this.currentTopic,
                statement: guidedStatement,
                expected_concept: `Passos do exercício guiado. ${baseConceito}`
            });
        }
        
        if (independentStatement) {
            exercises.push({
                id: 'independent-1',
                type: 'independent',
                topic: this.currentTopic,
                statement: independentStatement,
                expected_concept: `Resolução autônoma do desafio. ${baseConceito}`
            });
        }

        this.extractedExercises = exercises;
    }

    practiceExercises() {
        this.exitFullscreen();
        if (this.extractedExercises.length > 0) {
            window.exerciseManager.loadLessonExercises(this.extractedExercises);
        } else {
            // Fallback load default demo exercises
            window.exerciseManager.loadDemoExercises();
        }
        window.appRouter.navigateTo('page-exercicios');
    }

    parseLessonSections(content) {
        const sections = {};
        const headers = [
            "🎯 Objetivo da Aula",
            "💡 Conceito Intuitivo",
            "📚 Explicação Técnica",
            "💻 Código Comentado",
            "📤 Output Esperado",
            "🧪 Exercício Guiado",
            "🏆 Exercício Independente",
            "🔄 Revisão Rápida",
            "➡️ Próximo Passo"
        ];
        
        // Encontra os índices de início de cada cabeçalho oficial no texto
        const matches = [];
        headers.forEach(h => {
            const pattern = `## ${h}`;
            const idx = content.indexOf(pattern);
            if (idx !== -1) {
                matches.push({ header: h, index: idx });
            }
        });
        
        // Ordena os cabeçalhos encontrados pela ordem em que aparecem no texto
        matches.sort((a, b) => a.index - b.index);
        
        // Extrai o conteúdo entre os cabeçalhos oficiais
        for (let i = 0; i < matches.length; i++) {
            const current = matches[i];
            const startIdx = current.index + `## ${current.header}`.length;
            const endIdx = (i + 1 < matches.length) ? matches[i+1].index : content.length;
            
            sections[current.header] = content.substring(startIdx, endIdx).trim();
        }
        return sections;
    }

    async completeLesson() {
        if (!this.currentTopic) return;
        
        const topicId = this.currentTopic.toLowerCase()
            .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
            .replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '');
        
        const completeBtn = document.getElementById('btn-complete-lesson');
        if (completeBtn) {
            completeBtn.disabled = true;
            completeBtn.innerHTML = '⏳ Salvando...';
        }

        try {
            const response = await fetch(`${this.app.baseUrl}/api/lesson/complete`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    topic_id: topicId,
                    score: 100,
                    semester: this.currentSemester ?? 1,
                    course: this.currentCourse || 'data-science',
                    lesson_sections: this.lessonSections || null
                })
            });

            if (!response.ok) throw new Error('Falha ao salvar conclusão');
            const data = await response.json();

            if (completeBtn) {
                completeBtn.innerHTML = '✅ Concluída!';
                completeBtn.classList.add('completed');
            }

            // Refresh dashboard with new data
            if (window.adsuApp) {
                window.adsuApp.loadDashboardStats();
            }

            // Show streak celebration
            if (data.streak > 0) {
                this.showStreakToast(data.streak);
            }
        } catch (error) {
            console.error('Erro ao concluir aula:', error);
            if (completeBtn) {
                completeBtn.disabled = false;
                completeBtn.innerHTML = '✅ Concluir Aula';
            }
        }
    }

    showStreakToast(streak) {
        const toast = document.createElement('div');
        toast.className = 'streak-toast';
        toast.innerHTML = `🔥 Streak: ${streak} dia${streak > 1 ? 's' : ''} seguido${streak > 1 ? 's' : ''}!`;
        document.body.appendChild(toast);
        setTimeout(() => toast.classList.add('visible'), 50);
        setTimeout(() => {
            toast.classList.remove('visible');
            setTimeout(() => toast.remove(), 400);
        }, 3000);
    }

    resetLesson() {
        this.exitFullscreen();
        this.stopAudio();
        this.esconderVersoes();
        this.versions = [];
        this.currentVersionId = null;
        this.currentVariant = 0;
        if (this.emptyState) this.emptyState.style.display = 'flex';
        const completeBtn = document.getElementById('btn-complete-lesson');
        if (completeBtn) {
            completeBtn.style.display = 'none';
            completeBtn.disabled = false;
            completeBtn.innerHTML = '✅ Concluir Aula';
            completeBtn.classList.remove('completed');
        }
        if (this.activeContainer) this.activeContainer.style.display = 'none';
        if (this.topicInput) this.topicInput.value = '';
    }

    toggleFullscreen() {
        if (!this.activeContainer) return;
        if (this.activeContainer.classList.contains('fullscreen')) {
            this.exitFullscreen();
        } else {
            this.enterFullscreen();
        }
    }

    enterFullscreen() {
        const container = this.activeContainer;
        if (!container || container.classList.contains('fullscreen')) return;

        // Um transform/animação em qualquer ancestral prende `position: fixed`
        // na caixa dele — foi o que jogava o modal para fora da tela. Mover o
        // painel para o <body> garante que ele se posicione na viewport.
        this._fullscreenAnchor = document.createComment('aula-em-tela-cheia');
        container.parentElement.insertBefore(this._fullscreenAnchor, container);

        const painel = this.streamOutput && this.streamOutput.parentElement;
        const rolagem = painel ? painel.scrollTop : 0;

        document.body.appendChild(container);
        container.classList.add('fullscreen');

        const backdrop = document.getElementById('lesson-fullscreen-backdrop');
        if (backdrop) backdrop.classList.add('visible');

        const fsBtn = document.getElementById('btn-lesson-fullscreen');
        if (fsBtn) {
            fsBtn.innerHTML = '✕';
            fsBtn.title = 'Sair da Tela Cheia';
        }
        document.body.style.overflow = 'hidden';

        if (painel) painel.scrollTop = rolagem;
    }

    exitFullscreen() {
        const container = this.activeContainer;
        if (!container || !container.classList.contains('fullscreen')) return;

        const painel = this.streamOutput && this.streamOutput.parentElement;
        const rolagem = painel ? painel.scrollTop : 0;

        container.classList.remove('fullscreen');

        const backdrop = document.getElementById('lesson-fullscreen-backdrop');
        if (backdrop) backdrop.classList.remove('visible');

        // Devolve o painel para o lugar de origem dentro da página de aulas.
        if (this._fullscreenAnchor && this._fullscreenAnchor.parentElement) {
            this._fullscreenAnchor.parentElement.insertBefore(container, this._fullscreenAnchor);
            this._fullscreenAnchor.remove();
        }
        this._fullscreenAnchor = null;

        // Remontar o nó zera a rolagem: devolve o aluno ao ponto em que estava.
        if (painel) {
            painel.scrollTop = rolagem;
            requestAnimationFrame(() => { painel.scrollTop = rolagem; });
        }

        const fsBtn = document.getElementById('btn-lesson-fullscreen');
        if (fsBtn) {
            fsBtn.innerHTML = '⛶';
            fsBtn.title = 'Maximizar / Tela Cheia';
        }
        document.body.style.overflow = '';
    }
}

class ExerciseManager {
    constructor(app) {
        this.app = app;
        this.emptyState = document.getElementById('exercise-empty-state');
        this.activePanel = document.getElementById('exercise-active-panel');
        this.navList = document.getElementById('exercise-nav-list');
        this.difficultyBadge = document.getElementById('exercise-difficulty-badge');
        this.topicLabel = document.getElementById('exercise-topic-label');
        this.progressDots = document.getElementById('exercise-progress-dots');
        this.statementContent = document.getElementById('exercise-statement-content');
        this.answerInput = document.getElementById('exercise-answer-input');
        this.feedbackArea = document.getElementById('exercise-feedback-area');
        this.feedbackIcon = document.getElementById('feedback-icon');
        this.feedbackTitle = document.getElementById('feedback-title');
        this.feedbackExplanation = document.getElementById('feedback-explanation');
        this.nextBtn = document.getElementById('btn-next-exercise');
        this.checkBtn = document.getElementById('btn-check-answer');
        this.hintBtn = document.getElementById('btn-get-hint');
        this.solutionBtn = document.getElementById('btn-view-solution');

        this.followupPanel = document.getElementById('exercise-followup');
        this.followupChips = document.getElementById('followup-chips');
        this.followupQuestion = document.getElementById('followup-question');
        this.followupSend = document.getElementById('btn-followup-send');
        this.followupResponse = document.getElementById('followup-resposta');
        this.followupComplement = document.getElementById('followup-complement');
        this.followupValidate = document.getElementById('btn-followup-validate');
        this.lastCorrection = null;

        this.exercises = [];
        this.currentIndex = 0;
        this.attempts = 0;
        this.hintsCount = 0;
        this.completedIds = new Set();
        this.answerDrafts = {};   // { exerciseId: { value, mode } }
        
        this.init();
    }

    init() {
        this.loadDemoExercises();
        if (this.answerInput) {
            this.answerInput.addEventListener('input', () => this.autoGrowAnswerInput());
        }
        // Ctrl+Enter pergunta ao mentor sem sair do teclado.
        if (this.followupQuestion) {
            this.followupQuestion.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
                    e.preventDefault();
                    this.askFollowup();
                }
            });
        }
    }

    autoGrowAnswerInput() {
        if (!this.answerInput) return;
        this.answerInput.style.height = 'auto';
        this.answerInput.style.height = this.answerInput.scrollHeight + 'px';
    }

    loadDemoExercises() {
        this.exercises = [
            {
                id: 'demo-1',
                type: 'guided',
                topic: 'Variáveis em Python',
                statement: 'Crie uma variável chamada `idade` contendo o valor `25` e uma variável `nome` com o valor `"Ana"`. Mostre a soma de suas representações em formato string.',
                expected_concept: 'Declaração correta de variáveis numéricas e de string em Python.'
            },
            {
                id: 'demo-2',
                type: 'independent',
                topic: 'Listas e Loops',
                statement: 'Escreva um loop `for` que itera sobre a lista `numeros = [1, 2, 3, 4, 5]` e imprime apenas os números ímpares multiplicados por 10.',
                expected_concept: 'Uso de loops, condicionais e operações aritméticas em listas Python.'
            }
        ];
        this.renderNavList();
    }

    loadLessonExercises(exercises) {
        // Only clear drafts if this is a genuinely different set of exercises
        const incomingIds = exercises.map(e => e.id).join(',');
        const currentIds = this.exercises.map(e => e.id).join(',');
        if (incomingIds !== currentIds) {
            this.answerDrafts = {};
            this.completedIds.clear();
        }
        this.exercises = exercises;
        this.currentIndex = 0;
        this.renderNavList();
        this.selectExercise(0);
    }

    renderNavList() {
        if (!this.navList) return;
        this.navList.innerHTML = '';
        this.exercises.forEach((ex, idx) => {
            const item = document.createElement('div');
            item.className = `exercise-nav-item ${idx === this.currentIndex ? 'active' : ''} ${this.completedIds.has(ex.id) ? 'done' : ''}`;
            
            const icon = ex.type === 'guided' ? '🧪' : '🏆';
            const badgeClass = ex.type === 'guided' ? 'badge-guided' : 'badge-independent';
            const badgeText = ex.type === 'guided' ? 'Guiado' : 'Desafio';

            item.innerHTML = `
                <div class="ex-nav-icon">${icon}</div>
                <div class="ex-nav-info">
                    <div class="ex-nav-title">${ex.topic}</div>
                    <span class="ex-nav-badge ${badgeClass}">${badgeText}</span>
                </div>
            `;
            
            item.addEventListener('click', () => this.selectExercise(idx));
            this.navList.appendChild(item);
        });
    }

    selectExercise(index) {
        // Save the current draft before switching
        const prevEx = this.exercises[this.currentIndex];
        if (prevEx && this.answerInput && index !== this.currentIndex) {
            const mode = this.answerInput.classList.contains('code-mode') ? 'code' : 'text';
            this.answerDrafts[prevEx.id] = { value: this.answerInput.value, mode };
        }

        this.currentIndex = index;
        const ex = this.exercises[index];
        if (!ex) return;

        this.attempts = 0;
        this.hintsCount = 0;

        if (this.emptyState) this.emptyState.style.display = 'none';
        if (this.activePanel) this.activePanel.style.display = 'flex';

        // Update Nav Item styles
        const items = this.navList ? this.navList.querySelectorAll('.exercise-nav-item') : [];
        items.forEach((item, idx) => {
            item.classList.remove('active');
            if (idx === index) item.classList.add('active');
        });

        // Set exercise info
        if (this.topicLabel) this.topicLabel.innerText = ex.topic;
        if (this.difficultyBadge) {
            this.difficultyBadge.innerText = ex.type === 'guided' ? 'Exercício Guiado' : 'Exercício Independente';
            this.difficultyBadge.className = `exercise-difficulty-badge ${ex.type}`;
        }

        // Render statement Markdown
        if (this.statementContent) {
            this.statementContent.innerHTML = renderMarkdown(ex.statement);
        }

        // Restore saved draft OR clear input for new exercise
        const draft = this.answerDrafts[ex.id];
        if (this.answerInput) {
            this.answerInput.value = draft ? draft.value : '';
            this.answerInput.style.height = '';
            // Trigger auto-grow in case draft has multiple lines
            setTimeout(() => this.autoGrowAnswerInput(), 0);
        }

        if (this.feedbackArea) this.feedbackArea.classList.remove('visible');
        if (this.nextBtn) this.nextBtn.style.display = 'none';
        if (this.solutionBtn) this.solutionBtn.classList.remove('visible');
        this.resetFollowup();

        // Detect correct mode: respect saved draft mode, fallback to auto-detect
        const autoMode = this.app.detectCodeContext(ex.statement) || this.app.detectCodeContext(ex.topic) ? 'code' : 'text';
        this.setAnswerMode(draft ? draft.mode : autoMode);

        this.renderProgressDots();
    }

    setAnswerMode(mode) {
        const textBtn = document.getElementById('btn-toggle-text');
        const codeBtn = document.getElementById('btn-toggle-code');
        
        if (mode === 'code') {
            if (codeBtn) codeBtn.classList.add('active');
            if (textBtn) textBtn.classList.remove('active');
            if (this.answerInput) {
                this.answerInput.classList.add('code-mode');
                this.answerInput.placeholder = '# Digite seu código Python aqui...\n';
            }
        } else {
            if (textBtn) textBtn.classList.add('active');
            if (codeBtn) codeBtn.classList.remove('active');
            if (this.answerInput) {
                this.answerInput.classList.remove('code-mode');
                this.answerInput.placeholder = 'Escreva sua resposta e explicação aqui...';
            }
        }
        this.autoGrowAnswerInput();
    }

    saveCurrentDraft() {
        const ex = this.exercises[this.currentIndex];
        if (!ex || !this.answerInput) return;
        const mode = this.answerInput.classList.contains('code-mode') ? 'code' : 'text';
        this.answerDrafts[ex.id] = { value: this.answerInput.value, mode };
    }

    renderProgressDots() {
        if (!this.progressDots) return;
        this.progressDots.innerHTML = '';
        this.exercises.forEach((ex, idx) => {
            const dot = document.createElement('div');
            dot.className = `ex-dot ${idx === this.currentIndex ? 'active' : ''} ${this.completedIds.has(ex.id) ? 'done' : ''}`;
            this.progressDots.appendChild(dot);
        });
    }

    async checkAnswer() {
        const answer = this.answerInput.value.trim();
        if (!answer) return;

        const ex = this.exercises[this.currentIndex];

        if (this.checkBtn) {
            this.checkBtn.disabled = true;
            this.checkBtn.innerHTML = '<span class="spinner-inline"></span> Validando...';
        }
        if (this.feedbackArea) this.feedbackArea.classList.remove('visible');

        try {
            const result = await this.requestValidation(ex, answer);
            this.renderValidation(ex, answer, result);
        } catch (error) {
            console.error('Erro na validação do exercício:', error);
            this.feedbackArea.className = 'exercise-feedback-area visible feedback-incorrect';
            this.feedbackIcon.innerText = '⚠️';
            this.feedbackTitle.innerText = 'Erro na validação';
            this.feedbackExplanation.innerText = 'Ocorreu um erro ao conectar ao avaliador. Certifique-se de que o Ollama está rodando.';
        } finally {
            if (this.checkBtn) {
                this.checkBtn.disabled = false;
                this.checkBtn.innerText = '✓ Verificar Resposta';
            }
        }
    }

    async requestValidation(ex, answer, complement = false) {
        const selectedModel = localStorage.getItem('adsu_selected_mentor_model');
        const payload = {
            exercise: ex.statement,
            student_answer: answer,
            expected_concept: ex.expected_concept,
            is_complement: complement,
            course: localStorage.getItem('adsu_selected_course') || 'data-science'
        };
        if (selectedModel) payload.model = selectedModel;

        const response = await fetch(`${this.app.baseUrl}/api/exercise/validate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        if (!response.ok) throw new Error('Falha ao validar resposta');
        return response.json();
    }

    renderValidation(ex, answer, result) {
        // Render feedback area
        this.feedbackArea.className = 'exercise-feedback-area visible';
        if (result.correct) {
            this.feedbackArea.classList.add('feedback-correct');
            this.feedbackIcon.innerText = '✅';
            this.feedbackTitle.innerText = result.feedback || 'Excelente!';
            this.feedbackExplanation.innerHTML = renderMarkdown(result.explanation || 'Sua resposta está correta!');

            this.completedIds.add(ex.id);
            this.renderNavList();
            this.renderProgressDots();

            if (this.currentIndex < this.exercises.length - 1) {
                if (this.nextBtn) this.nextBtn.style.display = 'inline-flex';
            }
        } else {
            this.attempts++;
            this.feedbackArea.classList.add('feedback-incorrect');
            this.feedbackIcon.innerText = '❌';
            this.feedbackTitle.innerText = result.feedback || 'Tente novamente';
            this.feedbackExplanation.innerHTML = renderMarkdown(result.explanation || 'Alguma coisa não está certa. Peça uma dica!');

            if (this.attempts >= 3 && this.solutionBtn) {
                this.solutionBtn.classList.add('visible');
            }
        }

        this.showFollowup(ex, answer, result);
    }

    resetFollowup() {
        this.lastCorrection = null;

        if (this.followupPanel) this.followupPanel.style.display = 'none';
        if (this.followupChips) this.followupChips.innerHTML = '';
        if (this.followupQuestion) this.followupQuestion.value = '';
        if (this.followupResponse) {
            this.followupResponse.innerHTML = '';
            this.followupResponse.style.display = 'none';
        }
        if (this.followupComplement) {
            this.followupComplement.open = false;
            const campo = document.getElementById('followup-complement');
            if (campo) campo.value = '';
        }
    }

    showFollowup(ex, answer, result) {
        // Guarda o contexto completo da correção: o mentor responde com base nele.
        this.lastCorrection = {
            exercise: ex.statement,
            expectedConcept: ex.expected_concept,
            studentAnswer: answer,
            correct: Boolean(result.correct),
            correction: [result.feedback, result.explanation].filter(Boolean).join(' — ')
        };

        const perguntas = result.correct
            ? [
                'Quero um complemento sobre isso',
                'Qual é o caso limite?',
                'Onde isso aparece na prática?',
                'Me proponha um desafio maior'
            ]
            : [
                'Por que a minha resposta está errada?',
                'O que faltou na minha resposta?',
                'Dê um exemplo parecido',
                'Como eu explicaria isso em uma entrevista?'
            ];

        if (this.followupChips) {
            this.followupChips.innerHTML = '';
            perguntas.forEach((pergunta) => {
                const chip = document.createElement('button');
                chip.type = 'button';
                chip.className = 'followup-chip';
                chip.innerText = pergunta;
                chip.addEventListener('click', () => this.askFollowup(pergunta));
                this.followupChips.appendChild(chip);
            });
        }

        if (this.followupPanel) this.followupPanel.style.display = 'block';
    }

    addFollowupExchange(pergunta) {
        if (!this.followupResponse) return null;
        this.followupResponse.style.display = 'flex';

        const bloco = document.createElement('div');
        bloco.className = 'followup-exchange';

        const titulo = document.createElement('div');
        titulo.className = 'followup-pergunta';
        titulo.innerText = pergunta;

        const resposta = document.createElement('div');
        resposta.className = 'followup-resposta-item';
        resposta.innerHTML = '<span class="spinner-inline"></span> Pensando...';

        bloco.appendChild(titulo);
        bloco.appendChild(resposta);
        this.followupResponse.appendChild(bloco);
        bloco.scrollIntoView({ behavior: 'smooth', block: 'nearest' });

        return resposta;
    }

    async askFollowup(pergunta) {
        const texto = (typeof pergunta === 'string' && pergunta)
            || (this.followupQuestion ? this.followupQuestion.value.trim() : '');
        if (!texto || !this.lastCorrection) return;

        if (this.followupQuestion) this.followupQuestion.value = '';
        if (this.followupSend) {
            this.followupSend.disabled = true;
            this.followupSend.innerText = 'Pensando...';
        }

        const alvo = this.addFollowupExchange(texto);

        try {
            const selectedModel = localStorage.getItem('adsu_selected_mentor_model');
            const payload = {
                exercise: this.lastCorrection.exercise,
                student_answer: this.lastCorrection.studentAnswer,
                expected_concept: this.lastCorrection.expectedConcept,
                correct: this.lastCorrection.correct,
                correction: this.lastCorrection.correction,
                question: texto,
                course: localStorage.getItem('adsu_selected_course') || 'data-science'
            };
            if (selectedModel) payload.model = selectedModel;

            const response = await fetch(`${this.app.baseUrl}/api/exercise/discuss`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            if (!response.ok) throw new Error('Falha ao perguntar');
            const dados = await response.json();
            if (alvo) alvo.innerHTML = renderMarkdown(dados.answer || '');
        } catch (error) {
            console.error('Erro ao perguntar sobre a correção:', error);
            if (alvo) alvo.innerText = 'Não consegui responder agora. Tente de novo em instantes.';
        } finally {
            if (this.followupSend) {
                this.followupSend.disabled = false;
                this.followupSend.innerText = 'Perguntar';
            }
        }
    }

    async revalidateWithComplement() {
        if (!this.lastCorrection) return;
        const campo = document.getElementById('followup-complement');
        const complemento = campo ? campo.value.trim() : '';
        if (!complemento) {
            this.app.showToast('✍️ Escreva o que você quer acrescentar antes de enviar.');
            return;
        }

        const ex = this.exercises[this.currentIndex];
        const combinada = `${this.lastCorrection.studentAnswer}\n\nComplemento após a correção: ${complemento}`;

        if (this.followupValidate) {
            this.followupValidate.disabled = true;
            this.followupValidate.innerHTML = '<span class="spinner-inline"></span> Corrigindo...';
        }

        try {
            const result = await this.requestValidation(ex, combinada, true);
            this.renderValidation(ex, combinada, result);
            if (campo) campo.value = '';
            if (this.followupComplement) this.followupComplement.open = false;
            // A resposta complementada vira o rascunho do exercício: o aluno vê
            // o texto final que foi corrigido, não só o que tinha errado antes.
            if (this.answerInput) {
                this.answerInput.value = combinada;
                this.autoGrowAnswerInput();
            }
            this.saveCurrentDraft();
            this.app.showToast(result.correct
                ? '✅ O complemento entrou na correção.'
                : '📝 Correção atualizada com o complemento.');
        } catch (error) {
            console.error('Erro ao corrigir complemento:', error);
            this.app.showToast('❌ Não foi possível corrigir o complemento agora.');
        } finally {
            if (this.followupValidate) {
                this.followupValidate.disabled = false;
                this.followupValidate.innerText = '✓ Corrigir versão complementada';
            }
        }
    }

    async getHint() {
        const ex = this.exercises[this.currentIndex];
        const answer = this.answerInput.value.trim();

        if (this.hintBtn) {
            this.hintBtn.disabled = true;
            this.hintBtn.innerText = '💡 Carregando...';
        }

        try {
            const selectedModel = localStorage.getItem('adsu_selected_mentor_model');
            const payload = {
                exercise: ex.statement,
                student_answer: answer || null,
                course: localStorage.getItem('adsu_selected_course') || 'data-science'
            };
            if (selectedModel) payload.model = selectedModel;

            const response = await fetch(`${this.app.baseUrl}/api/exercise/hint`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if (!response.ok) throw new Error('Falha ao obter dica');
            const result = await response.json();

            this.feedbackArea.className = 'exercise-feedback-area visible feedback-hint';
            this.feedbackIcon.innerText = '💡';
            this.feedbackTitle.innerText = 'Dica Pedagógica';
            this.feedbackExplanation.innerHTML = renderMarkdown(result.hint || '');

        } catch (error) {
            console.error('Erro ao buscar dica:', error);
        } finally {
            if (this.hintBtn) {
                this.hintBtn.disabled = false;
                this.hintBtn.innerText = '💡 Pedir Dica';
            }
        }
    }

    showSolution() {
        const ex = this.exercises[this.currentIndex];
        this.feedbackArea.className = 'exercise-feedback-area visible feedback-hint';
        this.feedbackIcon.innerText = '🔓 Solução';
        this.feedbackTitle.innerText = 'Raciocínio de Resolução';
        this.feedbackExplanation.innerHTML = `
            <p><strong>Conceito Chave esperado:</strong> ${escapeHtmlText(ex.expected_concept)}</p>
            <p>Tente formular uma resposta que contenha esses conceitos principais. Se for código, certifique-se de definir as variáveis corretamente.</p>
        `;
    }

    nextExercise() {
        if (this.currentIndex < this.exercises.length - 1) {
            this.selectExercise(this.currentIndex + 1);
        }
    }
}

class AdsuApp {
    // Acervo e Projetos chamam this.app.showToast(...).
    showToast(message) {
        mostrarAviso(message);
    }

    constructor() {
        this.baseUrl = window.location.origin;
        this.conversationHistory = [];
        this.currentLessonTopic = '';
        this.currentLessonContext = '';
        
        this.init();
    }

    init() {
        this.setupHealthMonitor();
        this.setupMentorChat();
        this.loadDashboardStats();

        // A saudação inicial também é uma resposta do mentor: pode ser ouvida.
        const inicial = document.querySelector('#chat-history-container .mentor-bubble');
        if (inicial) {
            const conteudo = inicial.querySelector('.bubble-content');
            this.attachMentorAudio(inicial, conteudo ? conteudo.innerText : '');
        }

        // A fala do mentor é efêmera: ao fechar a janela, o servidor apaga os
        // MP3s e o player solta o áudio. `pagehide` cobre fechar/recarregar e
        // `beforeunload` é a rede de segurança do WebKitGTK.
        window.addEventListener('pagehide', () => this.limparAudioMentorAoFechar());
        window.addEventListener('beforeunload', () => this.limparAudioMentorAoFechar());
    }

    detectCodeContext(text) {
        if (!text) return false;
        const lower = text.toLowerCase();
        const codeKeywords = [
            'def ', 'import ', 'pd.', 'np.', 'plt.', 'sns.', 'sklearn', 'list', 'dict',
            'código', 'python', 'dataframe', 'array', 'loop', 'classe', 'erro', 'bug'
        ];
        return codeKeywords.some(kw => lower.includes(kw));
    }

    setLessonContext(topic, textContent) {
        this.currentLessonTopic = topic;
        this.currentLessonContext = textContent;
        
        // Show panel in Chat Console
        const panel = document.getElementById('mentor-lesson-context-panel');
        const label = document.getElementById('mentor-lesson-context-label');
        if (panel && label) {
            panel.classList.add('visible');
            label.innerText = `Contexto ativo: ${topic}`;
        }

        // Suggest starting topic in Dashboard Recommended widget
        const dbTitle = document.getElementById('dashboard-next-lesson-title');
        const dbSub = document.getElementById('dashboard-next-lesson-module');
        if (dbTitle && dbSub) {
            dbTitle.innerText = topic;
            dbSub.innerText = "Estudo ativo com Mentor IA";
        }
    }

    clearLessonContext() {
        this.currentLessonTopic = '';
        this.currentLessonContext = '';
        const panel = document.getElementById('mentor-lesson-context-panel');
        if (panel) panel.classList.remove('visible');
    }

    async setupHealthMonitor() {
        const updateStatus = async () => {
            const badge = document.getElementById('server-status-badge');
            const statusText = badge ? badge.querySelector('.status-text') : null;
            
            try {
                const response = await fetch(`${this.baseUrl}/health`);
                if (!response.ok) throw new Error('Degraded');
                
                const data = await response.json();
                if (data.status === 'ok') {
                    if (badge) {
                        badge.className = 'server-status online';
                        if (statusText) statusText.innerText = 'Servidor Online';
                    }
                    
                    // Update stats counts dynamically in DOM if elements exist
                    const lessonsVal = document.getElementById('db-lessons-val');
                    const diffsVal = document.getElementById('db-difficulties-val');
                    const reviewsVal = document.getElementById('db-reviews-val');
                    
                    const lessonsCount = data.student?.lessons_completed ?? 0;
                    const difficultiesCount = data.collections?.difficulties?.count ?? 0;
                    const reviewsCount = data.student?.reviews_pending ?? 0;

                    if (lessonsVal) lessonsVal.innerText = lessonsCount;
                    if (diffsVal) diffsVal.innerText = difficultiesCount;
                    if (reviewsVal) reviewsVal.innerText = reviewsCount;

                    // Update Dashboard primary widgets
                    const widgetLessons = document.getElementById('dashboard-lessons-count');
                    const widgetReviews = document.getElementById('dashboard-reviews-count');
                    
                    if (widgetLessons) widgetLessons.innerText = lessonsCount;
                    if (widgetReviews) widgetReviews.innerText = reviewsCount;

                    // Dynamically calculate progress ring
                    const totalLessonsInSemester = 6;
                    const progressPercent = Math.min(100, Math.round((lessonsCount / totalLessonsInSemester) * 100));
                    
                    const percentSpan = document.getElementById('dashboard-progress-val');
                    if (percentSpan) percentSpan.innerText = progressPercent;

                    const ring = document.getElementById('dashboard-progress-ring');
                    if (ring) {
                        const radius = ring.r.baseVal.value;
                        const circumference = 2 * Math.PI * radius;
                        const offset = circumference - (progressPercent / 100) * circumference;
                        ring.style.strokeDashoffset = offset;
                    }

                    // Update Roadmap page Semester 1 completion label
                    const s1Progress = document.getElementById('s1-progress-label');
                    if (s1Progress) s1Progress.innerText = `${progressPercent}% Concluído`;

                } else {
                    if (badge) {
                        badge.className = 'server-status offline';
                        if (statusText) statusText.innerText = 'Servidor Degradado';
                    }
                }
            } catch (error) {
                if (badge) {
                    badge.className = 'server-status offline';
                    if (statusText) statusText.innerText = 'Servidor Offline';
                }
            }
        };

        // Run instantly and then schedule every 10 seconds
        updateStatus();
        setInterval(updateStatus, 10000);
    }

    async loadDashboardStats() {
        await this.loadOllamaModels();
        await this.loadStudentProgress();
        await this.loadSuggestNext();
        if (window.audioCacheManager) window.audioCacheManager.load();
    }

    currentCourse() {
        return localStorage.getItem('adsu_selected_course') || 'data-science';
    }

    async loadStudentProgress() {
        try {
            const params = new URLSearchParams({ course: this.currentCourse() });
            const response = await fetch(`${this.baseUrl}/api/student/progress?${params}`);
            if (!response.ok) return;
            const data = await response.json();

            // Update dashboard widgets with real data
            const progressVal = document.getElementById('dashboard-progress-val');
            if (progressVal) progressVal.innerText = Math.round(data.percentage);

            const ring = document.getElementById('dashboard-progress-ring');
            if (ring) {
                const radius = ring.r.baseVal.value;
                const circumference = 2 * Math.PI * radius;
                const offset = circumference - (data.percentage / 100) * circumference;
                ring.style.strokeDashoffset = offset;
            }

            const lessonsCount = document.getElementById('dashboard-lessons-count');
            if (lessonsCount) lessonsCount.innerText = data.completed_count;

            const streakEl = document.getElementById('dashboard-streak-count');
            if (streakEl) streakEl.innerText = data.streak;

            // Update semester progress labels on roadmap page
            for (const [sem, info] of Object.entries(data.by_semester || {})) {
                const label = document.getElementById(`s${sem}-progress-label`);
                if (label) label.innerText = `${Math.round(info.percentage)}% Concluído`;
            }

        } catch (error) {
            console.error('Erro ao carregar progresso:', error);
        }
    }

    async loadSuggestNext() {
        try {
            const params = new URLSearchParams({ course: this.currentCourse() });
            const response = await fetch(`${this.baseUrl}/api/student/suggest-next?${params}`);
            if (!response.ok) return;
            const data = await response.json();

            const titleEl = document.getElementById('dashboard-next-lesson-title');
            const subEl = document.getElementById('dashboard-next-lesson-module');

            if (data.found && data.topic) {
                if (titleEl) titleEl.innerText = data.topic.topic || data.topic.id || 'Próximo tópico';
                if (subEl) {
                    const rotulo = data.course === 'technical-english'
                        ? 'Módulo'
                        : (data.course === 'ai-engineering' ? 'Estágio' : 'Semestre');
                    subEl.innerText = `${rotulo} ${data.semester}`;
                }
            } else {
                if (titleEl) titleEl.innerText = '🎉 Currículo Completo!';
                if (subEl) subEl.innerText = data.message || 'Todos os tópicos concluídos';
            }
        } catch (error) {
            console.error('Erro ao carregar sugestão:', error);
        }
    }

    startRecommendedLesson() {
        const titleEl = document.getElementById('dashboard-next-lesson-title');
        const subEl = document.getElementById('dashboard-next-lesson-module');
        if (!titleEl) return;
        const topic = titleEl.innerText;
        if (topic === '🎉 Currículo Completo!' || topic === 'Carregando...') {
            window.appRouter.navigateTo('page-roadmap');
            return;
        }
        
        let semester = 1;
        let module = 1;
        if (subEl && subEl.innerText) {
            const semMatch = subEl.innerText.match(/(?:Semestre|Estágio|Módulo)\s+(\d+)/i);
            if (semMatch) {
                semester = parseInt(semMatch[1]);
            }
        }

        window.appRouter.navigateTo('page-aulas');
        if (window.lessonViewer) {
            const topicInput = document.getElementById('lesson-topic-input');
            if (topicInput) {
                topicInput.value = topic;
            }
            window.lessonViewer.generateLesson(topic, semester, module, this.currentCourse());
        }
    }

    async showCompletedLessonsModal() {
        const modal = document.getElementById('completed-lessons-modal');
        const listEl = document.getElementById('completed-lessons-list');
        if (!modal || !listEl) return;

        listEl.innerHTML = '<p style="color:var(--text-muted);font-size:14px;text-align:center;padding:20px;">Carregando...</p>';
        modal.style.display = 'flex';

        try {
            const progressRes = await fetch(`${this.baseUrl}/api/student/progress`);
            if (!progressRes.ok) throw new Error('Falha ao carregar progresso');
            const progressData = await progressRes.json();

            const topicsRes = await fetch(`${this.baseUrl}/api/lesson/topics`);
            if (!topicsRes.ok) throw new Error('Falha ao carregar tópicos');
            const topicsData = await topicsRes.json();

            const normalizeTopicId = (name) => {
                return name.toLowerCase()
                    .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
                    .replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '');
            };

            const topicsMap = {};
            for (const sem in topicsData.topics) {
                topicsData.topics[sem].forEach(t => {
                    const normId = normalizeTopicId(t.topic);
                    topicsMap[normId] = {
                        topic: t.topic,
                        icon: t.icon || '📖',
                        semester: parseInt(sem),
                        module: t.module || 1
                    };
                });
            }

            const completed = progressData.completed_lessons || [];
            if (completed.length === 0) {
                listEl.innerHTML = '<p style="color:var(--text-muted);font-size:14px;text-align:center;padding:20px;">Nenhuma aula concluída ainda. Comece a estudar no Roadmap!</p>';
                return;
            }

            listEl.innerHTML = '';
            completed.forEach(item => {
                const normId = item.topic_id;
                const meta = topicsMap[normId] || {
                    topic: item.topic_id.split('-').map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' '),
                    icon: '📖',
                    semester: 1,
                    module: 1
                };

                const dateObj = new Date(item.completed_at);
                const formattedDate = dateObj.toLocaleDateString('pt-BR', {
                    day: '2-digit',
                    month: '2-digit',
                    year: 'numeric',
                    hour: '2-digit',
                    minute: '2-digit'
                });

                const div = document.createElement('div');
                div.className = 'completed-lesson-item';
                div.innerHTML = `
                    <div style="display: flex; align-items: center; gap: 12px;">
                        <span style="font-size: 24px;">${meta.icon}</span>
                        <div>
                            <h4 style="margin: 0; font-size: 14px; font-weight: 600; color: #ffffff;">${meta.topic}</h4>
                            <p style="margin: 2px 0 0; font-size: 11px; color: var(--text-muted);">Semestre ${meta.semester} • Concluído em ${formattedDate}</p>
                        </div>
                    </div>
                    <div style="display: flex; align-items: center; gap: 12px;">
                        <span class="badge" style="background: rgba(0, 212, 255, 0.1); color: var(--color-primary); border: 1px solid rgba(0, 212, 255, 0.2); font-size: 11px; padding: 2px 6px; border-radius: 4px;">Score: ${item.score}</span>
                        <span style="color: var(--text-muted); font-size: 12px;">➔</span>
                    </div>
                `;

                div.addEventListener('click', () => {
                    modal.style.display = 'none';
                    window.appRouter.navigateTo('page-aulas');
                    if (window.lessonViewer) {
                        const topicInput = document.getElementById('lesson-topic-input');
                        if (topicInput) {
                            topicInput.value = meta.topic;
                        }
                        window.lessonViewer.generateLesson(meta.topic, meta.semester, meta.module);
                    }
                });

                listEl.appendChild(div);
            });

        } catch (error) {
            console.error('Erro ao listar aulas concluídas:', error);
            listEl.innerHTML = '<p style="color:var(--color-danger);font-size:14px;text-align:center;padding:20px;">Erro ao carregar as aulas concluídas.</p>';
        }
    }

    async searchNotes(query) {
        const resultsContainer = document.getElementById('search-notes-results');
        if (!resultsContainer) return;

        resultsContainer.innerHTML = '<p style="color:var(--text-muted);font-size:13px;">Buscando...</p>';

        try {
            const response = await fetch(`${this.baseUrl}/api/lesson/search-notes?q=${encodeURIComponent(query)}&n=5`);
            if (!response.ok) throw new Error('Falha na busca');
            const data = await response.json();

            if (data.results.length === 0) {
                resultsContainer.innerHTML = '<p style="color:var(--text-muted);font-size:13px;">Nenhuma nota encontrada. Conclua mais aulas para indexar suas notas de estudo.</p>';
                return;
            }

            resultsContainer.innerHTML = data.results.map(r => `
                <div class="note-search-result">
                    <div class="note-title">${r.metadata?.section_title || 'Nota de Aula'}</div>
                    <div class="note-topic">${r.metadata?.topic_id || ''}</div>
                    <div class="note-snippet">${r.text.substring(0, 200)}${r.text.length > 200 ? '...' : ''}</div>
                </div>
            `).join('');

        } catch (error) {
            console.error('Erro na busca de notas:', error);
            resultsContainer.innerHTML = '<p style="color:var(--color-danger);font-size:13px;">Erro ao buscar notas.</p>';
        }
    }

    async loadOllamaModels() {
        const select = document.getElementById('mentor-model-select');
        if (!select) return;

        try {
            const response = await fetch(`${this.baseUrl}/api/models`);
            if (!response.ok) throw new Error('Failed to load models');

            const data = await response.json();
            select.innerHTML = '';
            
            // Versão da preferência: quando muda o padrão recomendado, a escolha
            // antiga salva no navegador é descartada uma vez.
            const PREF_VERSION = '2';
            let savedModel = localStorage.getItem('adsu_selected_mentor_model');
            if (localStorage.getItem('adsu_model_pref_version') !== PREF_VERSION) {
                savedModel = data.default_mentor;
                localStorage.setItem('adsu_model_pref_version', PREF_VERSION);
                localStorage.setItem('adsu_selected_mentor_model', savedModel);
            }
            savedModel = savedModel || data.default_mentor;

            // Agrupa por provedor: routers Arena primeiro, depois demais Arena, depois Ollama
            const routers = data.models.filter(m => m.provider === 'arena' && m.recommended);
            const arenaRest = data.models.filter(m => m.provider === 'arena' && !m.recommended);
            const localModels = data.models.filter(m => m.provider === 'ollama');

            const addGroup = (title, items) => {
                if (!items.length) return;
                const group = document.createElement('optgroup');
                group.label = title;
                items.forEach(model => {
                    const opt = document.createElement('option');
                    opt.value = model.name;
                    opt.innerText = model.recommended
                        ? `⭐ ${model.label} — ${model.description || 'roteamento automático'}`
                        : (model.label || model.name);
                    opt.dataset.provider = model.provider;
                    if (model.name === savedModel) opt.selected = true;
                    group.appendChild(opt);
                });
                select.appendChild(group);
            };

            addGroup('⭐ Routers Arena (recomendado)', routers);
            addGroup('Arena.ai — modelos', arenaRest);
            addGroup('Ollama — local (grátis, offline)', localModels);

            // Persist choice on change
            select.addEventListener('change', () => {
                localStorage.setItem('adsu_selected_mentor_model', select.value);
            });
        } catch (error) {
            console.error('Erro ao buscar modelos:', error);
            select.innerHTML = '<option value="qwen2.5-coder:latest">qwen2.5-coder:latest (Offline/Fallback)</option>';
        }
    }

    setupMentorChat() {
        const form = document.getElementById('chat-submit-form');
        const input = document.getElementById('chat-input-text');
        const historyContainer = document.getElementById('chat-history-container');
        const modelSelect = document.getElementById('mentor-model-select');
        const charCounter = document.getElementById('char-counter');
        const activeModelBadge = document.getElementById('mentor-active-model-badge');

        if (!form || !input || !historyContainer) return;

        // Auto resize text area based on writing lines
        input.addEventListener('input', () => {
            input.style.height = '48px';
            input.style.height = Math.min(150, input.scrollHeight) + 'px';
            
            // Character counter
            const len = input.value.length;
            if (charCounter) charCounter.innerText = `${len} / 2000`;

            // Active model hint
            const isCode = this.detectCodeContext(input.value);
            this.updateMentorBadge(isCode ? 'coder' : 'mentor');
        });

        // Ctrl + Enter shortcut
        input.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && e.ctrlKey) {
                e.preventDefault();
                form.requestSubmit();
            }
        });

        // Submit form
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            const message = input.value.trim();
            if (!message) return;

            // Reset inputs
            input.value = '';
            input.style.height = '48px';
            if (charCounter) charCounter.innerText = '0 / 2000';

            // Add Aluno bubble to chat
            this.appendMessageBubble('user', 'Aluno', '👤', message);

            // Add empty Mentor bubble (placeholder) with typing indicator
            const isCode = this.detectCodeContext(message);
            const avatar = isCode ? '⚡' : '🧠';
            const author = isCode ? 'Especialista' : 'Mentor IA';
            const mentorBubble = this.appendMessageBubble('mentor', author, avatar, '<div class="typing-indicator">Digitando...</div>');
            const bubbleContent = mentorBubble.querySelector('.bubble-content');

            // Save user history
            this.conversationHistory.push({ role: 'user', content: message });
            this.updateMsgCount();

            try {
                const selectedModel = localStorage.getItem('adsu_selected_mentor_model') || (modelSelect ? modelSelect.value : 'qwen3:8b');
                
                // Determine contextual route
                const route = this.currentLessonContext ? '/api/lesson/chat' : '/api/chat';
                
                const response = await fetch(`${this.baseUrl}${route}`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        message: message,
                        model: selectedModel,
                        history: this.conversationHistory.slice(-10), // Send last 10 turns
                        lesson_context: this.currentLessonContext || null,
                        course: localStorage.getItem('adsu_selected_course') || 'data-science'
                    })
                });

                if (!response.ok) throw new Error('API communication error');

                bubbleContent.innerHTML = '';

                const accumulated = await consumirSse(response, (parcial) => {
                    bubbleContent.innerHTML = renderMarkdown(parcial);

                    // Highlight
                    bubbleContent.querySelectorAll('pre code').forEach((block) => {
                        hljs.highlightElement(block);
                    });

                    historyContainer.scrollTop = historyContainer.scrollHeight;
                });

                // Save AI response
                this.conversationHistory.push({ role: 'assistant', content: accumulated });
                this.updateMsgCount();

                // Áudio sob demanda: o botão só encomenda o MP3 no clique.
                this.attachMentorAudio(mentorBubble, accumulated);

            } catch (error) {
                console.error('Streaming Chat Error:', error);
                bubbleContent.innerHTML = '<p style="color: var(--color-danger)">Erro ao obter resposta do Mentor. Certifique-se de que o Ollama está rodando localmente.</p>';
            }
        });
    }

    // ------------------------------------------------------------------
    // Fala das respostas do mentor (MP3 efêmero, sob demanda)
    // ------------------------------------------------------------------
    // O áudio não é gerado quando a resposta chega: só no clique em "Ouvir".
    // Fica num arquivo temporário no servidor (pasta fora do cache/painel) e é
    // apagado ao terminar, ao trocar de resposta e ao fechar a janela.

    vozDoMentor() {
        const curso = localStorage.getItem('adsu_selected_course') || 'data-science';
        return localStorage.getItem(`adsu_lesson_voice_${curso}`)
            || (curso === 'technical-english' ? 'aria' : 'francisca');
    }

    attachMentorAudio(bubble, texto) {
        const conteudo = (texto || '').trim();
        const header = bubble && bubble.querySelector('.bubble-header');
        if (!header || !conteudo || header.querySelector('.bubble-audio-btn')) return;

        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'bubble-audio-btn';
        btn.innerText = '▶ Ouvir';
        btn.title = 'Gerado só agora; apagado ao terminar e ao fechar a janela';
        btn.addEventListener('click', () => this.toggleMentorAudio(bubble, conteudo, btn));
        header.appendChild(btn);
    }

    initMentorAudio() {
        if (this._mentorAudio) return this._mentorAudio;

        const audio = new Audio();
        audio.preload = 'auto';

        audio.addEventListener('playing', () => {
            if (this._mentorFalaBtn) this._mentorFalaBtn.innerText = '⏸ Pausar';
        });
        audio.addEventListener('pause', () => {
            if (!this._mentorFalaBtn || audio.ended) return;
            this._mentorFalaBtn.innerText = audio.currentTime > 0 ? '▶ Continuar' : '▶ Ouvir';
        });
        audio.addEventListener('ended', () => {
            const btn = this._mentorFalaBtn;
            // Terminou: apaga o arquivo do servidor. O próximo clique baixa de novo.
            this.encerrarAudioMentor({ apagarArquivo: true });
            if (btn) btn.innerText = '▶ Ouvir de novo';
        });
        audio.addEventListener('error', () => {
            // `encerrarAudioMentor` limpa o src e chama load(); isso não é erro.
            if (!audio.getAttribute('src')) return;
            const btn = this._mentorFalaBtn;
            this.encerrarAudioMentor({ apagarArquivo: true });
            if (btn) btn.innerText = '▶ Ouvir';
            this.showToast('🔇 Não foi possível carregar o áudio desta resposta.');
        });

        this._mentorAudio = audio;
        return audio;
    }

    async toggleMentorAudio(bubble, texto, btn) {
        const audio = this.initMentorAudio();

        // Mesma resposta já carregada: só alterna play/pause.
        if (this._mentorFalaBubble === bubble && audio.src) {
            if (audio.paused) {
                try { await audio.play(); } catch (e) { /* clique repetido */ }
            } else {
                audio.pause();
            }
            return;
        }

        // Outra resposta: descarta o áudio anterior (arquivo inclusive).
        this.encerrarAudioMentor({ apagarArquivo: true });

        this._mentorFalaBubble = bubble;
        this._mentorFalaBtn = btn;
        btn.disabled = true;
        btn.innerText = '⏳ Gerando...';

        try {
            const resposta = await fetch(`${this.baseUrl}/api/tts/fala`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text: texto, voice: this.vozDoMentor() })
            });
            if (!resposta.ok) {
                // 422 = a resposta é só código; não há o que narrar.
                throw new Error(resposta.status === 422 ? 'sem-texto-falavel' : 'TTS indisponível');
            }
            const dados = await resposta.json();

            // Trocou de resposta enquanto o MP3 era preparado: descarta o novo.
            if (this._mentorFalaBubble !== bubble) {
                fetch(`${this.baseUrl}/api/tts/fala/${dados.id}`, { method: 'DELETE' }).catch(() => {});
                return;
            }

            this._mentorFalaId = dados.id;
            audio.src = `${this.baseUrl}/api/tts/fala/${dados.id}`;
            audio.playbackRate = parseFloat(localStorage.getItem('adsu_audio_rate') || '1') || 1;
            await audio.play();
        } catch (e) {
            console.error('Falha na fala do mentor:', e);
            // Autoplay bloqueado não invalida o áudio: o próximo clique toca.
            const semGesto = e && e.name === 'NotAllowedError';
            btn.innerText = '▶ Ouvir';
            if (semGesto) {
                this.showToast('🔊 Clique em "Ouvir" novamente para iniciar o áudio.');
            } else {
                if (this._mentorFalaBubble === bubble) {
                    this.encerrarAudioMentor({ apagarArquivo: true });
                }
                if (e.message === 'sem-texto-falavel') {
                    this.showToast('📝 Esta resposta é só código — não há o que narrar.');
                } else {
                    this.showToast('🔇 Narração indisponível agora. Verifique a internet e tente de novo.');
                }
            }
        } finally {
            btn.disabled = false;
        }
    }

    encerrarAudioMentor({ apagarArquivo = false } = {}) {
        const audio = this._mentorAudio;
        const id = this._mentorFalaId;
        const btn = this._mentorFalaBtn;

        this._mentorFalaBubble = null;
        this._mentorFalaId = null;
        this._mentorFalaBtn = null;

        if (audio) {
            audio.pause();
            audio.removeAttribute('src');
            audio.load();
        }
        if (btn) btn.innerText = '▶ Ouvir';
        if (apagarArquivo && id) {
            fetch(`${this.baseUrl}/api/tts/fala/${id}`, { method: 'DELETE' }).catch(() => {});
        }
    }

    limparAudioMentorAoFechar() {
        this.encerrarAudioMentor();
        const url = `${this.baseUrl}/api/tts/fala/limpar`;
        try {
            if (navigator.sendBeacon && navigator.sendBeacon(url)) return;
        } catch (e) {
            // segue para o fetch com keepalive
        }
        fetch(url, { method: 'POST', keepalive: true }).catch(() => {});
    }

    updateMentorBadge(modelType) {
        const badge = document.getElementById('mentor-active-model-badge');
        if (!badge) return;
        if (modelType === 'coder') {
            badge.className = 'mentor-active-model model-coder';
            badge.innerText = '⚡ Especialista';
        } else {
            badge.className = 'mentor-active-model model-mentor';
            badge.innerText = '🧠 Mentor IA';
        }
    }

    quickAction(promptText) {
        const input = document.getElementById('chat-input-text');
        if (input) {
            input.value = promptText;
            input.focus();
            input.dispatchEvent(new Event('input'));
        }
    }

    newConversation() {
        const historyContainer = document.getElementById('chat-history-container');
        if (historyContainer) {
            // A conversa antiga some: o áudio que sobrou também.
            this.encerrarAudioMentor({ apagarArquivo: true });
            historyContainer.innerHTML = `
                <div class="chat-bubble mentor-bubble">
                    <div class="bubble-header">
                        <span class="bubble-avatar">🧠</span>
                        <span class="bubble-author">Mentor IA</span>
                    </div>
                    <div class="bubble-content">
                        <p>Olá! Eu sou o seu Mentor IA. Ensino Engenharia de IA, Ciência de Dados e inglês técnico — com analogias simples, exercício antes da resposta e código na prática.</p>
                        <p>Sobre o que você gostaria de aprender hoje?</p>
                    </div>
                </div>
            `;
            this.conversationHistory = [];
            this.updateMsgCount();

            const inicial = historyContainer.querySelector('.mentor-bubble');
            if (inicial) {
                const conteudo = inicial.querySelector('.bubble-content');
                this.attachMentorAudio(inicial, conteudo ? conteudo.innerText : '');
            }
        }
    }

    updateMsgCount() {
        const counter = document.getElementById('chat-msg-count');
        if (counter) {
            counter.innerText = `${this.conversationHistory.length} mensagens`;
        }
    }

    appendMessageBubble(sender, author, avatar, htmlContent) {
        const history = document.getElementById('chat-history-container');
        if (!history) return null;

        const bubble = document.createElement('div');
        bubble.className = `chat-bubble ${sender}-bubble`;

        const finalContent = sender === 'user' ? `<p>${this.escapeHtml(htmlContent)}</p>` : htmlContent;

        bubble.innerHTML = `
            <div class="bubble-header">
                <span class="bubble-avatar">${avatar}</span>
                <span class="bubble-author">${author}</span>
            </div>
            <div class="bubble-content">
                ${finalContent}
            </div>
        `;

        history.appendChild(bubble);
        history.scrollTop = history.scrollHeight;

        return bubble;
    }

    escapeHtml(text) {
        return text
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }
}

class RevisionManager {
    constructor(app) {
        this.app = app;
        this.cards = [];
        this.currentIndex = 0;
        this.isRevealed = false;
        
        // Elementos DOM
        this.wrapper = document.getElementById('reviews-wrapper');
        this.emptyState = document.getElementById('empty-state-revisions');
        
        // Elementos de Conteúdo (novo layout linear)
        this.frontConcept = document.getElementById('card-front-concept');
        this.frontQuestion = document.getElementById('card-front-question');
        this.backAnswer = document.getElementById('card-back-answer');
        this.answerArea = document.getElementById('review-card-answer-area');
        this.revealZone = document.getElementById('review-card-reveal-zone');
        
        // Progresso
        this.progressText = document.getElementById('review-progress-text');
        this.progressBar = document.getElementById('review-progress-bar');
        
        this.init();
    }

    init() {
        // Sem eventos de clique na face para evitar clicks fantasmas no scroll, usamos botões dedicados
    }

    async loadPendingReviews() {
        try {
            const response = await fetch(`${this.app.baseUrl}/api/reviews/pending`);
            if (!response.ok) throw new Error('Erro ao buscar cards');
            const data = await response.json();
            
            this.cards = data.cards || [];
            this.currentIndex = 0;
            this.resetCardState();
            
            this.renderCurrentCard();
        } catch (error) {
            console.error('Erro ao buscar revisões pendentes:', error);
        }
    }

    resetCardState() {
        this.isRevealed = false;
        // Hide answer, show reveal button
        if (this.answerArea) this.answerArea.style.display = 'none';
        if (this.revealZone) this.revealZone.style.display = 'flex';
    }

    revealAnswer() {
        if (!this.isRevealed) {
            this.isRevealed = true;
            // Hide reveal button, show answer area with animation
            if (this.revealZone) this.revealZone.style.display = 'none';
            if (this.answerArea) {
                this.answerArea.style.display = 'block';
                this.answerArea.classList.add('answer-reveal-anim');
            }
        }
    }

    renderCurrentCard() {
        if (this.cards.length === 0) {
            if (this.wrapper) this.wrapper.style.display = 'none';
            if (this.emptyState) this.emptyState.style.display = 'flex';
            return;
        }
        
        if (this.wrapper) this.wrapper.style.display = 'flex';
        if (this.emptyState) this.emptyState.style.display = 'none';
        
        const card = this.cards[this.currentIndex];
        
        // Atualiza textos
        if (this.frontConcept) this.frontConcept.innerText = card.concept || 'Revisão';
        if (this.frontQuestion) this.frontQuestion.innerText = card.question;
        
        // Renderiza Markdown da resposta
        if (this.backAnswer) {
            this.backAnswer.innerHTML = renderMarkdown(card.answer);
            // Highlight code blocks
            this.backAnswer.querySelectorAll('pre code').forEach((block) => {
                if (typeof hljs !== 'undefined') hljs.highlightElement(block);
            });
        }
        
        // Atualiza progresso visual
        const total = this.cards.length;
        const currentNum = this.currentIndex + 1;
        if (this.progressText) {
            this.progressText.innerText = `Card ${currentNum} de ${total} pendentes hoje`;
        }
        if (this.progressBar) {
            const percent = Math.round((currentNum / total) * 100);
            this.progressBar.style.width = `${percent}%`;
        }
    }

    async submitRating(rating) {
        if (this.currentIndex >= this.cards.length) return;
        const card = this.cards[this.currentIndex];
        
        try {
            const response = await fetch(`${this.app.baseUrl}/api/reviews/submit`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    card_id: card.card_id,
                    rating: rating
                })
            });
            
            if (!response.ok) throw new Error('Erro ao enviar feedback');
            
            // Toasts elegantes com base no esforço
            if (rating === 1) {
                this.showToast('🔴 Card reagendado para revisão imediata.');
            } else if (rating === 4) {
                this.showToast('🔵 Memorizado com facilidade! Intervalo estendido.');
            } else {
                this.showToast('🟢 Retenção atualizada com sucesso.');
            }
            
            // Avança para o próximo card com transição suave
            this.currentIndex++;
            
            // Reseta a UI para a fase de pergunta antes de atualizar o conteúdo
            this.resetCardState();
            
            setTimeout(() => {
                this.renderCurrentCard();
            }, 200);
            
            // Recarrega estatísticas do dashboard
            this.app.loadDashboardStats();
            
        } catch (error) {
            console.error('Erro ao submeter nota FSRS:', error);
            this.showToast('❌ Erro de comunicação com o servidor.');
        }
    }

    showToast(message) {
        mostrarAviso(message);
    }
}

// Initialize Router & Application state on DOM Load
// =============================================================
// SidebarManager — handles expand/collapse of the sidebar
// =============================================================
class SidebarManager {
    constructor() {
        this.sidebar = document.getElementById('main-sidebar');
        this.btn = document.getElementById('btn-sidebar-collapse');
        this.collapsed = localStorage.getItem('adsu_sidebar_collapsed') === 'true';
        if (this.collapsed) this._applyCollapsed();
    }

    toggle() {
        this.collapsed = !this.collapsed;
        localStorage.setItem('adsu_sidebar_collapsed', this.collapsed);
        if (this.collapsed) {
            this._applyCollapsed();
        } else {
            this._applyExpanded();
        }
    }

    _applyCollapsed() {
        if (this.sidebar) this.sidebar.classList.add('collapsed');
        if (this.btn) this.btn.title = 'Expandir menu';
    }

    _applyExpanded() {
        if (this.sidebar) this.sidebar.classList.remove('collapsed');
        if (this.btn) this.btn.title = 'Recolher menu';
    }
}

// =============================================================
// AcervoManager — biblioteca pessoal que o mentor consulta (RAG)
// =============================================================
class AcervoManager {
    constructor(app) {
        this.app = app;
        this.baseUrl = app.baseUrl;
        this.escape = (text) => String(text == null ? '' : text)
            .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
        this.init();
    }

    init() {
        const urlBtn = document.getElementById('btn-acervo-url');
        const urlInput = document.getElementById('acervo-url-input');
        if (urlBtn && urlInput) {
            urlBtn.addEventListener('click', () => this.addUrl());
            urlInput.addEventListener('keydown', (e) => {
                if (e.key === 'Enter') this.addUrl();
            });
        }

        const fileInput = document.getElementById('acervo-file-input');
        if (fileInput) {
            fileInput.addEventListener('change', () => {
                const file = fileInput.files && fileInput.files[0];
                if (file) this.uploadFile(file);
                fileInput.value = '';
            });
        }

        const noteBtn = document.getElementById('btn-acervo-note');
        if (noteBtn) noteBtn.addEventListener('click', () => this.addNote());

        const searchBtn = document.getElementById('btn-acervo-search');
        const searchInput = document.getElementById('acervo-search-input');
        if (searchBtn && searchInput) {
            searchBtn.addEventListener('click', () => this.search());
            searchInput.addEventListener('keydown', (e) => {
                if (e.key === 'Enter') this.search();
            });
        }

        const refreshBtn = document.getElementById('btn-acervo-refresh');
        if (refreshBtn) refreshBtn.addEventListener('click', () => this.load());
    }

    status(message, kind = 'info') {
        const el = document.getElementById('acervo-inline-status');
        if (!el) return;
        if (!message) {
            el.textContent = '';
            el.className = 'acervo-status';
            return;
        }
        el.textContent = message;
        el.className = `acervo-status ${kind}`;
    }

    async load() {
        try {
            const res = await fetch(`${this.baseUrl}/api/acervo`);
            if (!res.ok) throw new Error('Falha ao carregar o acervo');
            const data = await res.json();
            this.renderStats(data.stats || {});
            this.renderSources(data.sources || []);
        } catch (err) {
            console.error('Erro ao carregar acervo:', err);
            this.status('❌ Não consegui carregar o acervo.', 'error');
        }
    }

    renderStats(stats) {
        const sourcesEl = document.getElementById('acervo-sources-count');
        const chunksEl = document.getElementById('acervo-chunks-count');
        if (sourcesEl) sourcesEl.textContent = stats.sources || 0;
        if (chunksEl) chunksEl.textContent = stats.chunks || 0;
    }

    renderSources(sources) {
        const list = document.getElementById('acervo-sources-list');
        if (!list) return;

        if (!sources.length) {
            list.innerHTML = '<p class="acervo-empty">Nenhum material ainda. Adicione uma URL ou um PDF ao lado.</p>';
            return;
        }

        const icons = { url: '🌐', arquivo: '📄', nota: '✍️' };
        list.innerHTML = sources.map((source) => {
            const date = source.ingested_at ? new Date(source.ingested_at).toLocaleDateString('pt-BR') : '';
            const origin = source.origin || '';
            const shortOrigin = origin.length > 70 ? `${origin.slice(0, 70)}…` : origin;
            return `
                <div class="acervo-source" data-source-id="${this.escape(source.source_id)}">
                    <div class="acervo-source-main">
                        <div class="acervo-source-title">
                            <span>${icons[source.kind] || '📚'}</span>
                            <strong>${this.escape(source.title)}</strong>
                        </div>
                        <div class="acervo-source-meta">
                            ${this.escape(shortOrigin)} · ${source.chunks} trechos · ${(source.chars || 0).toLocaleString('pt-BR')} caracteres${date ? ` · ${date}` : ''}
                        </div>
                    </div>
                    <button class="acervo-remove" title="Remover do acervo">✕</button>
                </div>
            `;
        }).join('');

        list.querySelectorAll('.acervo-source').forEach((row) => {
            const btn = row.querySelector('.acervo-remove');
            if (!btn) return;
            btn.addEventListener('click', () => this.remove(row.dataset.sourceId));
        });
    }

    async addUrl() {
        const input = document.getElementById('acervo-url-input');
        const url = input ? input.value.trim() : '';
        if (!url) return;

        this.status('⏳ Baixando e indexando a página...', 'working');
        try {
            const res = await fetch(`${this.baseUrl}/api/acervo/url`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url })
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || 'Falha ao adicionar URL');
            input.value = '';
            this.status(`✅ "${data.title}" indexado (${data.chunks} trechos).`, 'ok');
            this.app.showToast('📚 Material adicionado ao acervo.');
            this.load();
        } catch (err) {
            this.status(`❌ ${err.message}`, 'error');
        }
    }

    async uploadFile(file) {
        this.status(`⏳ Extraindo "${file.name}"...`, 'working');
        try {
            const res = await fetch(`${this.baseUrl}/api/acervo/arquivo`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/octet-stream',
                    'X-Filename': file.name
                },
                body: file
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || 'Falha ao indexar o arquivo');
            this.status(`✅ "${data.title}" indexado (${data.chunks} trechos).`, 'ok');
            this.app.showToast('📄 Arquivo adicionado ao acervo.');
            this.load();
        } catch (err) {
            this.status(`❌ ${err.message}`, 'error');
        }
    }

    async addNote() {
        const titleEl = document.getElementById('acervo-note-title');
        const textEl = document.getElementById('acervo-note-text');
        const title = titleEl ? titleEl.value.trim() : '';
        const text = textEl ? textEl.value.trim() : '';

        if (title.length < 2) {
            this.status('⚠️ Dê um título ao trecho.', 'error');
            return;
        }
        if (text.length < 40) {
            this.status('⚠️ O trecho precisa de pelo menos 40 caracteres.', 'error');
            return;
        }

        this.status('⏳ Indexando o trecho...', 'working');
        try {
            const res = await fetch(`${this.baseUrl}/api/acervo/nota`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ title, text })
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || 'Falha ao indexar o trecho');
            titleEl.value = '';
            textEl.value = '';
            this.status(`✅ "${data.title}" indexado (${data.chunks} trechos).`, 'ok');
            this.app.showToast('✍️ Trecho adicionado ao acervo.');
            this.load();
        } catch (err) {
            this.status(`❌ ${err.message}`, 'error');
        }
    }

    async search() {
        const input = document.getElementById('acervo-search-input');
        const output = document.getElementById('acervo-search-results');
        const query = input ? input.value.trim() : '';
        if (!query || !output) return;

        output.innerHTML = '<p class="acervo-hint">Buscando...</p>';
        try {
            const res = await fetch(`${this.baseUrl}/api/acervo/busca?q=${encodeURIComponent(query)}&n=4`);
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || 'Falha na busca');

            if (!data.results.length) {
                output.innerHTML = '<p class="acervo-hint">Nada encontrado. Adicione mais material ou mude a pergunta.</p>';
                return;
            }

            output.innerHTML = data.results.map((item) => `
                <div class="acervo-result">
                    <div class="acervo-result-title">${this.escape(item.metadata?.title || 'Material')}</div>
                    <div class="acervo-result-text">${this.escape((item.text || '').slice(0, 320))}…</div>
                </div>
            `).join('');
        } catch (err) {
            output.innerHTML = `<p class="acervo-hint">❌ ${this.escape(err.message)}</p>`;
        }
    }

    async remove(sourceId) {
        if (!sourceId) return;
        if (!window.confirm('Remover esta fonte do acervo? As aulas já geradas não mudam.')) return;

        try {
            const res = await fetch(`${this.baseUrl}/api/acervo/${encodeURIComponent(sourceId)}`, {
                method: 'DELETE'
            });
            if (!res.ok) {
                const data = await res.json().catch(() => ({}));
                throw new Error(data.detail || 'Falha ao remover');
            }
            this.status('🗑️ Fonte removida.', 'ok');
            this.load();
        } catch (err) {
            this.status(`❌ ${err.message}`, 'error');
        }
    }
}

class AudioCacheManager {
    constructor(app) {
        this.app = app;
        this.resumoEl = document.getElementById('audio-cache-resumo');
        this.listaEl = document.getElementById('audio-cache-lista');
        this.limiteEl = document.getElementById('audio-cache-limite');
        this.pastaEl = document.getElementById('audio-cache-pasta');
        this.ultimo = null;
        this.dadosCarregados = false;

        const refresh = document.getElementById('btn-audio-cache-refresh');
        if (refresh) refresh.addEventListener('click', () => this.load());

        const limpar = document.getElementById('btn-audio-cache-limpar');
        if (limpar) limpar.addEventListener('click', () => this.limparTudo());

        const salvar = document.getElementById('btn-audio-cache-salvar');
        if (salvar) salvar.addEventListener('click', () => this.salvarLimite());
    }

    async load() {
        if (!this.resumoEl) return;
        try {
            const res = await fetch(`${this.app.baseUrl}/api/tts/cache`);
            if (!res.ok) throw new Error('Falha ao ler o cache de áudio');
            this.renderir(await res.json());
        } catch (erro) {
            console.error(erro);
            this.resumoEl.innerText = 'Não foi possível ler o cache de áudio.';
        }
    }

    renderir(dados) {
        this.ultimo = dados;
        this.dadosCarregados = true;

        const total = dados.total_mb.toLocaleString('pt-BR');
        this.resumoEl.innerText =
            `${dados.quantidade} aula(s) narrada(s) · ${total} MB de ${dados.limite_mb} MB`;

        if (this.pastaEl && dados.pasta) this.pastaEl.innerText = dados.pasta;
        // Só preenche o campo quando o aluno não está digitando nele.
        if (this.limiteEl && document.activeElement !== this.limiteEl) {
            this.limiteEl.value = dados.limite_mb;
        }

        if (!this.listaEl) return;
        this.listaEl.innerHTML = '';

        if (!dados.itens.length) {
            const vazio = document.createElement('p');
            vazio.className = 'audio-cache-vazio';
            vazio.innerText = 'Nenhuma aula narrada ainda. Abra uma aula e clique em "Ouvir Aula".';
            this.listaEl.appendChild(vazio);
            return;
        }

        for (const item of dados.itens) {
            const linha = document.createElement('div');
            linha.className = 'audio-cache-item';

            const info = document.createElement('div');
            info.className = 'audio-cache-item-info';

            const rotulo = document.createElement('div');
            rotulo.className = 'audio-cache-item-rotulo';
            rotulo.innerText = item.rotulo;

            const meta = document.createElement('div');
            meta.className = 'audio-cache-item-meta';
            const partes = [`${item.tamanho_mb} MB`];
            if (item.voz) partes.push(`voz ${item.voz}`);
            if (item.criado_em) partes.push(new Date(item.criado_em).toLocaleString('pt-BR'));
            meta.innerText = partes.join(' · ');

            info.appendChild(rotulo);
            info.appendChild(meta);

            const botao = document.createElement('button');
            botao.className = 'btn btn-secondary';
            botao.innerText = '🗑 Apagar';
            botao.addEventListener('click', () => this.apagar(item));

            linha.appendChild(info);
            linha.appendChild(botao);
            this.listaEl.appendChild(linha);
        }
    }

    async apagar(item) {
        if (!confirm(`Apagar o áudio de "${item.rotulo}"? A aula continua disponível; só a narração precisa ser gerada de novo.`)) {
            return;
        }
        try {
            const res = await fetch(`${this.app.baseUrl}/api/tts/cache/${item.id}`, { method: 'DELETE' });
            if (!res.ok) throw new Error('Falha ao apagar');
            const dados = await res.json();
            this.renderir(dados.cache);
            this.app.showToast('🗑 Áudio apagado.');
        } catch (erro) {
            console.error(erro);
            this.app.showToast('❌ Não foi possível apagar o áudio.');
        }
    }

    async limparTudo() {
        if (!confirm('Apagar todos os áudios narrados? As aulas continuam, mas cada uma precisará ser gerada de novo na próxima escuta.')) {
            return;
        }
        try {
            const res = await fetch(`${this.app.baseUrl}/api/tts/cache/limpar`, { method: 'POST' });
            if (!res.ok) throw new Error('Falha ao limpar');
            const dados = await res.json();
            this.renderir(dados.cache);
            this.app.showToast(`🗑 ${dados.removidos} áudio(s) apagado(s).`);
        } catch (erro) {
            console.error(erro);
            this.app.showToast('❌ Não foi possível limpar o cache.');
        }
    }

    async salvarLimite() {
        if (!this.limiteEl) return;
        const limite = parseInt(this.limiteEl.value, 10);
        if (!Number.isFinite(limite) || limite < 50) {
            this.app.showToast('⚠️ O limite mínimo é 50 MB.');
            return;
        }
        try {
            const res = await fetch(`${this.app.baseUrl}/api/tts/cache/limite`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ limite_mb: limite })
            });
            if (!res.ok) throw new Error('Falha ao salvar o limite');
            const dados = await res.json();
            this.renderir(dados.cache);
            const extra = dados.removidos ? ` ${dados.removidos} áudio(s) antigo(s) apagado(s).` : '';
            this.app.showToast(`✅ Limite em ${dados.limite_mb} MB.${extra}`);
        } catch (erro) {
            console.error(erro);
            this.app.showToast('❌ Não foi possível salvar o limite.');
        }
    }
}

document.addEventListener('DOMContentLoaded', () => {
    window.adsuApp = new AdsuApp();
    window.lessonViewer = new LessonViewer(window.adsuApp);
    window.exerciseManager = new ExerciseManager(window.adsuApp);
    window.revisionManager = new RevisionManager(window.adsuApp);
    window.acervoManager = new AcervoManager(window.adsuApp);
    window.projectManager = new ProjectManager(window.adsuApp);
    window.sidebarManager = new SidebarManager();
    window.audioCacheManager = new AudioCacheManager(window.adsuApp);
    window.appRouter = new AppRouter();

    // Wire completed lessons widget click
    const compWidget = document.getElementById('card-completed-lessons');
    if (compWidget) {
        compWidget.addEventListener('click', () => {
            window.adsuApp.showCompletedLessonsModal();
        });
    }

    // Wire pending reviews widget click
    const revWidget = document.getElementById('card-pending-reviews');
    if (revWidget) {
        revWidget.addEventListener('click', () => {
            window.appRouter.navigateTo('page-revisoes');
        });
    }

    // Wire search notes button
    const searchNotesBtn = document.getElementById('btn-search-notes');
    const searchNotesInput = document.getElementById('search-notes-input');
    if (searchNotesBtn && searchNotesInput) {
        searchNotesBtn.addEventListener('click', () => {
            const q = searchNotesInput.value.trim();
            if (q) window.adsuApp.searchNotes(q);
        });
        searchNotesInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') {
                const q = searchNotesInput.value.trim();
                if (q) window.adsuApp.searchNotes(q);
            }
        });
    }

    // Attach auto-pair to all code-editing textareas
    autoPair.attach(document.getElementById('exercise-answer-input'));
    autoPair.attach(document.getElementById('chat-input-text'));
});


class ProjectManager {
    constructor(app) {
        this.app = app;
        this.activeTab = 'active'; // 'active' ou 'portfolio'
        this.currentProject = null;
        
        // Elementos DOM
        this.activeProjectSection = document.getElementById('active-project-section');
        this.portfolioSection = document.getElementById('portfolio-section');
        this.activeCard = document.getElementById('project-active-card');
        this.emptyActive = document.getElementById('empty-state-active-project');
        
        this.titleEl = document.getElementById('active-project-title');
        this.descEl = document.getElementById('active-project-desc');
        this.topicEl = document.getElementById('active-project-topic');
        this.objectivesEl = document.getElementById('active-project-objectives');
        this.tipsEl = document.getElementById('active-project-tips');
        this.datasetNameEl = document.getElementById('active-project-dataset-name');
        this.datasetLinkEl = document.getElementById('active-project-dataset-link');
        this.criteriaEl = document.getElementById('active-project-criteria');
        
        // Modal
        this.modal = document.getElementById('submit-project-modal');
        this.submitProjectId = document.getElementById('submit-project-id');
        this.githubUrlInput = document.getElementById('submit-github-url');
        this.studentNotesInput = document.getElementById('submit-student-notes');
    }

    switchTab(tab) {
        this.activeTab = tab;
        const btnActive = document.getElementById('tab-btn-active');
        const btnPortfolio = document.getElementById('tab-btn-portfolio');
        
        if (tab === 'active') {
            btnActive.classList.add('active');
            btnPortfolio.classList.remove('active');
            this.activeProjectSection.style.display = 'block';
            this.portfolioSection.style.display = 'none';
            this.loadActiveProject();
        } else {
            btnActive.classList.remove('active');
            btnPortfolio.classList.add('active');
            this.activeProjectSection.style.display = 'none';
            this.portfolioSection.style.display = 'block';
            this.loadPortfolio();
        }
    }

    async loadActiveProject() {
        try {
            const res = await fetch('/api/projects/active');
            const data = await res.json();
            
            if (data.active && data.project) {
                this.currentProject = data.project;
                this.renderActiveProject(data.project);
            } else {
                this.currentProject = null;
                this.activeCard.style.display = 'none';
                this.emptyActive.style.display = 'block';
            }
        } catch (err) {
            console.error("Erro ao carregar projeto ativo:", err);
            this.app.showToast("❌ Erro ao buscar projeto ativo.");
        }
    }

    renderActiveProject(project) {
        this.emptyActive.style.display = 'none';
        this.activeCard.style.display = 'flex';
        
        this.titleEl.textContent = project.title;
        this.descEl.textContent = project.description;
        this.topicEl.textContent = project.topic_id;
        this.tipsEl.textContent = project.tips;
        this.criteriaEl.textContent = project.criteria;
        
        // Objetivos list
        this.objectivesEl.innerHTML = '';
        if (project.objectives && Array.isArray(project.objectives)) {
            project.objectives.forEach(obj => {
                const li = document.createElement('li');
                li.textContent = obj;
                this.objectivesEl.appendChild(li);
            });
        }
        
        // Dataset
        if (project.dataset_name) {
            this.datasetNameEl.textContent = project.dataset_name;
            if (project.dataset_url) {
                this.datasetLinkEl.style.display = 'inline-block';
                this.datasetLinkEl.href = project.dataset_url;
            } else {
                this.datasetLinkEl.style.display = 'none';
            }
        } else {
            this.datasetNameEl.textContent = "Nenhum dataset externo exigido.";
            this.datasetLinkEl.style.display = 'none';
        }
    }

    async loadPortfolio() {
        try {
            const res = await fetch('/api/projects/portfolio');
            const portfolio = await res.json();
            
            const grid = document.getElementById('portfolio-grid');
            const emptyPortfolio = document.getElementById('empty-state-portfolio');
            grid.innerHTML = '';
            
            if (portfolio && portfolio.length > 0) {
                emptyPortfolio.style.display = 'none';
                portfolio.forEach(proj => {
                    const card = this.createPortfolioCard(proj);
                    grid.appendChild(card);
                });
            } else {
                emptyPortfolio.style.display = 'block';
            }
        } catch (err) {
            console.error("Erro ao carregar portfólio:", err);
            this.app.showToast("❌ Erro ao buscar portfólio.");
        }
    }

    createPortfolioCard(proj) {
        const card = document.createElement('div');
        card.className = 'portfolio-card glass-panel';
        
        const dateStr = proj.completed_at ? new Date(proj.completed_at).toLocaleDateString() : '';
        
        let githubHtml = '';
        if (proj.github_url) {
            let safeUrl = '';
            try {
                const u = new URL(proj.github_url.trim(), window.location.origin);
                if (u.protocol === 'http:' || u.protocol === 'https:') safeUrl = u.href;
            } catch (e) { safeUrl = ''; }
            if (safeUrl) {
                githubHtml = `
                    <a href="${escapeHtmlText(safeUrl)}" target="_blank" rel="noopener noreferrer" class="github-badge-link">
                        📁 Repositório Git
                    </a>
                `;
            }
        }
        
        card.innerHTML = `
            <div>
                <div class="portfolio-card-header">
                    <span class="project-tag">${escapeHtmlText(proj.topic_id)}</span>
                    <span class="portfolio-date">${dateStr}</span>
                </div>
                <h3>${escapeHtmlText(proj.title)}</h3>
                <p class="portfolio-notes">${escapeHtmlText(proj.student_notes || 'Sem anotações registradas.')}</p>
            </div>
            <div class="portfolio-footer-row">
                ${githubHtml}
                <span class="badge badge-success" style="background: rgba(102, 187, 106, 0.1); color: #66bb6a; border: 1px solid rgba(102, 187, 106, 0.2);">Concluído</span>
            </div>
        `;
        return card;
    }

    openSubmitForm() {
        if (!this.currentProject) return;
        this.submitProjectId.value = this.currentProject.project_id;
        this.githubUrlInput.value = '';
        this.studentNotesInput.value = '';
        this.modal.style.display = 'flex';
    }

    closeSubmitForm() {
        this.modal.style.display = 'none';
    }

    async submitProjectDelivery() {
        const projectId = this.submitProjectId.value;
        const notes = this.studentNotesInput.value.trim();
        const github = this.githubUrlInput.value.trim();
        
        if (!notes) {
            this.app.showToast("⚠️ Descreva seus aprendizados antes de entregar!");
            return;
        }
        
        try {
            const res = await fetch('/api/projects/complete', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    project_id: parseInt(projectId),
                    student_notes: notes,
                    github_url: github || null
                })
            });
            
            const data = await res.json();
            if (res.ok) {
                this.app.showToast("🏆 Parabéns! Projeto adicionado ao seu Portfólio!");
                this.closeSubmitForm();
                // Recarrega estatísticas do dashboard
                this.app.loadDashboardStats();
                // Navega para aba portfólio
                this.switchTab('portfolio');
            } else {
                this.app.showToast(`❌ ${data.detail || 'Erro ao submeter projeto.'}`);
            }
        } catch (err) {
            console.error("Erro ao enviar entrega de projeto:", err);
            this.app.showToast("❌ Erro ao conectar com o servidor.");
        }
    }
}
