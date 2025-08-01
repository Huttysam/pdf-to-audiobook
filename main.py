import pdfplumber
import pyttsx3
import fitz
from PIL import Image
import os
from transformers import BlipProcessor, BlipForConditionalGeneration
from gtts import gTTS

engine = pyttsx3.init()
processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")

def descrever_imagem(caminho_imagem):
    image = Image.open(caminho_imagem).convert("RGB")
    inputs = processor(images=image, return_tensors="pt")
    out = model.generate(**inputs)
    descricao = processor.decode(out[0], skip_special_tokens=True)
    return descricao

def extrair_texto(pdf_path):
    texto = ""
    with pdfplumber.open(pdf_path) as pdf:
        for i, pagina in enumerate(pdf.pages):
            texto_pagina = pagina.extract_text()
            if texto_pagina:
                texto += f"\n--- Página {i+1} ---\n{texto_pagina}\n"
    return texto

def extrair_imagens(pdf_path):
    doc = fitz.open(pdf_path)
    descricoes = ""
    for page_num in range(len(doc)):
        page = doc[page_num]
        imagens = page.get_images(full=True)
        for img_index, img in enumerate(imagens):
            xref = img[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image["image"]
            image_filename = f"pagina{page_num+1}_imagem{img_index+1}.png"
            with open(image_filename, "wb") as f:
                f.write(image_bytes)
            descricao = descrever_imagem(image_filename)
            descricoes += f"\n[Descrição da imagem na página {page_num+1}]: {descricao}\n"
            os.remove(image_filename)
    return descricoes

def gerar_audiobook(texto, nome_arquivo="audiobook.mp3"):
    try:
        caminho_completo = os.path.abspath(nome_arquivo)
        try:
            engine.setProperty('rate', 150)
            engine.setProperty('volume', 0.9)
            engine.save_to_file(texto, caminho_completo)
            engine.runAndWait()
            if os.path.exists(caminho_completo):
                tamanho = os.path.getsize(caminho_completo)
                print(f"Audiobook gerado com sucesso usando pyttsx3.")
                print(f"Localização: {caminho_completo}")
                print(f"Tamanho: {tamanho} bytes")
                return
        except Exception as e:
            print(f"pyttsx3 falhou: {str(e)}")
            print("Tentando com gTTS...")
        tts = gTTS(text=texto, lang='pt', slow=False)
        tts.save(caminho_completo)
        if os.path.exists(caminho_completo):
            tamanho = os.path.getsize(caminho_completo)
            print(f"Audiobook gerado com sucesso usando gTTS.")
            print(f"Localização: {caminho_completo}")
            print(f"Tamanho: {tamanho} bytes")
        else:
            print(f"Erro: Arquivo não foi criado em {caminho_completo}")
    except Exception as e:
        print(f"Erro ao gerar audiobook: {str(e)}")

def main():
    pdf_path = input("Digite o caminho do arquivo PDF: ").strip()
    pdf_path = os.path.expanduser(pdf_path)
    if not os.path.exists(pdf_path):
        print(f"Arquivo não encontrado: {pdf_path}")
        return

    print("Extraindo texto...")
    texto = extrair_texto(pdf_path)

    print("Verificando imagens...")
    descricoes = extrair_imagens(pdf_path)

    texto_completo = texto + "\n\nDescrições de imagens:\n" + descricoes

    if not texto_completo.strip():
        print("Nenhum texto foi extraído do PDF.")
        return

    print(f"Texto extraído: {len(texto_completo)} caracteres")
    print("Gerando audiobook...")
    gerar_audiobook(texto_completo)

if __name__ == "__main__":
    main()
