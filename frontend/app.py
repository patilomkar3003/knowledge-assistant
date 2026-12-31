import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000/documents/upload"


st.title("Knowledge Assistant")

st.write("Welcome to AI Document Intelligence!")

st.header("Document Management")

name = st.text_input("Enter your name")
st.write(f"Hello {name}!")


uploaded_file = st.file_uploader(
    "upload a document",
    type=["pdf", "docx", "txt"]
)

if uploaded_file is not None:

    if st.button("Upload Document"):

        files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                uploaded_file.type
            )
        }
        try:
            response = requests.post(
                API_URL,
                files=files,
                timeout=30
            )

        except requests.exceptions.ConnectionError:
            st.error("Cannot connect to FastAPI. Is the backend running?")
            st.stop()

        except requests.exceptions.Timeout:
            st.error("Request timed out. Please try again.")
            st.stop()



        if response.status_code == 200:
            st.success("Document uploaded successfully!")
            st.json(response.json())

        else:
            st.error("Document upload failed!")
            st.json(response.json())




st.header("Uploaded Documents")

if st.button("View Uploaded Documents"):
    response = requests.get(
    "http://127.0.0.1:8000/documents",
    timeout=30
)

    if response.status_code == 200:
        documents = response.json()
        for document in documents:
            st.write(f"**Filename:** {document['filename']}")
            st.write(f"**Document ID:** {document['document_id']}")
            st.write(f"**Uploaded At:** {document['uploaded_at']}")
            st.divider()
    else:
        st.error("Unable to fetch documents")

st.subheader("Get Document by ID")

document_id = st.number_input(
    "Enter Document ID",
    min_value=1,
    step=1
)

if st.button("Get Document"):
    response = requests.get(
        f"http://127.0.0.1:8000/documents/{document_id}",
        timeout=30
    )

    if response.status_code == 200:
        document = response.json()["document"]
        st.write(f"**Filename:** {document['filename']}")
        st.write(f"**Document ID:** {document['document_id']}")
        st.write(f"**Uploaded At:** {document['uploaded_at']}")
    else:
        st.error("Document not found")

st.subheader("Delete Document")

delete_id = st.number_input(
    "Enter Document ID to delete",
    min_value=1,
    step=1,
    key="delete_id"
)

if st.button("Delete Document"):
    response = requests.delete(
        f"http://127.0.0.1:8000/documents/{delete_id}",
        timeout=30
    )

    if response.status_code == 200:
        st.success("Document deleted successfully!")
    elif response.status_code == 404:
        st.error("Document not found!")
    else:
        st.error("Failed to delete document!")
