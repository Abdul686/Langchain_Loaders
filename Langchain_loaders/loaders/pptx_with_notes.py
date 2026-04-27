from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from langchain_core.documents import Document


def load_pptx_with_image_and_notes(pptx_path:"D:\Desktop\Langchain_loaders\Langchain_loaders\data\pptx\Final year project.pptx"):
    prs = Presentation(pptx_path)
    documents = []

    for idx, slide in enumerate(prs.slides):
        slide_number = idx + 1

        has_image_or_flowchart = False
        text_content = []

        # ---- Analyze slide shapes ----
        for shape in slide.shapes:
            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                has_image_or_flowchart = True

            if shape.has_text_frame:
                text = shape.text_frame.text.strip()
                if text:
                    text_content.append(text)

        # ---- Extract speaker notes ----
        speaker_notes = ""
        if slide.notes_slide and slide.notes_slide.notes_text_frame:
            speaker_notes = slide.notes_slide.notes_text_frame.text.strip()

        # ---- Decide content type ----
        if has_image_or_flowchart:
            content_type = "image_flowchart"
            page_text = speaker_notes if speaker_notes else ""
            text_source = "speaker_notes" if speaker_notes else "none"
        else:
            content_type = "text"
            page_text = "\n".join(text_content)
            text_source = "slide_text"

        # ---- Skip empty slides ----
        if not page_text:
            print(
                f"[SKIPPED] Slide {slide_number} | "
                f"type={content_type} | "
                f"reason=no_text_available"
            )
            continue


        # ---- Create LangChain Document ----
        doc = Document(
            page_content=page_text,
            metadata={
                "source": pptx_path,
                "slide_number": slide_number,
                "content_type": content_type,
                "text_source": text_source,
            }
        )

        documents.append(doc)

    return documents
