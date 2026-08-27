// SmartCare Floating Assistant & Chatbot Engine
document.addEventListener('DOMContentLoaded', function () {
  const chatBubble = document.getElementById('chatBubbleBtn');
  const chatWindow = document.getElementById('chatWindow');
  const closeChat = document.getElementById('closeChatBtn');
  const chatForm = document.getElementById('chatForm');
  const chatInput = document.getElementById('chatInput');
  const chatBody = document.getElementById('chatBody');

  if (!chatBubble || !chatWindow) return;

  chatBubble.addEventListener('click', function () {
    chatWindow.classList.toggle('active');
    if (chatWindow.classList.contains('active')) {
      chatInput.focus();
    }
  });

  if (closeChat) {
    closeChat.addEventListener('click', function () {
      chatWindow.classList.remove('active');
    });
  }

  if (chatForm) {
    chatForm.addEventListener('submit', function (e) {
      e.preventDefault();
      const message = chatInput.value.trim();
      if (!message) return;

      // Append user message
      appendMessage(message, 'user');
      chatInput.value = '';

      // Typing indicator
      const typingId = appendTyping();

      // Send to server
      fetch('/chatbot/api/message/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': getCookie('csrftoken'),
        },
        body: JSON.stringify({ message: message }),
      })
        .then((res) => res.json())
        .then((data) => {
          removeTyping(typingId);
          appendMessage(data.response, 'bot');
        })
        .catch((err) => {
          removeTyping(typingId);
          appendMessage('Sorry, I am having trouble connecting to the hospital services right now. Please try again.', 'bot');
        });
    });
  }

  function appendMessage(text, sender) {
    const msgDiv = document.createElement('div');
    msgDiv.className = `chat-msg ${sender}`;
    msgDiv.innerHTML = text.replace(/\n/g, '<br>');
    chatBody.appendChild(msgDiv);
    chatBody.scrollTop = chatBody.scrollHeight;
  }

  function appendTyping() {
    const id = 'typing-' + Date.now();
    const typingDiv = document.createElement('div');
    typingDiv.id = id;
    typingDiv.className = 'chat-msg bot';
    typingDiv.innerHTML = '<span class="spinner-grow spinner-grow-sm text-primary"></span> <em>SmartCare Assistant is typing...</em>';
    chatBody.appendChild(typingDiv);
    chatBody.scrollTop = chatBody.scrollHeight;
    return id;
  }

  function removeTyping(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
  }

  function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
      const cookies = document.cookie.split(';');
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim();
        if (cookie.substring(0, name.length + 1) === name + '=') {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
          break;
        }
      }
    }
    return cookieValue;
  }
});
