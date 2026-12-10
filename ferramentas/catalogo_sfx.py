"""Os 198 efeitos da Editing SFX organizados para o Editor v3 (Dynamic Word).

Cada arquivo ganha:
  papeis  → em que acontecimento a <Edicao> pode usar ELE SOZINHA (ela sorteia entre todos os do papel, sem repetir):
            chicote (troca de plano) · entra (palavra gigante) · impacto (palavra gigante forte) · brilho (raios)
            marca (item da lista marcado) · risco (item com ✕) · foto (fileira de fotos) · notificacao · botao · abre
            tecla (digitação) · dinheiro / tempo / acerto / ideia (palavra gigante que fala disso: R$, horas, pronto, ideia)
  tag     → o assunto, para o Claude escolher o efeito certo num momento especial da fala
            (./editor sons lista mostra todos por tag; ex.: riso numa piada, suspense antes de revelar, erro, festa…)
  tipo    → o volume padrão (normalização do sons.py)
Os que não têm papel ficam só como "momento": o Claude põe à mão, com <Som nome="…" em={…} />, quando a fala pede.
Arquivo novo que a pessoa puser na Editing SFX entra sozinho como momento (tipo e tag pelo nome).
"""

# papel automático → lista de arquivos (o mesmo arquivo pode estar em mais de um papel)
PAPEIS = {
    "chicote": [
        "swoosh 01.mp3", "swoosh 02.mp3", "swoosh 03.mp3", "swoosh 04.mp3", "swoosh 05.mp3", "swoosh 06.mp3",
        "Whoosh 2.mp3", "Short Whoosh.mp3", "Fast Whoosh Sound Effect.mp3", "fast-whoosh 2.mp3", "Swing A.wav",
        "Transition Short.mp3", "ES_Jump Swish - SFX Producer.mp3", "throwing.mp3",
        "Lens flare transition sound effect.mp3",
    ],
    "entra": [
        "Pop.mp3", "Pop sound effect.mp3", "Pop Bubble Sound Effect.mp3", "ES_Suction Pop 5 - SFX Producer.mp3",
        "bottle cork.mp3", "Game Menu Select Sound Effect.mp3", "Pop up Sound effect ( 256kbps cbr ).mp3",
    ],
    "impacto": [
        "Boom Big.wav", "Boom.wav", "Drop Disto Sub 1.wav", "Grand Hit A.wav", "Grand Hit B.wav.wav",
        "Hit 1.mp3", "Metal Slam.wav", "Struck Down.wav", "Universe Boom A.wav", "Universe Boom B.wav",
        "Evolve_Boom Brass D.wav", "Evolve_Boom Feedback E.wav", "Evolve_Boom Hint of Metal.wav", "Evolve_Boom Shot.wav",
        "Subsonic A.wav", "08 Subsonic B.wav.wav", "Heavy object Hit and body thud sound effect.mp3", "punch.mp3",
        "boom-geomorphism-cinematic-trailer-sound-effects-123876 - 2024-06-08T224805.658.mp3", "Evolve_Brassy Drop.wav",
        "Dark Drop.wav", "Low Quick.wav",
    ],
    "brilho": ["Ting.mp3", "Ding 2.mp3", "Ting Ding.mp3", "subscribe bell sound.mp3"],
    "marca": [
        "Click.mp3", "Mouse Click.wav", "Mouse Click Sound Effect.mp3", "mouse click 2.mp3",
        "Game Menu Select Sound Effect.mp3", "Ting.mp3", "Pop.mp3", "correct sfx.mp3",
    ],
    "risco": ["WRITING Sound Effect 2.mp3", "Wrong Answer.mp3"],
    "foto": [
        "camera shot flash 4.wav", "camera shot flash 2.wav", "camera-shutter-6305.mp3", "camera shutter 2.mp3",
        "camera-13695.mp3", "camera-shutter-sound-effect.wav", "-camera-shutter - 2024-06-08T223950.120.wav",
        "Shutter Click sound effect no copyright.mp3", "Shutter Click sound effect (no copyright ).mp3",
    ],
    "notificacao": ["Apple Notification.wav", "Iphone Receive.wav", "Message sound.mp3", "Discord_Join.mp3"],
    "botao": ["ES_Suction Pop 5 - SFX Producer.mp3", "Click.mp3", "Mouse Click.wav", "click subscribe.mp3"],
    "abre": ["Pop up Sound effect ( 256kbps cbr ).mp3", "Pop Bubble Sound Effect.mp3"],
    "tecla": ["keyboard press.mp3"],
    # palavra gigante que fala do assunto (no lugar do "entra")
    "dinheiro": ["Cash Register Sound.mp3", "Mario Coin Sound - Sound Effect (HD).mp3"],
    "tempo": ["cartoon clock.mp3", "Clock Tick.mp3", "Clock ticking fast.mp3", "Clock Ticking Sound Effect(MP3_160K).mp3"],
    "acerto": ["correct sfx.mp3"],
    "ideia": ["good-idea.mp3"],
}

# assunto de cada arquivo (para o Claude achar o efeito de um momento especial)
TAGS = {
    "whoosh": ["All type whoosh.mp3", "swipes.mp3", "arrow sounds.mp3", "Portal Hop.wav"],
    "pop": [],
    "impacto": ["Incoming Crash.wav", "Wine Glass Shatter.mp3"],
    "dinheiro": ["Cash Register Sound.mp3", "Mario Coin Sound - Sound Effect (HD).mp3"],
    "tempo": ["Clock Tick.mp3", "Clock ticking fast.mp3", "Clock Ticking Sound Effect(MP3_160K).mp3", "cartoon clock.mp3",
              "Fast Forward.wav", "Rewind.mp3", "Rewinding.wav", "projector-spinning-1444.wav"],
    "acerto": ["correct sfx.mp3", "Access Granted.wav", "good-idea.mp3"],
    "erro": ["Access Denied.wav", "Microsoft Windows XP Error.mp3", "windows xp error.mp3", "Wrong Answer.mp3",
             "Disconnected.wav", "Erased Data.wav"],
    "digital": ["Digital counting.mp3", "Display Digits 1.wav", "Display Digits 2.wav", "Display Digits 3.wav",
                "Display Digits 4.wav", "Processing.wav", "Data Loading.mp3", "Data Transfer.wav", "Download.wav",
                "Disc Read.wav", "Dial-up.wav", "Network Connect.wav", "Hacking Sound Effect .MP3 (MOST VIEWED VIDEO).mp3"],
    "glitch": ["Glitch.wav", "Glitch 2.wav", "Glitch 4.wav", "Glitch 5.wav", "Glitch 6.wav", "Glitch 7.wav", "Glitch 8.wav",
               "Glitch Best.mp3", "Glitch Sound Effect.mp3", "Termainal Glitch.wav", "Intermodulation.wav", "Line Break.wav",
               "RF Switcher.wav"],
    "liga-desliga": ["Restart Switch.wav", "windows xp start up.mp3", "windows xp shutdown.mp3",
                     "IPhone_Hang_Up_Facetime_Sound_Effect(256k).mp3", "Discord_Leave.mp3"],
    "suspense": ["suspense 01.mp3", "suspense 02.mp3", "suspense 03.mp3", "suspense 04.mp3", "suspense 05.mp3",
                 "suspense 06.mp3", "sudden suspense.mp3", "heart beat.mp3", "Beating.wav", "msystery.mp3",
                 "sneaky snitch.mp3", "Epic Choir Suspense.mp3", "Cinematic Sounds.mp3", "dun dun dunnn.mp3"],
    "subida": ["BUILD-UP.mp3", "Ascending sound effect.mp3", "ES_Riser Suction 5 - SFX Producer.mp3",
               "Evolve_Riser Robo Drums.wav", "Evolve Brassy Swell.wav", "Evolve_Brassy Swell.wav", "Drum Roll.wav"],
    "cinema": ["inception fog horn.mp3", "Heavenly Music.mp3", "Ending.mp3", "illuminati.mp3", "metal gear solid.mp3"],
    "papel": ["Paper Flip Sound Effect.mp3", "Paper Ripping.mp3", "Paper Slide.wav", "Paper Sound Effects.mp3",
              "crumpled paper sound fx.mp3", "WRITING Sound Effect 2.mp3"],
    "tecla": ["keyboard press.mp3", "Writing on keyboard Sound Effect.mp3", "Typewriter.mp3", "futuristic metal keyboard .wav"],
    "desenho": ["cartoon boing.mp3", "cartoon boing 02.mp3", "cartoon boing gaming.mp3", "cartoon spin.mp3",
                "Rubber Duck 2.mp3", "slap.mp3", "Mario Jump.mp3", "Animal Crossing Menu.mp3", "GEARS TURNING SOUND.mp3",
                # o TOONG é um som agudo de desenho (585 Hz), não um boom grave: fica fora do "impacto" automático
                "TOONG.mp3"],
    "festa": ["party horn.mp3", "Kids Cheering.mp3", "horns.mp3", "lit.mp3"],
    # memes e sons com VOZ falada (o efeito tem gente falando ou rindo): só quando o vídeo pede humor
    "meme": ["Vine Boom.mp3", "Goat Scream.mp3", "OH SHIT! Sound Effect.mp3", "FBI Open Up.mp3", "Anime wow.mp3",
             "Nani Sound.mp3", "ohhhh.mp3", "hmmm.mp3", "awww.mp3", "ayeeee.mp3", "yeay.mp3", "what... what the f.....mp3",
             "a few moments later.mp3", "laughing_meme_sound_effect(256k).mp3", "look at this dude laugh.mp3",
             "Weird Laush Sound Effect By Techno.mp3", "fart.mp3",
             "Nana patekar crying Meme Template - Trending Meme Templates Crying Scene.mp3",
             "Music Meme Template - Pankaj Tripathi Music -  Full HD.mp3", "piche dekho.mp3", "re naaaa long one.mp3",
             "Sehnai 1.mp3", "sehenai 2.mp3", "Shehnai 3.mp3", "Shehnai 4.mp3"],
}

# tipo (volume) quando o nome não diz direito
TIPO = {
    "foto": "obturador", "chicote": "whoosh", "entra": "pop", "impacto": "impacto", "brilho": "ting", "marca": "clique",
    "risco": "risco", "notificacao": "enviar", "botao": "clique", "abre": "pop", "tecla": "tecla",
}

# quanto tempo do efeito a <Edicao> deixa tocar em cada papel (corta a cauda com fade: sem eco "atrasado")
MAX = {"chicote": 0.75, "entra": 0.6, "impacto": 1.5, "brilho": 1.0, "marca": 0.7, "risco": 0.7, "foto": 0.6,
       "notificacao": 1.3, "botao": 0.5, "abre": 0.6, "tecla": 0.25, "dinheiro": 1.4, "tempo": 1.3, "acerto": 1.1, "ideia": 1.4}
