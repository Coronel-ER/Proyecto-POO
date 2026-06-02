/**
 * WeatherAI Assistant — Frontend JavaScript
 * Maneja la UI, peticiones al backend Flask y actualización del DOM.
 */

class WeatherAIClient {
  constructor() {
    this.currentWeather = null;

    // DOM References
    this.cityInput = document.getElementById('cityInput');
    this.searchBtn = document.getElementById('searchBtn');
    this.loadingOverlay = document.getElementById('loadingOverlay');
    this.resultsSection = document.getElementById('resultsSection');
    this.chatSection = document.getElementById('chatSection');
    this.chatMessages = document.getElementById('chatMessages');
    this.chatInput = document.getElementById('chatInput');
    this.sendBtn = document.getElementById('sendBtn');
    this.clearChatBtn = document.getElementById('clearChatBtn');
    this.errorToast = document.getElementById('errorToast');
    this.errorText = document.getElementById('errorText');
    this.aiRecommendations = document.getElementById('aiRecommendations');

    this._initEventListeners();
    this._spawnParticles();
  }

  // ─── Event Listeners ─────────────────────────────────────────────────────

  _initEventListeners() {
    this.searchBtn.addEventListener('click', () => this._handleSearch());

    this.cityInput.addEventListener('keypress', (e) => {
      if (e.key === 'Enter') this._handleSearch();
    });

    document.querySelectorAll('.quick-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        this.cityInput.value = btn.dataset.city;
        this._handleSearch();
      });
    });

    this.sendBtn.addEventListener('click', () => this._handleChat());
    this.chatInput.addEventListener('keypress', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        this._handleChat();
      }
    });

    this.clearChatBtn.addEventListener('click', () => this._clearChat());
    document.getElementById('errorClose').addEventListener('click', () => this._hideError());
  }

  // ─── Weather Search ───────────────────────────────────────────────────────

  async _handleSearch() {
    const city = this.cityInput.value.trim();
    if (!city) {
      this._showError('Por favor escribe el nombre de una ciudad.');
      this.cityInput.focus();
      return;
    }

    this._setSearchLoading(true);
    this._hideError();

    try {
      const response = await fetch('/api/weather', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ city })
      });

      const data = await response.json();

      if (!response.ok || !data.success) {
        throw new Error(data.error || 'Error al obtener el clima.');
      }

      this.currentWeather = data.weather;
      this._updateWeatherUI(data.weather);
      this._updateAIRecommendations(data.recommendations);
      this._showResults();
      this._addAIWelcomeMessage(data.weather.city);

    } catch (err) {
      this._showError(err.message);
    } finally {
      this._setSearchLoading(false);
    }
  }

  _updateWeatherUI(weather) {
    document.getElementById('cityName').textContent = weather.city;
    document.getElementById('countryName').textContent =
      weather.country ? `${weather.country}` : 'Información climática';
    document.getElementById('tempMain').textContent = `${weather.temperature}${weather.unit_symbol}`;
    document.getElementById('tempFeels').textContent = `Sensación: ${weather.feels_like}${weather.unit_symbol}`;
    document.getElementById('tempRange').textContent =
      `↓ ${weather.temp_min}° / ↑ ${weather.temp_max}°`;
    document.getElementById('weatherDesc').textContent = weather.description;
    document.getElementById('humidity').textContent = `${weather.humidity}%`;
    document.getElementById('windSpeed').textContent = `${weather.wind_speed} m/s`;
    document.getElementById('pressure').textContent = `${weather.pressure} hPa`;
    document.getElementById('visibility').textContent = `${weather.visibility} km`;
    document.getElementById('cloudiness').textContent = `${weather.cloudiness}%`;

    // Weather icon from OpenWeatherMap
    const iconEl = document.getElementById('weatherIcon');
    iconEl.src = `https://openweathermap.org/img/wn/${weather.icon}@2x.png`;
    iconEl.alt = weather.description;

    // Dynamic background tint based on weather
    this._applyWeatherTheme(weather.weather_id);
  }

  _applyWeatherTheme(weatherId) {
    const card = document.getElementById('weatherCard');
    card.className = 'weather-card';

    if (weatherId >= 200 && weatherId <= 232) {
      card.style.borderColor = 'rgba(168, 85, 247, 0.3)'; // Storm - purple
    } else if (weatherId >= 300 && weatherId <= 531) {
      card.style.borderColor = 'rgba(79, 163, 255, 0.3)'; // Rain - blue
    } else if (weatherId >= 600 && weatherId <= 622) {
      card.style.borderColor = 'rgba(200, 220, 255, 0.3)'; // Snow - white
    } else if (weatherId === 800) {
      card.style.borderColor = 'rgba(255, 200, 60, 0.3)'; // Clear - golden
    } else {
      card.style.borderColor = 'rgba(100, 160, 255, 0.15)';
    }
  }

  _updateAIRecommendations(text) {
    this.aiRecommendations.innerHTML = `<div class="ai-content">${this._formatMarkdown(text)}</div>`;
  }

  // ─── Chat ─────────────────────────────────────────────────────────────────

  async _handleChat() {
    const message = this.chatInput.value.trim();
    if (!message) return;

    this.chatInput.value = '';
    this._addChatBubble('user', message);
    this._setChatLoading(true);

    const typingId = this._addTypingIndicator();

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message })
      });

      const data = await response.json();
      this._removeTypingIndicator(typingId);

      if (!response.ok || !data.success) {
        throw new Error(data.error || 'Error en el chat.');
      }

      this._addChatBubble('assistant', data.response);

    } catch (err) {
      this._removeTypingIndicator(typingId);
      this._addChatBubble('assistant', `⚠️ ${err.message}`);
    } finally {
      this._setChatLoading(false);
    }
  }

  _addChatBubble(role, content) {
    const isUser = role === 'user';
    const bubble = document.createElement('div');
    bubble.className = `chat-bubble ${isUser ? 'user-bubble' : 'assistant-bubble'}`;

    const formattedContent = isUser ? this._escapeHTML(content) : this._formatMarkdown(content);

    bubble.innerHTML = `
      <span class="bubble-avatar">${isUser ? '👤' : '🤖'}</span>
      <div class="bubble-content">${formattedContent}</div>
    `;

    this.chatMessages.appendChild(bubble);
    this._scrollChatToBottom();
  }

  _addTypingIndicator() {
    const id = `typing-${Date.now()}`;
    const bubble = document.createElement('div');
    bubble.className = 'chat-bubble assistant-bubble typing-bubble';
    bubble.id = id;
    bubble.innerHTML = `
      <span class="bubble-avatar">🤖</span>
      <div class="bubble-content">
        <div class="dots"><span></span><span></span><span></span></div>
      </div>
    `;
    this.chatMessages.appendChild(bubble);
    this._scrollChatToBottom();
    return id;
  }

  _removeTypingIndicator(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
  }

  _addAIWelcomeMessage(city) {
    this._addChatBubble('assistant',
      `✅ **¡Listo!** Ya tengo el clima de **${city}** cargado. Puedes preguntarme cualquier cosa, como:\n\n- ¿Necesito paraguas hoy?\n- ¿Qué ropa me recomiendas?\n- ¿Es buen día para hacer ejercicio al aire libre?`
    );
  }

  async _clearChat() {
    try {
      await fetch('/api/chat/clear', { method: 'POST' });
    } catch (_) {}

    this.chatMessages.innerHTML = `
      <div class="chat-bubble assistant-bubble intro-bubble">
        <span class="bubble-avatar">🤖</span>
        <div class="bubble-content">
          <p>Chat reiniciado. ¡Busca una nueva ciudad o hazme una pregunta sobre el clima actual! 🌤</p>
        </div>
      </div>
    `;
  }

  // ─── UI Helpers ───────────────────────────────────────────────────────────

  _showResults() {
    this.resultsSection.classList.remove('hidden');
    this.chatSection.classList.remove('hidden');
    this.resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  _setSearchLoading(isLoading) {
    this.searchBtn.disabled = isLoading;
    if (isLoading) {
      this.searchBtn.innerHTML = '<span class="loading-spinner" style="width:18px;height:18px;border-width:2px;"></span>';
      this.loadingOverlay.classList.add('active');
    } else {
      this.searchBtn.innerHTML = '<span class="btn-text">Consultar</span><span class="btn-icon">→</span>';
      this.loadingOverlay.classList.remove('active');
    }
  }

  _setChatLoading(isLoading) {
    this.chatInput.disabled = isLoading;
    this.sendBtn.disabled = isLoading;
  }

  _showError(message) {
    this.errorText.textContent = message;
    this.errorToast.classList.remove('hidden');
    clearTimeout(this._errorTimeout);
    this._errorTimeout = setTimeout(() => this._hideError(), 6000);
  }

  _hideError() {
    this.errorToast.classList.add('hidden');
  }

  _scrollChatToBottom() {
    requestAnimationFrame(() => {
      this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    });
  }

  // ─── Markdown Formatter ───────────────────────────────────────────────────

  _formatMarkdown(text) {
    if (!text) return '';
    return text
      // Escape HTML first (except we handle it via trusted API)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      // Bold **text**
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      // Italic *text*
      .replace(/\*(.*?)\*/g, '<em>$1</em>')
      // Headers ### ## #
      .replace(/^### (.+)$/gm, '<h3>$1</h3>')
      .replace(/^## (.+)$/gm, '<h2>$1</h2>')
      .replace(/^# (.+)$/gm, '<h1>$1</h1>')
      // Bullet lists - item
      .replace(/^[-•] (.+)$/gm, '<li>$1</li>')
      .replace(/(<li>.*<\/li>\n?)+/g, '<ul>$&</ul>')
      // Numbered lists
      .replace(/^\d+\. (.+)$/gm, '<li>$1</li>')
      // Line breaks
      .replace(/\n\n/g, '</p><p>')
      .replace(/\n/g, '<br>')
      // Wrap in paragraphs
      .replace(/^(?!<[hul])(.+)$/gm, (m) => m.startsWith('<') ? m : `<p>${m}</p>`);
  }

  _escapeHTML(text) {
    return text
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');
  }

  // ─── Particle Effect ──────────────────────────────────────────────────────

  _spawnParticles() {
    const container = document.getElementById('particles');
    const count = 25;

    for (let i = 0; i < count; i++) {
      const p = document.createElement('div');
      p.className = 'particle';

      const left = Math.random() * 100;
      const duration = 15 + Math.random() * 25;
      const delay = Math.random() * 20;
      const size = 1 + Math.random() * 2;

      p.style.cssText = `
        left: ${left}%;
        bottom: -10px;
        width: ${size}px;
        height: ${size}px;
        animation-duration: ${duration}s;
        animation-delay: ${delay}s;
        opacity: ${0.2 + Math.random() * 0.4};
      `;

      // Vary colors
      const colors = ['#4fa3ff', '#00d4ff', '#a855f7', '#10d994'];
      p.style.background = colors[Math.floor(Math.random() * colors.length)];

      container.appendChild(p);
    }
  }
}

// ─── Initialize on DOM ready ──────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  window.weatherAI = new WeatherAIClient();
});
