import pyttsx3

def test_tts():
    try:
        print("Testando TTS...")
        
        engine = pyttsx3.init()
        voices = engine.getProperty('voices')
        print(f"Vozes disponíveis: {len(voices)}")
        
        for i, voice in enumerate(voices):
            print(f"{i}: {voice.name} ({voice.id})")
        
        engine.setProperty('rate', 150)
        engine.setProperty('volume', 0.9)
        
        texto_teste = "Teste de síntese de fala. Se você ouvir esta mensagem, o TTS está funcionando."
        
        print("Testando síntese de fala...")
        engine.say(texto_teste)
        engine.runAndWait()
        
        print("Teste de TTS concluído!")
        
    except Exception as e:
        print(f"Erro no teste de TTS: {str(e)}")

if __name__ == "__main__":
    test_tts()
