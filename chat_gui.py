# AI chatbot is a software that can simulate a user conversation
# with a natural language through messaging applications.

import json
import pickle
import random
import threading

import nltk
import numpy as np
from keras.models import load_model
from nltk.stem import WordNetLemmatizer

from speech_to_text import real_time_speech_to_text


def clean_up_sentence(sentence):
    # tokenize the pattern - split words into array
    sentence_words = nltk.word_tokenize(sentence)
    # stem each word - create short form for word
    sentence_words = [lemmatizer.lemmatize(
        word.lower()) for word in sentence_words]
    return sentence_words


# return bag of words array: 0 or 1 for each word in the bag that exists in the sentence


def bow(sentence, words, show_details=True):
    # tokenize the pattern
    sentence_words = clean_up_sentence(sentence)
    # bag of words - matrix of N words, vocabulary matrix
    bag = [0] * len(words)
    for s in sentence_words:
        for i, w in enumerate(words):
            if w == s:
                # assign 1 if current word is in the vocabulary position
                bag[i] = 1
                if show_details:
                    print("found in bag: %s" % w)
    return np.array(bag)


def predict_class(sentence, model):
    # filter out predictions below a threshold
    p = bow(sentence, words, show_details=False)
    res = model.predict(np.array([p]))[0]
    ERROR_THRESHOLD = 0.25
    results = [[i, r] for i, r in enumerate(res) if r > ERROR_THRESHOLD]
    # sort by strength of probability
    results.sort(key=lambda x: x[1], reverse=True)
    return_list = []
    for r in results:
        return_list.append({"intent": classes[r[0]], "probability": str(r[1])})
    return return_list


def getResponse(ints, intents_json):
    list_of_intents = intents_json['intents']
    for i in list_of_intents:
        if i['tag'] == ints[0]['intent']:
            return random.choice(i['responses'])


def chatbot_response(msg):
    ints = predict_class(msg, model)
    res = getResponse(ints, intents)
    return res


# Creating GUI with tkinter


def send():
    msg = EntryBox.get("1.0", 'end-1c').strip()
    EntryBox.delete("0.0", tk.END)
    if msg == '':
        return
    ChatLog.config(state=tk.NORMAL)

    ChatLog.insert(tk.END, "You: " + msg + '\n\n', "user")
    #
    # ChatLog.config(state=tk.NORMAL)
    # ChatLog.config(foreground="#442265", font=("Verdana", 12))
    # ChatLog.insert(tk.END, "You: " + msg + '\n\n')

    res = chatbot_response(msg)
    # ChatLog.config(foreground="#3498DB", font=("Verdana", 12))
    # ChatLog.insert(tk.END, "Bot: " + res + '\n\n')
    #
    # ChatLog.config(state=tk.DISABLED)
    # ChatLog.yview(tk.END)
    ChatLog.insert(tk.END, "Bot: " + res + '\n\n', "bot")

    ChatLog.config(state=tk.DISABLED)
    ChatLog.yview(tk.END)

def mic_operation():
    global is_recording, thread, stop_event

    if is_recording:
        # Stop recording
        stop_event.set()
        MicButton.config(image=mic_photo)
        is_recording = False
        thread = None
        stop_event = None
    else:
        # Start recording
        MicButton.config(image=stop_photo)
        is_recording = True
        stop_event = threading.Event()
        thread = threading.Thread(target=real_time_speech_to_text, args=(EntryBox, stop_event))
        thread.daemon = True  # Ensure the thread ends when the main program exits
        thread.start()


if __name__ == '__main__':
    lemmatizer = WordNetLemmatizer()
    model = load_model('res/chatbot_model.h5')
    intents = json.loads(open('res/intents.json').read())
    words = pickle.load(open('res/words.pkl', 'rb'))
    classes = pickle.load(open('res/classes.pkl', 'rb'))
    is_recording = False
    import tkinter as tk
    from PIL import Image, ImageTk  # You need to install Pillow: pip install pillow

    # Initialize the main window
    base = tk.Tk()
    base.title("ChatBot")

    # Set the window size and disable resizing
    base.geometry("400x500")
    base.resizable(width=False, height=False)

    # Colors
    bg_color = "#F5F5F5"  # Light Gray background
    text_color = "#2C3E50"  # Dark Gray text
    button_color = "#3498DB"  # Blue button
    button_active_color = "#85C1E9"  # Light Blue when button is active
    entry_bg_color = "#FFFFFF"  # White entry box
    entry_text_color = "#2C3E50"  # Dark Gray text for entry
    scroll_color = "#D5D8DC"  # Soft Gray scrollbar

    # Create Chat window
    ChatLog = tk.Text(base, bd=0, bg=bg_color, fg=text_color, height=8, width=50, font=("Arial", 14), wrap=tk.WORD)
    ChatLog.config(state=tk.DISABLED)

    # Define tags for different message types
    ChatLog.tag_configure("user", foreground="#442265", font=("Verdana", 12))
    ChatLog.tag_configure("bot", foreground="#3498DB", font=("Verdana", 12))

    # Bind scrollbar to Chat window
    scrollbar = tk.Scrollbar(base, command=ChatLog.yview, cursor="heart", bg=scroll_color)
    ChatLog['yscrollcommand'] = scrollbar.set

    mic_photo = ImageTk.PhotoImage(Image.open("res/mic.png").convert("RGBA").resize((40, 40), Image.ANTIALIAS))
    stop_photo = ImageTk.PhotoImage(Image.open("res/stop.png").convert("RGBA").resize((40, 40), Image.ANTIALIAS))

    # Create Mic button
    MicButton = tk.Button(base, image=mic_photo, bd=0, bg=button_color, activebackground=button_active_color,
                          command=mic_operation)

    send_photo = ImageTk.PhotoImage(Image.open("res/send.png").convert("RGBA").resize((40, 40), Image.ANTIALIAS))

    # Create Button to send message
    SendButton = tk.Button(base, font=("Verdana", 12, 'bold'), image=send_photo, width=8, height=5, bd=0,
                           bg=button_color, activebackground=button_active_color, fg="#FFFFFF", command=send)

    # Create the box to enter message
    EntryBox = tk.Text(base, bd=0, bg=entry_bg_color, fg=entry_text_color, width=26, height=5, font=("Arial", 12))

    # Place all components on the screen with padding
    scrollbar.place(x=376, y=6, height=386)
    ChatLog.place(x=6, y=6, height=386, width=370)
    EntryBox.place(x=6, y=401, height=90, width=230)
    MicButton.place(x=245, y=401, height=90, width=70)
    SendButton.place(x=320, y=401, height=90, width=70)

    # Add padding for aesthetics
    ChatLog.config(padx=6, pady=6)
    EntryBox.config(padx=6, pady=6)

    # Start the GUI main loop
    base.mainloop()
