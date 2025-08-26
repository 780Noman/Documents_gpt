# DocumentGPT

DocumentGPT is an interactive application that allows you to chat with your documents. Upload your files, and ask questions about them. The application is built with Streamlit and uses a Retrieval-Augmented Generation (RAG) architecture powered by Google's Gemini models.

## About The Project

This project is designed to provide a simple and intuitive interface for extracting information from your documents. You can upload files in various formats (PDF, DOCX, TXT, CSV), and the application will process them to create a searchable knowledge base. You can then ask questions in natural language, and the application will provide answers based on the content of your documents.

## Features

*   **Multiple File Formats:** Supports PDF, DOCX, TXT, and CSV files.
*   **Interactive Chat:** Ask questions and get answers in a chat-like interface.
*   **Document Summary:** Generate a summary of the uploaded documents with a single click.
*   **Configurable Model:** Choose from different Gemini models and adjust the temperature for the responses.
*   **Clear Chat:** Easily clear the chat history and start a new conversation.

## Getting Started

To get a local copy up and running, follow these simple steps.

### Prerequisites

*   Python 3.7+
*   An API key for the Gemini model.

### Installation

1.  Clone the repo
    ```sh
    git clone https://github.com/your_username/DocumentGPT.git
    ```
2.  Install the required packages
    ```sh
    pip install -r requirements.txt
    ```
3.  Get a Gemini API key at [https://makersuite.google.com/](https://makersuite.google.com/)

## Usage

1.  Run the Streamlit application:
    ```sh
    streamlit run app.py
    ```
2.  Enter your Gemini API key in the sidebar.
3.  Upload your documents.
4.  Click the "Process" button.
5.  Ask questions in the chat input field.
6.  Click the "Summarize" button to get a summary of the documents.

## Future Enhancements

*   **Conversational Memory:** Implement a mechanism to remember the context of the conversation.
*   **Support for More File Formats:** Add support for other file formats like images (using OCR).
*   **Improved UI/UX:** Enhance the user interface for a better user experience.
*   **Deploy to Cloud:** Deploy the application to a cloud platform like Streamlit Community Cloud, AWS, or GCP.

