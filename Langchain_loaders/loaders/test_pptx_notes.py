from Langchain_loaders.loaders.pptx_with_notes import (
    load_pptx_with_image_and_notes
)


pptx_path = r"D:\Desktop\Langchain_loaders\Langchain_loaders\data\pptx\Final year project.pptx"

docs = load_pptx_with_image_and_notes(pptx_path)

for doc in docs:
    print("=" * 80)
    print(f"Slide: {doc.metadata['slide_number']}")
    print(f"Type: {doc.metadata['content_type']}")
    print(f"Source: {doc.metadata['text_source']}")
    print("Text:")
    print(doc.page_content)
