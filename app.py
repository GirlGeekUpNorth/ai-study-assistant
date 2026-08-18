import streamlit as st
import os
from dotenv import load_dotenv
from google import genai

# Load the API key from the .env file
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

# Connect to Gemini
client = genai.Client(api_key=api_key)

if "result" not in st.session_state:
    st.session_state.result = None

# Function for sending a prompt to Gemini
def ask_ai(prompt):
    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt
    )

    return response.text

# Page title
st.title("AI Study Assistant")

st.write(
    "Turn your revision notes into summaries, flashcards, quizzes "
    "and simple explanations."
)

# Notes input
notes = st.text_area(
    "Paste your revision notes here:",
    height=250
)

# Choose what the AI should create
option = st.selectbox(
    "What would you like to create?",
    [
        "Summary",
        "Flashcards",
        "Quiz",
        "Explain a concept"
    ]
)

# Generate button
if st.button("Generate"):

    if not notes.strip():

        st.warning("Please enter some notes first.")

    else:

        if option == "Summary":

            prompt = f"""
            Summarise these notes clearly and concisely.

            Use bullet points and make the summary suitable
            for a learner who is revising the topic.

            Notes:

            {notes}
            """

        elif option == "Flashcards":

            prompt = f"""
            Create 8 revision flashcards from these notes.

            Format each flashcard as:

            Question:
            Answer:

            Notes:

            {notes}
            """

        elif option == "Quiz":

            prompt = f"""
            Create a 5-question multiple-choice revision quiz
            from these notes.

            For each question include:
            - the question
            - four possible answers
            - the correct answer

            Notes:

            {notes}
            """

        elif option == "Explain a concept":

            prompt = f"""
            Explain the main concepts in these notes using
            simple language and examples.

            Notes:

            {notes}
            """


        # Send our completed prompt to Gemini
        st.session_state.result = ask_ai(prompt)


        # Display the result
        st.subheader(option)

        st.write(st.session_state.result)

uploaded_file = st.file_uploader(
    "Or upload your notes",
    type=["txt", "pdf", "docx"]
)

def read_txt(file):
    return file.read().decode("utf-8")

from pypdf import PdfReader

def read_pdf(file):

    reader = PdfReader(file)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text

from docx import Document

def read_docx(file):

    document = Document(file)

    text = ""

    for paragraph in document.paragraphs:
        text += paragraph.text + "\n"

    return text

if uploaded_file:

    if uploaded_file.name.endswith(".txt"):
        notes = read_txt(uploaded_file)

    elif uploaded_file.name.endswith(".pdf"):
        notes = read_pdf(uploaded_file)

    elif uploaded_file.name.endswith(".docx"):
        notes = read_docx(uploaded_file)

    st.text_area(
        "Extracted notes:",
        notes,
        height=250
    )

import time
from google.genai import errors

def ask_ai(prompt):
    max_attempts = 3

    for attempt in range(max_attempts):

        try:
            response = client.models.generate_content(
                model="gemini-3.6-flash",
                contents=prompt
            )

            return response.text

        except errors.ServerError:

            if attempt < max_attempts - 1:
                time.sleep(2 ** attempt)

            else:
                return (
                    "The AI service is currently busy. "
                    "Please wait a moment and try again."
                )

import json
from datetime import datetime

def save_session(activity, result):

    session = {
        "date": str(datetime.now()),
        "activity": activity,
        "result": result
    }

    try:
        with open("sessions.json", "r") as file:
            sessions = json.load(file)

    except FileNotFoundError:
        sessions = []

    sessions.append(session)

    with open("sessions.json", "w") as file:
        json.dump(sessions, file, indent=4)

if st.button("Save session"):

    if st.session_state.result:

        save_session(
            option,
            st.session_state.result
        )

        st.success("Revision session saved!")

    else:

        st.warning("Generate some study material before saving.")

def load_sessions():

    try:

        with open("sessions.json", "r") as file:

            return json.load(file)

    except FileNotFoundError:

        return []

st.divider()

st.subheader("Revision History")

sessions = load_sessions()

if not sessions:

    st.write("No revision sessions saved yet.")

else:

    for session in reversed(sessions):

        with st.expander(
            f"{session['activity']} - {session['date']}"
        ):

            st.write(session["result"])