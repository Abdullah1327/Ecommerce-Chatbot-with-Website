// ============================================================
// CHATBOT WIDGET LOGIC
// ============================================================

const chatbotPanel = document.getElementById('chatbotPanel');
const chatbotToggle = document.getElementById('chatbotToggle');
const chatbotClose = document.getElementById('chatbotClose');
const chatbotMessages = document.getElementById('chatbotMessages');
const chatInput = document.getElementById('chatInput');
const chatSend = document.getElementById('chatSend');
const chatbotIcon = document.getElementById('chatbotIcon');

let isOpen = false;
let conversationHistory = [];
let isTyping = false;

// Greeting shown once
let greetingShown = false;

// ---- Toggle Open/Close ----
function openChatbot() {
  isOpen = true;
  chatbotPanel.classList.add('open');
  chatbotIcon.textContent = '✕';
  chatInput.focus();
  if (!greetingShown) {
    greetingShown = true;
    setTimeout(() => {
      addBotMessage(
        "👋 Hey there! I'm **TechBot**, your personal assistant at **TechNova**.\n\n" +
        "I can help you:\n" +
        "• 📱 Find the perfect product\n" +
        "• 🛒 Place an order\n" +
        "• 📦 Track your order\n" +
        "• ❓ Answer any questions\n\n" +
        "What can I do for you today?"
      );
    }, 300);
  }
}

function closeChatbot() {
  isOpen = false;
  chatbotPanel.classList.remove('open');
  chatbotIcon.textContent = '💬';
}

chatbotToggle.addEventListener('click', () => {
  if (isOpen) closeChatbot();
  else openChatbot();
});

chatbotClose.addEventListener('click', closeChatbot);

// ---- Format bot message (mini markdown) ----
function formatMessage(text) {
  return text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/\n/g, '<br/>');
}

// ---- Add message to chat ----
function addUserMessage(text) {
  const div = document.createElement('div');
  div.className = 'chat-msg user';
  div.innerHTML = `
    <div class="chat-msg-avatar">👤</div>
    <div class="chat-msg-bubble">${escapeHtml(text)}</div>
  `;
  chatbotMessages.appendChild(div);
  scrollToBottom();
}

function addBotMessage(text) {
  const div = document.createElement('div');
  div.className = 'chat-msg bot';
  div.innerHTML = `
    <div class="chat-msg-avatar">🤖</div>
    <div class="chat-msg-bubble">${formatMessage(text)}</div>
  `;
  chatbotMessages.appendChild(div);
  scrollToBottom();
}

function showTypingIndicator() {
  const div = document.createElement('div');
  div.className = 'chat-msg bot';
  div.id = 'typingIndicator';
  div.innerHTML = `
    <div class="chat-msg-avatar">🤖</div>
    <div class="chat-typing">
      <span></span><span></span><span></span>
    </div>
  `;
  chatbotMessages.appendChild(div);
  scrollToBottom();
}

function removeTypingIndicator() {
  const indicator = document.getElementById('typingIndicator');
  if (indicator) indicator.remove();
}

function scrollToBottom() {
  chatbotMessages.scrollTop = chatbotMessages.scrollHeight;
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.appendChild(document.createTextNode(text));
  return div.innerHTML;
}

// ---- Send message ----
async function sendMessage(text) {
  if (!text.trim() || isTyping) return;

  const userText = text.trim();
  addUserMessage(userText);
  chatInput.value = '';
  chatInput.style.height = 'auto';

  // Add to history
  conversationHistory.push({ role: 'user', content: userText });

  isTyping = true;
  chatSend.disabled = true;
  showTypingIndicator();

  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: userText,
        messages: conversationHistory.slice(-10)
      })
    });

    const data = await res.json();
    removeTypingIndicator();

    if (data.reply) {
      addBotMessage(data.reply);
      conversationHistory.push({ role: 'assistant', content: data.reply });

      // If order placed, show a special notification
      if (data.order_placed) {
        setTimeout(() => {
          addBotMessage(
            `🎉 **Order Summary:**\n` +
            `Order ID: **${data.order_id}**\n` +
            `Save this to track your order later!\n` +
            `Type: *"Track my order ORD-XXXXXX"* anytime.`
          );
        }, 800);
      }
    } else if (data.error) {
      addBotMessage('❌ ' + data.error);
    }
  } catch (err) {
    removeTypingIndicator();
    addBotMessage('⚠️ Connection error. Please check your internet and try again.');
    console.error('Chatbot error:', err);
  }

  isTyping = false;
  chatSend.disabled = false;
  chatInput.focus();
}

// ---- Send button ----
chatSend.addEventListener('click', () => sendMessage(chatInput.value));

// ---- Enter key (Shift+Enter = new line) ----
chatInput.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMessage(chatInput.value);
  }
});

// ---- Auto-grow textarea ----
chatInput.addEventListener('input', () => {
  chatInput.style.height = 'auto';
  chatInput.style.height = Math.min(chatInput.scrollHeight, 120) + 'px';
});

// ---- Quick replies ----
function sendQuickReply(text) {
  if (!isOpen) openChatbot();
  setTimeout(() => sendMessage(text), 100);
}

// ---- Order product directly from product card ----
function orderProduct(productName) {
  if (!isOpen) openChatbot();
  setTimeout(() => {
    sendMessage(`I want to order the ${productName}`);
  }, 300);
}
