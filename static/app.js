const form = document.getElementById('chatForm');
const input = document.getElementById('messageInput');
const chatWindow = document.getElementById('chatWindow');
const statusLabel = document.getElementById('serviceStatus');
const aiStatus = document.getElementById('aiStatus');

function addMessage(text, kind) {
  const row = document.createElement('div');
  row.className = `message ${kind}-message`;
  if (kind === 'assistant') {
    const avatar = document.createElement('span');
    avatar.className = 'message-avatar';
    avatar.textContent = 'M';
    row.append(avatar);
  }
  const paragraph = document.createElement('p');
  paragraph.textContent = text;
  row.append(paragraph);
  chatWindow.append(row);
  chatWindow.scrollTop = chatWindow.scrollHeight;
  return row;
}

async function checkHealth() {
  try {
    const response = await fetch('/api/health');
    const health = await response.json();
    aiStatus.textContent = health.azure_openai_configured ? 'Configured' : 'Setup needed';
    statusLabel.textContent = health.azure_openai_configured ? 'AI service configured' : 'AI setup needed';
  } catch {
    aiStatus.textContent = 'Unavailable';
    statusLabel.textContent = 'Service unavailable';
  }
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message) return;
  addMessage(message, 'user');
  input.value = '';
  input.style.height = 'auto';
  const pending = addMessage('Thinking…', 'assistant');
  const sendButton = form.querySelector('button');
  sendButton.disabled = true;
  try {
    const response = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || 'The assistant could not respond.');
    pending.querySelector('p').textContent = data.reply;
  } catch (error) {
    pending.querySelector('p').textContent = error.message || 'Could not reach the assistant. Please try again.';
    pending.classList.add('error-message');
  } finally {
    sendButton.disabled = false;
    input.focus();
  }
});

input.addEventListener('input', () => {
  input.style.height = 'auto';
  input.style.height = `${Math.min(input.scrollHeight, 140)}px`;
});

checkHealth();
