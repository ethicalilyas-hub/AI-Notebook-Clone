
from pathlib import Path


# Permanent document storage folder
BASE_DIR = Path(__file__).resolve().parent.parent

SOURCES_DIR = BASE_DIR / "data" / "sources"


# Create folder automatically
SOURCES_DIR.mkdir(parents=True, exist_ok=True)


# Save uploaded documents
def save_uploaded_documents(uploaded_files):

    saved_count = 0

    for file in uploaded_files:

        filename = Path(file.name).name

        extension = Path(filename).suffix.lower()

        if extension not in [".pdf", ".txt"]:
            continue

        file_path = SOURCES_DIR / filename

        file_data = file.getvalue()

        # Save document permanently
        if (
            not file_path.exists()
            or file_path.read_bytes() != file_data
        ):

            file_path.write_bytes(file_data)

            saved_count += 1

    return saved_count


# Get all permanently saved documents
def get_saved_documents():

    SOURCES_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    documents = []

    for file_path in SOURCES_DIR.iterdir():

        if (
            file_path.is_file()
            and file_path.suffix.lower() in [".pdf", ".txt"]
        ):

            documents.append(file_path)

    return sorted(
        documents,
        key=lambda path: path.name.lower()
    )


# Delete a saved document
def delete_saved_document(filename):

    filename = Path(filename).name

    file_path = SOURCES_DIR / filename

    if file_path.exists() and file_path.is_file():

        file_path.unlink()

        return True

    return False
