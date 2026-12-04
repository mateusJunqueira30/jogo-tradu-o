# 🚀 Speak Right: fale em inglês e leve o foguete até a Lua!
import random
import sounddevice as sd
import scipy.io.wavfile as wav
import speech_recognition as sr

sample_rate = 44100
max_errors = 3
score = errors = 0
review = []  # palavras para estudar depois
stopped = False  # vira True se o microfone ou a internet falhar

# biblioteca de palavras em PORTUGUÊS
portuguese_words = {
    "facil": ["gato", "cachorro", "maçã", "leite", "sol"],
    "medio": ["casa", "escola", "amigo", "janela", "amarelo"],
    "dificil": ["tecnologia", "universidade", "informação", "pronúncia", "imaginação"],
}
# biblioteca de palavras em INGLÊS (mesma ordem; a barra separa outras respostas aceitas)
english_words = {
    "facil": ["cat", "dog", "apple", "milk", "sun/son"],
    "medio": ["house/home", "school", "friend", "window", "yellow"],
    "dificil": ["technology", "university", "information", "pronunciation", "imagination"],
}
duration_by_level = {"facil": 5, "medio": 4, "dificil": 3}  # segundos para falar

print(r"""
     /\        🚀 SPEAK RIGHT
    |EN|       Veja a palavra em português e fale em inglês.
   /|__|\      ✅ Acerto: +1 ponto   ❌ 3 erros: você perde
     **
""")
level = ""
while level not in portuguese_words:  # repete até o nível ser válido
    level = input("Escolha o nível (🟢 fácil / 🟡 médio / 🔴 difícil): ").strip().lower()
    level = level.replace("á", "a").replace("é", "e").replace("í", "i")

# junta as duas bibliotecas em pares (português, inglês) e sorteia a ordem
word_list = list(zip(portuguese_words[level], english_words[level]))
random.shuffle(word_list)
duration = duration_by_level[level]
recognizer = sr.Recognizer()

for word, english in word_list:
    print(f"\n{'·' * score}🚀{'·' * (len(word_list) - score)}🌕  {'❤️ ' * (max_errors - errors)}")
    print(f"🇧🇷 Palavra: {word.upper()}")
    input("Aperte ENTER para falar...")

    try:  # grava a voz e transforma em texto
        print(f"🎤 Fale agora em inglês! ({duration}s)")
        recording = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype="int16")
        sd.wait()
        wav.write("output.wav", sample_rate, recording)
        print("⏳ Analisando...")
        with sr.AudioFile("output.wav") as source:
            audio = recognizer.record(source)
        recognised = recognizer.recognize_google(audio, language="en-US")
    except sr.UnknownValueError:
        recognised = "(não entendi)"
    except sd.PortAudioError:
        print("🎤 Erro no microfone. Verifique se ele está conectado e liberado.")
        stopped = True
        break
    except (sr.RequestError, OSError) as e:
        print(f"🌐 Erro de internet ou do serviço: {e}")
        stopped = True
        break

    # compara o que foi falado com a biblioteca em inglês
    answers = english.split("/")
    recognised = recognised.lower().strip(".,!? ")
    print(f"👂 Você disse: {recognised}")
    spoken = recognised.removeprefix("the ").removeprefix("a ").removeprefix("an ")

    if recognised in answers or spoken in answers:
        score += 1
        print("✅ Correto! +1 ponto")
    else:
        errors += 1
        review.append(f"{word} = {answers[0]}")
        print(f"❌ O certo era: {answers[0]}. Erros: {errors}/{max_errors}")
    if errors >= max_errors:
        break

if errors >= max_errors:
    print("\n💀 GAME OVER! Você errou 3 vezes e perdeu.")
elif stopped:
    print("\n🛑 Partida interrompida.")
else:
    print("\n🏆 VOCÊ VENCEU! O foguete completou a missão!")
print(f"⭐ Pontos: {score}/{len(word_list)} ({score / len(word_list):.0%})")
if review:
    print("📖 Para estudar:", ", ".join(review))
