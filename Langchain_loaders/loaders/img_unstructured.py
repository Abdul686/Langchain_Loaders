from unstructured.partition.image import partition_image

elements = partition_image(
    filename="D:\Desktop\Langchain_loaders\Langchain_loaders\data\images\images.jpg"
)

text = "\n".join(
    el.text for el in elements if el.text
)

print(text)
