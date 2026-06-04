// Set your backend API URL here.
// Replace 'http://127.0.0.1:8000' with your deployed Render backend URL (e.g., 'https://your-backend.onrender.com') when ready!
const BACKEND_URL = 'http://127.0.0.1:8000';

document.addEventListener('DOMContentLoaded', () => {
    const submitBtn  = document.getElementById('submit-btn');
    const btnText    = submitBtn.querySelector('.btn-text');
    const btnSpinner = submitBtn.querySelector('.spinner');

    const progressPanel    = document.getElementById('progress-panel');
    const resultsContainer = document.getElementById('results-container');
    const errorBanner      = document.getElementById('error-banner');
    const errorText        = document.getElementById('error-text');

    const bugContent     = document.getElementById('bug-report-content');
    const fixedContent   = document.getElementById('fixed-code-content');
    const explainContent = document.getElementById('explanation-content');
    const scoreNumber    = document.getElementById('score-number');
    const scoreRing      = document.getElementById('score-ring');
    const scoreBreakdown = document.getElementById('score-breakdown');
    const copyBtn        = document.getElementById('copy-btn');
    const codeInput      = document.getElementById('code-input');

    // Language detection
    codeInput.addEventListener('input', () => {
        const code = codeInput.value.trim().toLowerCase();
        const langLabel = document.getElementById('lang-label');
        if (code.startsWith('def ') || code.startsWith('import ') || code.includes('print(')) langLabel.textContent = 'python';
        else if (code.includes('function') || code.includes('const ') || code.includes('console.log')) langLabel.textContent = 'javascript';
        else if (code.includes('public class') || code.includes('system.out')) langLabel.textContent = 'java';
        else langLabel.textContent = 'code';
    });

    // Copy button
    copyBtn.addEventListener('click', () => {
        navigator.clipboard.writeText(fixedContent.textContent).then(() => {
            copyBtn.textContent = '✅ Copied!';
            setTimeout(() => { copyBtn.textContent = '📋 Copy'; }, 2000);
        });
    });

    // Step helpers (now 4 steps)
    function setStep(stepNum) {
        for (let i = 1; i <= 4; i++) {
            const el = document.getElementById(`step-${i}`);
            if (!el) continue;
            const spinner = el.querySelector('.mini-spinner');
            const oldCheck = el.querySelector('.check');
            if (oldCheck) oldCheck.remove();

            if (i < stepNum) {
                el.className = 'step done';
                spinner.classList.add('hidden');
                const check = document.createElement('span');
                check.className = 'check';
                check.textContent = '✓';
                el.querySelector('.step-status').appendChild(check);
            } else if (i === stepNum) {
                el.className = 'step active';
                spinner.classList.remove('hidden');
            } else {
                el.className = 'step dimmed';
                spinner.classList.add('hidden');
            }
        }
    }

    function resetSteps() {
        for (let i = 1; i <= 4; i++) {
            const el = document.getElementById(`step-${i}`);
            if (!el) continue;
            el.className = 'step' + (i > 1 ? ' dimmed' : '');
            el.querySelector('.mini-spinner').classList.add('hidden');
            const check = el.querySelector('.check');
            if (check) check.remove();
        }
    }

    // Animate score ring
    function animateScore(score) {
        const circumference = 314;
        const offset = circumference - (score / 100) * circumference;

        // Colour based on score
        let colour = '#f87171'; // red
        if (score >= 70) colour = '#22c55e'; // green
        else if (score >= 40) colour = '#fbbf24'; // yellow

        scoreRing.style.stroke = colour;

        // Animate number count up
        let current = 0;
        const step = score / 60;
        const interval = setInterval(() => {
            current = Math.min(current + step, score);
            scoreNumber.textContent = Math.round(current);
            if (current >= score) clearInterval(interval);
        }, 16);

        setTimeout(() => {
            scoreRing.style.strokeDashoffset = offset;
        }, 100);
    }

    // Parse breakdown from raw text
    function renderBreakdown(raw) {
        const dimensions = [
            { key: 'CORRECTNESS',    label: 'Correctness' },
            { key: 'READABILITY',    label: 'Readability' },
            { key: 'BEST_PRACTICES', label: 'Best Practices' },
            { key: 'ERROR_HANDLING', label: 'Error Handling' },
            { key: 'EFFICIENCY',     label: 'Efficiency' },
        ];

        scoreBreakdown.innerHTML = '';
        dimensions.forEach(dim => {
            const match = raw.match(new RegExp(dim.key + ':\\s*(\\d+)/20'));
            const val = match ? parseInt(match[1]) : 10;
            const pct = (val / 20) * 100;
            let barColor = '#f87171';
            if (pct >= 70) barColor = '#22c55e';
            else if (pct >= 40) barColor = '#fbbf24';

            const row = document.createElement('div');
            row.className = 'score-row';
            row.innerHTML = `
                <span class="score-row-label">${dim.label}</span>
                <div class="score-bar-track">
                    <div class="score-bar-fill" style="width:0%; background:${barColor}" data-width="${pct}%"></div>
                </div>
                <span class="score-row-val" style="color:${barColor}">${val}/20</span>
            `;
            scoreBreakdown.appendChild(row);
        });

        // Animate bars after short delay
        setTimeout(() => {
            document.querySelectorAll('.score-bar-fill').forEach(bar => {
                bar.style.width = bar.dataset.width;
            });
        }, 200);
    }

    submitBtn.addEventListener('click', async () => {
        const code = codeInput.value.trim();
        if (!code) { showError('Please paste some code first!'); return; }

        // Reset UI
        submitBtn.disabled = true;
        btnText.textContent = 'Agents working...';
        btnSpinner.classList.remove('hidden');
        resultsContainer.classList.add('hidden');
        errorBanner.classList.add('hidden');
        progressPanel.classList.remove('hidden');
        resetSteps();
        setStep(1);

        // Animate steps while waiting
        const t2 = setTimeout(() => setStep(2), 3500);
        const t3 = setTimeout(() => setStep(3), 7000);
        const t4 = setTimeout(() => setStep(4), 10500);

        try {
            const response = await fetch(`${BACKEND_URL}/api/review`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ code })
            });

            clearTimeout(t2); clearTimeout(t3); clearTimeout(t4);

            if (!response.ok) {
                const err = await response.json().catch(() => ({ detail: 'Unknown error' }));
                throw new Error(err.detail || `HTTP ${response.status}`);
            }

            const data = await response.json();

            // Mark all done
            setStep(5);
            setTimeout(() => progressPanel.classList.add('hidden'), 800);

            // Render results
            bugContent.innerHTML     = marked.parse(data.bug_report || 'No issues found.');
            fixedContent.textContent = data.fixed_code || 'No changes needed.';
            explainContent.innerHTML = marked.parse(data.explanation || 'No explanation available.');

            // Animate score
            animateScore(data.quality_score || 0);
            renderBreakdown(data.quality_breakdown || '');

            // Feed context to the Educator chatbot
            window.setChatContext(code, data.bug_report, data.fixed_code);

            setTimeout(() => {
                resultsContainer.classList.remove('hidden');
                resultsContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }, 900);


        } catch (err) {
            clearTimeout(t2); clearTimeout(t3); clearTimeout(t4);
            progressPanel.classList.add('hidden');
            if (err.message.includes('fetch') || err.message.includes('NetworkError')) {
                showError('Cannot connect to the backend server. Make sure the uvicorn server is running in PowerShell.');
            } else {
                showError('Error: ' + err.message);
            }
        } finally {
            submitBtn.disabled = false;
            btnText.textContent = 'Review My Code';
            btnSpinner.classList.add('hidden');
        }
    });

    function showError(msg) {
        errorText.textContent = msg;
        errorBanner.classList.remove('hidden');
    }

    marked.setOptions({ breaks: true, gfm: true });

    // ============================================================
    // Educator Chatbot Logic
    // ============================================================
    const chatMessages  = document.getElementById('chat-messages');
    const chatInput     = document.getElementById('chat-input');
    const chatSendBtn   = document.getElementById('chat-send-btn');

    // Stores context from the last review + conversation history
    let chatContext = { code: '', bug_report: '', fixed_code: '' };
    let chatHistory = [];

    function addBubble(role, text) {
        const bubble = document.createElement('div');
        bubble.className = `chat-bubble ${role === 'user' ? 'user-bubble' : 'bot-bubble'}`;
        bubble.innerHTML = `
            <span class="bubble-avatar">${role === 'user' ? '👤' : '🤖'}</span>
            <div class="bubble-text">${marked.parse(text)}</div>
        `;
        chatMessages.appendChild(bubble);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        return bubble;
    }

    function showTyping() {
        const bubble = document.createElement('div');
        bubble.className = 'chat-bubble bot-bubble typing-bubble';
        bubble.id = 'typing-indicator';
        bubble.innerHTML = `
            <span class="bubble-avatar">🤖</span>
            <div class="bubble-text">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        `;
        chatMessages.appendChild(bubble);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function removeTyping() {
        const t = document.getElementById('typing-indicator');
        if (t) t.remove();
    }

    async function sendChatMessage() {
        const msg = chatInput.value.trim();
        if (!msg) return;

        chatInput.value = '';
        chatSendBtn.disabled = true;

        // Add user bubble
        addBubble('user', msg);
        chatHistory.push({ role: 'user', content: msg });

        // Show typing indicator
        showTyping();

        try {
            const response = await fetch(`${BACKEND_URL}/api/chat`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: msg,
                    history: chatHistory.slice(-10),
                    code_context: chatContext.code,
                    bug_report_context: chatContext.bug_report,
                    fixed_code_context: chatContext.fixed_code
                })
            });

            removeTyping();

            if (!response.ok) {
                const err = await response.json().catch(() => ({ detail: 'Unknown error' }));
                throw new Error(err.detail);
            }

            const data = await response.json();
            addBubble('bot', data.reply);
            chatHistory.push({ role: 'assistant', content: data.reply });

        } catch (err) {
            removeTyping();
            addBubble('bot', 'Sorry, I encountered an error: ' + err.message);
        } finally {
            chatSendBtn.disabled = false;
            chatInput.focus();
        }
    }

    chatSendBtn.addEventListener('click', sendChatMessage);
    chatInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendChatMessage();
        }
    });

    // Expose function to set context after a review completes
    window.setChatContext = (code, bug_report, fixed_code) => {
        chatContext = { code, bug_report, fixed_code };
        chatHistory = [];
        // Reset chat with a new greeting
        chatMessages.innerHTML = '';
        addBubble('bot', "Your code has been reviewed! Ask me anything — why a bug happened, how the fix works, or any programming concept you'd like to understand better.");
    };
});
