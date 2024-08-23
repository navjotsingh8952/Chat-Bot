import json
import os
import queue

import sounddevice as sd
import vosk

vosk_model_path = "res/vosk-model-small-en-us-0.15"

# Initialize the Vosk model
if not os.path.exists(vosk_model_path):
    print("Model not found.")
    exit(1)

model = vosk.Model(vosk_model_path)
q = queue.Queue()


# Callback function to receive audio data from the microphone
def callback(indata, frames, time, status):
    q.put(bytes(indata))


# Real-time Speech to Text Function
def real_time_speech_to_text(EntryBox=None, stop_event=None):
    with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16', channels=1, callback=callback):
        print("Listening in real-time...")
        recognizer = vosk.KaldiRecognizer(model, 16000)

        while True:
            if stop_event is not None and stop_event.is_set():
                return

            data = q.get()
            if recognizer.AcceptWaveform(data):
                result = json.loads(recognizer.Result())
                print("You said:", result['text'])
                if result['text'] != "" and EntryBox is not None:
                    EntryBox.delete("0.0", "end")
                    EntryBox.insert("1.0", result['text'])


if __name__ == '__main__':
    # Start real-time speech recognition
    real_time_speech_to_text()
