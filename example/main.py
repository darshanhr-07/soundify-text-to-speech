#!/usr/bin/env -S uv run --script

# /// script
# requires-python = ">=3.9"
# dependencies = [
#     "deep-translator",
#     "gTTS",
#     "pyttsx3",
#     "playsound3",
# ]
# ///

"""Read text from the console and speak it until the user exits."""

import os
import tempfile

import pyttsx3

LANGUAGE_OPTIONS = {
	"1": ("English", ("english", "en-us", "en-gb")),
	"2": ("Hindi", ("hindi", "hi-in")),
	"3": ("Kannada", ("kannada", "kn-in")),
}
LANGUAGE_CODES = {"Hindi": "hi", "Kannada": "kn"}


def select_voice(engine, language: str) -> bool:
	voice_property = engine.getProperty("voices")
	voices = voice_property if isinstance(voice_property, list) else []
	_, language_tokens = next(
		(option for option in LANGUAGE_OPTIONS.values() if option[0].lower() == language.lower()),
		("", ()),
	)

	for voice in voices:
		voice_details = " ".join(
			str(getattr(voice, attribute, ""))
			for attribute in ("id", "name", "languages")
		).lower()
		if any(token in voice_details for token in language_tokens):
			voice_id = getattr(voice, "id", None)
			if voice_id:
				engine.setProperty("voice", voice_id)
				return True

	return False


def choose_language(engine, current_language: str = "English") -> str:
	language_keys = {
		key: language.lower() for key, (language, _) in LANGUAGE_OPTIONS.items()
	}
	while True:
		print("\nChoose a speech language:")
		for key, (language, _) in LANGUAGE_OPTIONS.items():
			print(f"{key}. {language}")
		choice = input(f"Language [{current_language}]: ").strip()
		if not choice:
			return current_language
		selected_key = next(
			(key for key, language in language_keys.items() if choice.lower() in {key, language}),
			None,
		)
		if selected_key is None:
			print("Please choose 1, 2, or 3, or type English, Hindi, or Kannada.")
			continue

		language = LANGUAGE_OPTIONS[selected_key][0]
		if select_voice(engine, language):
			print(f"{language} voice selected.")
		elif language in LANGUAGE_CODES:
			print(f"No local {language} voice found. Online {language} speech will be used.")
		else:
			print(f"No local {language} voice found. Keeping the current voice.")
		return language


def speak_online(text: str, language: str) -> None:
	from deep_translator import GoogleTranslator
	from gtts import gTTS
	from playsound3 import playsound

	language_code = LANGUAGE_CODES[language]
	translated_text = GoogleTranslator(source="auto", target=language_code).translate(text)
	print(f"Translated text: {translated_text}")

	temporary_file = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
	temporary_file.close()
	try:
		gTTS(text=translated_text, lang=language_code).save(temporary_file.name)
		playsound(temporary_file.name)
	finally:
		if os.path.exists(temporary_file.name):
			os.remove(temporary_file.name)


def main() -> None:
	engine = pyttsx3.init()
	engine.setProperty("rate", 125)
	engine.setProperty("volume", 1.0)

	try:
		language = choose_language(engine)
		print(f"\nText to speech is ready in {language}. Type text and press Enter.")
		print("Type 'language' to change language, or 'exit' to stop.")

		while True:
			try:
				text = input("> ").strip()
			except (EOFError, KeyboardInterrupt):
				print()
				break

			command = text.lower()
			if command in {"exit", "quit"}:
				break
			if command == "language":
				language = choose_language(engine, language)
				continue
			if not text:
				continue

			try:
				if language == "English":
					engine.say(text)
					engine.runAndWait()
				else:
					speak_online(text, language)
			except Exception as error:
				print(f"Speech failed: {error}")
	finally:
		engine.stop()


if __name__ == "__main__":
	main()
