<p align="center">
  <img src=".github/logo.svg?sanitize=true" width="200px" height="200px">
</p>
<h2 align="center">Offline Text To Speech (TTS) converter for Python </h2>


[![Downloads](https://pepy.tech/badge/pyttsx3)](https://pepy.tech/project/pyttsx3) ![Downloads](https://pepy.tech/badge/pyttsx3/month)  [![](https://img.shields.io/github/languages/code-size/nateshmbhat/pyttsx3.svg?style=plastic)](https://github.com/nateshmbhat/pyttsx3)  [![](https://img.shields.io/github/license/nateshmbhat/pyttsx3?style=plastic)](https://github.com/nateshmbhat/pyttsx3) [![](https://img.shields.io/pypi/v/pyttsx3.svg?style=plastic)](https://pypi.org/project/pyttsx3/) [![](https://img.shields.io/github/languages/top/nateshmbhat/pyttsx3.svg?style=plastic)](https://github.com/nateshmbhat/pyttsx3) [![](https://img.shields.io/badge/author-nateshmbhat-green.svg)](https://github.com/nateshmbhat)


`pyttsx3` is a text-to-speech conversion library in Python. Unlike alternative libraries, **it works offline**.

<a class="bmc-button" target="_blank" href="https://www.buymeacoffee.com/nateshmbhat"><img src="https://cdn.buymeacoffee.com/buttons/bmc-new-btn-logo.svg" alt="Buy me a coffee 😇"><span style="margin-left:5px;font-size:19px !important;">Buy me a coffee 😇</span></a>

## Installation :

	pip install pyttsx3

> If you get installation errors , make sure you first upgrade your wheel version using :
`pip install --upgrade wheel`


## Features :

- ✨Fully **OFFLINE** text to speech conversion
- 🎈 Choose among different voices installed in your system
- 🎛 Control speed/rate of speech
- 🎚 Tweak Volume
- 📀 Save the speech audio as a file
- ❤️ Simple, powerful, & intuitive API


#### Linux installation requirements :

+ If you are on a Linux system and if the voice output is not working, then  :

	Install espeak-ng and libespeak1 as shown below:

	```
	sudo apt update && sudo apt install espeak-ng libespeak1
	```

## Usage :

```python3
import pyttsx3
engine = pyttsx3.init()

# For Mac, If you face error related to "pyobjc" when running the `init()` method :
# Install 9.0.1 version of pyobjc : "pip install pyobjc>=9.0.1"

engine.say("I will speak this text")
engine.runAndWait()
```

**Single line usage with speak function with default options**

```python3
import pyttsx3
pyttsx3.speak("I will speak this text")
```

**Changing Voice , Rate and Volume :**

```python3
import pyttsx3
engine = pyttsx3.init() # object creation

# RATE
rate = engine.getProperty('rate')   # getting details of current speaking rate
print (rate)                        # printing current voice rate
engine.setProperty('rate', 125)     # setting up new voice rate

# VOLUME
volume = engine.getProperty('volume')   # getting to know current volume level (min=0 and max=1)
print (volume)                          # printing current volume level
engine.setProperty('volume',1.0)        # setting up volume level  between 0 and 1

# VOICE
voices = engine.getProperty('voices')       # getting details of current voice
#engine.setProperty('voice', voices[0].id)  # changing index, changes voices. 0 for male
engine.setProperty('voice', voices[1].id)   # changing index, changes voices. 1 for female

engine.say("Hello World!")
engine.say('My current speaking rate is ' + str(rate))
engine.runAndWait()
engine.stop()

# Saving Voice to a file
# On Linux, make sure that 'espeak-ng' is installed
engine.save_to_file('Hello World', 'test.mp3')
engine.runAndWait()
```

### **Full documentation of the Library**

https://pyttsx3.readthedocs.io

#### Included Text-To-Speech Engines by Operating System
|                         | Linux | macOS | Windows |
|-------------------------|:-----:|:-----:|:-------:|
| [AVSpeech][]            |       |   ✅︎  |         |
| [eSpeak][]              |   ✅︎  |   ✅︎  |    ✅︎   |
| [NSSpeechSynthesizer][] |       |   ✅︎  |         |
| [SAPI5][]               |       |       |    ✅︎   |

> [!NOTE]
> * AVSpeechSynthesizer support is still experimental.
> * NSSpeechSynthesizer is deprecated by Apple.

[AVSpeech]: https://developer.apple.com/documentation/avfoundation/speech_synthesis
[eSpeak]: https://github.com/espeak-ng/espeak-ng?tab=readme-ov-file#readme
[NSSpeechSynthesizer]: https://developer.apple.com/documentation/appkit/nsspeechsynthesizer
[SAPI5]: https://learn.microsoft.com/en-us/previous-versions/windows/desktop/ms723627(v=vs.85)

Feel free to wrap another text-to-speech engine for use with ``pyttsx3``.

### Project Links :

* PyPI (https://pypi.org/project/pyttsx3)
* GitHub (https://github.com/nateshmbhat/pyttsx3)
* Full Documentation (https://pyttsx3.readthedocs.org)

## Soundify browser website

Soundify is the browser version of this project. It keeps the core `pyttsx3`
library and adds a Flask backend plus a responsive HTML, CSS, and JavaScript
website.

### What was built

- Sky-blue responsive website for phones, tablets, laptops, and desktops.
- Soundify branding, custom fonts, glow effects, and a subtle speaking-themed
	background animation.
- Text area with sample text, clear character count, and a 2,000-character
	limit.
- Language selection for English, Hindi, Kannada, Malayalam, Tamil, and Telugu.
- Speaking pace from 80 to 300 wpm.
- Volume control from 0% to 100%.
- Temporary audio playback and download.
- Translation preview for non-English languages.
- Clear loading, success, warning, and error messages.
- Accessible labels, keyboard focus states, and reduced-motion support.

### How the parts work

```text
Browser website
	HTML + CSS + JavaScript
				|
				| fetch() JSON request
				v
Flask backend
	backend/app.py
				|
				v
Speech service
	backend/speech_service.py
				|
				+-- English: local pyttsx3, then online gTTS fallback
				+-- Other languages: deep-translator, then gTTS
				+-- Temporary audio file returned to the browser
```

### Frontend

The frontend is in `frontend/`:

- `index.html` contains the website structure and accessible controls.
- `style.css` contains the sky-blue theme, responsive layout, fonts, glow,
	and background animation.
- `app.js` sends requests to Flask, updates the sliders, plays audio, shows
	translated text, and removes old browser audio URLs.

The frontend does not generate speech by itself. It sends the text and settings
to the backend and plays the audio returned by the backend.

### Backend

The backend is in `backend/`:

- `app.py` serves the website and provides the API routes.
- `speech_service.py` validates input and owns translation and speech logic.
- The backend accepts only the six supported languages and validates text, rate,
	and volume values.
- Audio files use unique temporary names and are removed after the response.
- User text is not saved permanently.

API routes:

```text
GET  /              Website
GET  /api/health    Service health check
POST /api/synthesize Generate audio
POST /api/translate  Preview translated text
```

### Language and internet behavior

English first tries the local `pyttsx3` engine. If the local environment cannot
export a usable audio file, the backend uses online `gTTS` fallback audio.
Hindi, Kannada, Malayalam, Tamil, and Telugu use `deep-translator` and `gTTS`.
Therefore, the multilingual website requires an internet connection.

The web playback rate is applied consistently to all six languages. The default
is 150 wpm, and the user can adjust it between 80 and 300 wpm. Volume is
applied from 0% to 100% in the browser and is also sent to the backend.

## Run Soundify locally

From the project root on Windows:

```powershell
cd "C:\Users\BMSIT\Downloads\text-to-speech\pyttsx3-master"
.\.venv\Scripts\python.exe -m pip install -r requirements-web.txt
.\.venv\Scripts\python.exe backend\app.py
```

Open http://127.0.0.1:5000 in a browser.

Run tests with:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Upload to GitHub

Do not upload `.venv/`, cache folders, or generated audio. They are already
covered by `.gitignore`.

```powershell
git init
git add .
git commit -m "Prepare Soundify for deployment"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/soundify-text-to-speech.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username. GitHub may ask you to verify
your email before accepting the push.

## Deploy on Render for free

The repository includes `render.yaml`, so Render can configure the service
automatically from GitHub.

1. Push this project to GitHub.
2. Sign in at https://render.com with GitHub.
3. Choose **New > Blueprint**.
4. Select the Soundify repository.
5. Confirm the free web service and deploy it.

If Render asks for manual settings, use:

```text
Build command: pip install -r requirements-web.txt
Start command: gunicorn --bind 0.0.0.0:$PORT backend.app:app
Health check: /api/health
```

Render provides a public URL such as:

```text
https://soundify-example.onrender.com
```

Anyone can open that URL from a phone or computer. Free services may sleep
after inactivity, so the first request can take a little longer.

## Run with Docker

The project includes `Dockerfile` and `.dockerignore`.

Build the image:

```powershell
docker build -t soundify .
```

Run the container:

```powershell
docker run --rm -p 5000:10000 -e PORT=10000 soundify
```

Open http://127.0.0.1:5000 in a browser. Docker runs the Flask application with
Gunicorn and serves the same frontend and API. Hindi, Kannada, Malayalam,
Tamil, Telugu, and the English online fallback require internet access.

For a Docker host, use its public port and keep the container bound to
`0.0.0.0`. Never enable Flask debug mode in a public deployment.
