const textInput = document.querySelector('#textInput');
const languageSelect = document.querySelector('#languageSelect');
const languageBadge = document.querySelector('#languageBadge');
const languageNote = document.querySelector('#languageNote');
const onlineNote = document.querySelector('#onlineNote');
const rateInput = document.querySelector('#rateInput');
const volumeInput = document.querySelector('#volumeInput');
const rateValue = document.querySelector('#rateValue');
const volumeValue = document.querySelector('#volumeValue');
const characterCount = document.querySelector('#characterCount');
const emptyHint = document.querySelector('#emptyHint');
const generateButton = document.querySelector('#generateButton');
const generateLabel = document.querySelector('#generateLabel');
const sampleButton = document.querySelector('#sampleButton');
const resetButton = document.querySelector('#resetButton');
const resultPanel = document.querySelector('#resultPanel');
const audioPlayer = document.querySelector('#audioPlayer');
const playButton = document.querySelector('#playButton');
const downloadButton = document.querySelector('#downloadButton');
const translatedCopy = document.querySelector('#translatedCopy');
const translatedText = document.querySelector('#translatedText');
const feedback = document.querySelector('#feedback');
const serviceStatus = document.querySelector('#serviceStatus');

let audioUrl = null;

const languageInfo = {
  English: { note: 'Works offline with your local voice.', online: false },
  Hindi: { note: 'Translated and voiced online for now.', online: true },
  Kannada: { note: 'Translated and voiced online for now.', online: true },
  Malayalam: { note: 'Translated and voiced online for now.', online: true },
  Tamil: { note: 'Translated and voiced online for now.', online: true },
  Telugu: { note: 'Translated and voiced online for now.', online: true },
};

function setFeedback(message, type = '') {
  feedback.textContent = message;
  feedback.className = `feedback ${type}`;
}

function updateCharacterCount() {
  const count = textInput.value.length;
  characterCount.textContent = `${count.toLocaleString()} / 2,000`;
  emptyHint.textContent = count ? 'Ready when you are.' : 'Your words will appear as audio.';
  characterCount.style.color = count > 1800 ? 'var(--coral)' : '';
}

function updateLanguage() {
  const language = languageSelect.value;
  const info = languageInfo[language];
  languageBadge.textContent = language;
  languageNote.textContent = info.note;
  onlineNote.hidden = !info.online;
  serviceStatus.textContent = info.online ? 'Online voice enabled' : 'Local engine ready';
  audioPlayer.playbackRate = Number(rateInput.value) / 150;
}

function updateRangeValues() {
  rateValue.textContent = rateInput.value;
  volumeValue.textContent = Math.round(Number(volumeInput.value) * 100);
  audioPlayer.volume = Number(volumeInput.value);
  audioPlayer.playbackRate = Number(rateInput.value) / 150;
}

function resetSettings() {
  languageSelect.value = 'English';
  rateInput.value = '150';
  volumeInput.value = '1';
  updateLanguage();
  updateRangeValues();
  setFeedback('Settings reset.', 'success');
}

function clearAudio() {
  audioPlayer.pause();
  audioPlayer.removeAttribute('src');
  audioPlayer.load();
  if (audioUrl) {
    URL.revokeObjectURL(audioUrl);
    audioUrl = null;
  }
  resultPanel.hidden = true;
  translatedCopy.hidden = true;
  downloadButton.removeAttribute('href');
}

function setBusy(isBusy) {
  generateButton.disabled = isBusy;
  sampleButton.disabled = isBusy;
  resetButton.disabled = isBusy;
  generateLabel.textContent = isBusy ? 'Creating your audio...' : 'Generate speech';
  serviceStatus.textContent = isBusy ? 'Working on it...' : (languageInfo[languageSelect.value].online ? 'Online voice enabled' : 'Local engine ready');
}

async function generateSpeech() {
  const text = textInput.value.trim();
  if (!text) {
    setFeedback('Add a few words before generating speech.');
    textInput.focus();
    return;
  }
  if (text.length > 2000) {
    setFeedback('Your text is longer than the 2,000 character limit.');
    return;
  }

  clearAudio();
  setBusy(true);
  setFeedback('');
  try {
    const response = await fetch('/api/synthesize', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        text,
        language: languageSelect.value,
        rate: Number(rateInput.value),
        volume: Number(volumeInput.value),
      }),
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({}));
      throw new Error(error.error || 'Speech could not be generated.');
    }

    const blob = await response.blob();
    audioUrl = URL.createObjectURL(blob);
    audioPlayer.src = audioUrl;
    audioPlayer.playbackRate = Number(rateInput.value) / 150;
    downloadButton.href = audioUrl;
    downloadButton.download = response.headers.get('X-Speech-Filename') || 'soundify-speech.wav';

    const translatedHeader = response.headers.get('X-Translated-Text');
    const translated = translatedHeader ? decodeURIComponent(translatedHeader) : '';
    if (translated) {
      translatedText.textContent = translated;
      translatedCopy.hidden = false;
    }
    resultPanel.hidden = false;
    resultPanel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    setFeedback('Your audio is ready to play.', 'success');
  } catch (error) {
    setFeedback(error.message || 'The server could not be reached.');
  } finally {
    setBusy(false);
  }
}

sampleButton.addEventListener('click', () => {
  textInput.value = 'The best ideas deserve a little room to breathe.';
  updateCharacterCount();
  textInput.focus();
});
resetButton.addEventListener('click', resetSettings);
languageSelect.addEventListener('change', updateLanguage);
rateInput.addEventListener('input', updateRangeValues);
volumeInput.addEventListener('input', updateRangeValues);
textInput.addEventListener('input', updateCharacterCount);
generateButton.addEventListener('click', generateSpeech);
playButton.addEventListener('click', () => {
  if (audioPlayer.paused) {
    audioPlayer.play();
  } else {
    audioPlayer.pause();
  }
});
audioPlayer.addEventListener('play', () => {
  playButton.textContent = 'Ⅱ';
});
audioPlayer.addEventListener('pause', () => {
  playButton.textContent = '▶';
});
audioPlayer.addEventListener('ended', () => {
  playButton.textContent = '▶';
});
window.addEventListener('beforeunload', () => { if (audioUrl) URL.revokeObjectURL(audioUrl); });

updateCharacterCount();
updateLanguage();
updateRangeValues();
