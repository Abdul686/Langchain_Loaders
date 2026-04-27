from pptx import Presentation
from langchain_core.documents import Document



def load_pptx_python_pptx(file_path:"D:\Desktop\Langchain_loaders\Langchain_loaders\data\pptx\FERGANA MEDICAL INSTITUTE.pptx"):
    prs = Presentation(file_path)
    documents = []

    for slide_number, slide in enumerate(prs.slides, start=1):
        slide_text = []

        for shape in slide.shapes:
            if shape.has_text_frame:
                slide_text.append(shape.text)

        content = "\n".join(slide_text).strip()
        if content:
            documents.append(
                Document(
                    page_content=content,
                    metadata={
                        "source": file_path,
                        "slide_number": slide_number,
                        "type": "pptx",
                        "loader": "python-pptx"
                    }
                )
            )

    return documents

if __name__ == "__main__":
    docs = load_pptx_python_pptx("D:\Desktop\Langchain_loaders\Langchain_loaders\data\pptx\FERGANA MEDICAL INSTITUTE.pptx")

    print(f"Total slides extracted: {len(docs)}\n")

    for doc in docs:
        print(f"Slide {doc.metadata['slide_number']}")
        print(doc.page_content)
        print("-" * 80)
