document.addEventListener('DOMContentLoaded', () => {
    const navLinks = document.querySelectorAll('.sidebar nav a');
    const tabContents = document.querySelectorAll('.tab-content');

    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const tabId = link.dataset.tab;

            navLinks.forEach(l => l.classList.remove('active'));
            tabContents.forEach(t => t.classList.remove('active'));

            link.classList.add('active');
            document.getElementById(tabId).classList.add('active');

            if (tabId === 'economy') loadEconomy();
            if (tabId === 'levels') loadLevels();
            if (tabId === 'commands') loadCommands();
            if (tabId === 'moderation') loadModeration();
        });
    });

    loadStats();
    setInterval(loadStats, 30000);

    document.getElementById('welcome-form')?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const guildId = document.getElementById('guild-id').value;
        if (!guildId) return;

        const data = {
            welcome_channel_id: document.getElementById('welcome-channel').value || null,
            welcome_message: document.getElementById('welcome-msg').value || null,
            leave_message: document.getElementById('leave-msg').value || null,
            autorole_id: document.getElementById('autorole-id').value || null,
            enabled: document.getElementById('welcome-enabled').checked ? 1 : 0
        };

        try {
            const res = await fetch(`/api/welcome/${guildId}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });
            const result = await res.json();
            showStatus('welcome-status', result.success ? 'Settings saved!' : 'Error saving settings', result.success);
        } catch (err) {
            showStatus('welcome-status', 'Error: ' + err.message, false);
        }
    });
});

async function loadStats() {
    try {
        const res = await fetch('/api/stats');
        const data = await res.json();
        document.getElementById('total-money').textContent = data.total_money.toLocaleString();
        document.getElementById('total-users').textContent = data.total_users.toLocaleString();
        document.getElementById('total-levels').textContent = data.total_levels.toLocaleString();
        document.getElementById('total-messages').textContent = data.total_messages.toLocaleString();
        document.getElementById('total-commands').textContent = data.total_commands.toLocaleString();
        document.getElementById('total-mod').textContent = data.total_mod_actions.toLocaleString();
    } catch (e) {
        console.error('Failed to load stats:', e);
    }
}

async function loadEconomy() {
    const tbody = document.getElementById('economy-table');
    tbody.innerHTML = '<tr><td colspan="5">Loading...</td></tr>';
    try {
        const res = await fetch('/api/economy');
        const data = await res.json();
        tbody.innerHTML = data.map((row, i) => `
            <tr>
                <td>${i + 1}</td>
                <td>${row.user_id}</td>
                <td>🪙 ${row.balance.toLocaleString()}</td>
                <td>🏦 ${row.bank.toLocaleString()}</td>
                <td><strong>💰 ${row.total.toLocaleString()}</strong></td>
            </tr>
        `).join('');
    } catch (e) {
        tbody.innerHTML = '<tr><td colspan="5">Error loading data</td></tr>';
    }
}

async function loadLevels() {
    const tbody = document.getElementById('levels-table');
    tbody.innerHTML = '<tr><td colspan="5">Loading...</td></tr>';
    try {
        const res = await fetch('/api/levels');
        const data = await res.json();
        tbody.innerHTML = data.map((row, i) => `
            <tr>
                <td>${i + 1}</td>
                <td>${row.user_id}</td>
                <td>Level ${row.level}</td>
                <td>${row.xp} XP</td>
                <td>${row.messages.toLocaleString()}</td>
            </tr>
        `).join('');
    } catch (e) {
        tbody.innerHTML = '<tr><td colspan="5">Error loading data</td></tr>';
    }
}

async function loadCommands() {
    const tbody = document.getElementById('commands-table');
    tbody.innerHTML = '<tr><td colspan="5">Loading...</td></tr>';
    try {
        const res = await fetch('/api/commands');
        const data = await res.json();
        tbody.innerHTML = data.map(row => `
            <tr>
                <td>${row.timestamp}</td>
                <td>${row.username}</td>
                <td>/${row.command}</td>
                <td>${row.args || '-'}</td>
                <td>${row.success ? '✅' : '❌'}</td>
            </tr>
        `).join('');
    } catch (e) {
        tbody.innerHTML = '<tr><td colspan="5">Error loading data</td></tr>';
    }
}

async function loadModeration() {
    const tbody = document.getElementById('moderation-table');
    tbody.innerHTML = '<tr><td colspan="5">Loading...</td></tr>';
    try {
        const res = await fetch('/api/moderation');
        const data = await res.json();
        tbody.innerHTML = data.map(row => `
            <tr>
                <td>${row.timestamp}</td>
                <td>${row.moderator}</td>
                <td><span class="badge">${row.action}</span></td>
                <td>${row.target}</td>
                <td>${row.reason || 'N/A'}</td>
            </tr>
        `).join('');
    } catch (e) {
        tbody.innerHTML = '<tr><td colspan="5">Error loading data</td></tr>';
    }
}

function showStatus(elementId, message, success) {
    const el = document.getElementById(elementId);
    el.textContent = message;
    el.className = 'status-msg ' + (success ? 'success' : 'error');
    setTimeout(() => el.className = 'status-msg', 3000);
}
