# Kit: shorts animados de GTA 6 con Claude

Con este kit, Claude Code investiga un tema de GTA 6, verifica los datos en la web, escribe el guion, genera la voz, anima las escenas con imágenes oficiales, le pone música y te entrega un short vertical (1080x1920) de unos 30 a 40 segundos. Tú solo pegas un prompt.

En la carpeta `ejemplo/` tienes un short ya hecho con este kit para que veas el resultado antes de empezar.

---

## 1. Qué necesitas

| Qué | Para qué | Inversión |
|---|---|---|
| **Claude Code** con un plan de pago de Claude (Pro o Max) | Es quien hace todo el trabajo | Tu plan de Claude. Cada short gasta una parte de tu límite de uso |
| **Cuenta de ElevenLabs** | La voz del short | El plan gratis trae 10.000 caracteres al mes y cada short gasta unos 500, así que te alcanza para unos 15 a 20 shorts al mes |
| **Python 3.10 o más nuevo** | Corre las herramientas | Gratis |
| **ffmpeg** | Junta vídeo, voz y música | Gratis y se instala solo con el instalador del kit |
| Internet y unos 600 MB libres | Para el navegador que graba la animación | |

Ojo con ElevenLabs: el plan gratis **no permite uso comercial** y pide dar crédito a ElevenLabs. Si tu canal está monetizado o vas a vender el contenido, usa un plan de pago (el Starter es el más pequeño). Revisa sus condiciones actuales en elevenlabs.io/pricing.

---

## 2. Instalación en Mac

1. **Abre la Terminal:** pulsa Cmd y espacio, escribe `Terminal` y pulsa Enter.
2. **Comprueba Python:** escribe `python3 --version` y pulsa Enter.
   * Si sale `Python 3.10` o un número mayor, sigue.
   * Si no, descárgalo de https://www.python.org/downloads/ e instálalo. Al terminar, abre la carpeta Aplicaciones, entra en la carpeta de Python y haz doble clic en `Install Certificates.command`.
3. **Instala Claude Code** (si no lo tienes): pega esto en la Terminal y pulsa Enter.
   ```
   curl -fsSL https://claude.ai/install.sh | bash
   ```
   Después cierra la Terminal, ábrela otra vez y escribe `claude` una vez para iniciar sesión con tu cuenta de Claude. Sal con Ctrl y C dos veces.
4. **Descomprime el kit** (doble clic en el ZIP) y deja la carpeta `KIT-GTA6-shorts` en el Escritorio.
5. **Entra en la carpeta y corre el instalador** (tarda de 2 a 5 minutos la primera vez):
   ```
   cd ~/Desktop/KIT-GTA6-shorts
   python3 instalar.py
   ```
   Al final te pide la clave de ElevenLabs (mira la sección 4). Al pegarla no se ve nada: es normal, pulsa Enter.

## 3. Instalación en Windows

1. **Instala Python:** descárgalo de https://www.python.org/downloads/ y, en la primera pantalla del instalador, **marca la casilla "Add python.exe to PATH"** antes de darle a Install.
2. **Instala Git para Windows** (Claude Code lo necesita): https://git-scm.com/download/win y acepta las opciones por defecto.
3. **Abre PowerShell:** botón de Inicio, escribe `PowerShell` y ábrelo.
4. **Instala Claude Code** (si no lo tienes): pega esto y pulsa Enter.
   ```
   irm https://claude.ai/install.ps1 | iex
   ```
   Cierra PowerShell, ábrelo otra vez y escribe `claude` una vez para iniciar sesión. Sal con Ctrl y C dos veces.
5. **Descomprime el kit:** clic derecho en el ZIP, "Extraer todo", y deja la carpeta `KIT-GTA6-shorts` en el Escritorio. No lo uses desde dentro del ZIP sin extraer.
6. **Entra en la carpeta y corre el instalador** (tarda de 2 a 5 minutos la primera vez):
   ```
   cd $HOME\Desktop\KIT-GTA6-shorts
   py instalar.py
   ```
   Si tu Escritorio está dentro de OneDrive y no encuentra la carpeta, prueba con `cd $HOME\OneDrive\Desktop\KIT-GTA6-shorts` (o `Escritorio` en lugar de `Desktop`).
   Al final te pide la clave de ElevenLabs. Para pegarla usa clic derecho o Ctrl y V; no se ve nada al pegar y es normal. Pulsa Enter.

---

## 4. La clave de ElevenLabs

1. Entra en https://elevenlabs.io y crea tu cuenta.
2. Abre **Developers** (abajo a la izquierda) y luego **API Keys**. Crea una clave con permiso de **Text to Speech**, sin fecha de caducidad, y cópiala. Es privada: no la enseñes ni la pegues en ningún chat.
3. Ponla de una de estas tres formas (con una basta):
   * **La fácil:** el instalador te la pide al final. Si ya lo corriste sin ella, vuelve a correrlo.
   * **A mano:** en la carpeta del kit hay un archivo llamado `.env.ejemplo`. Haz una copia, llámala `.env` (con el punto delante y sin nada detrás) y cambia `pega_aqui_tu_clave` por tu clave. En Mac los archivos que empiezan por punto están ocultos: en Finder pulsa Cmd, Mayúsculas y punto para verlos. En Windows activa "Elementos ocultos" y "Extensiones de nombre de archivo" en el menú Vista, para que no se quede como `.env.txt`.
   * **Como variable de entorno** `ELEVENLABS_API_KEY`, si ya sabes hacerlo.

La clave se queda solo en tu ordenador. Nunca la pegues en el chat de Claude ni la compartas en un vídeo, y no subas el archivo `.env` a ningún sitio. El kit le prohíbe a Claude leer ese archivo.

---

## 5. Hacer tu primer short

1. En la Terminal (Mac) o PowerShell (Windows), entra en la carpeta del kit, como en el paso de instalación, y escribe:
   ```
   claude
   ```
2. Si te pregunta si confías en la carpeta, di que sí.
3. Abre el archivo `PROMPT.txt`, copia todo su texto y pégalo en Claude. Pulsa Enter.
4. Déjalo trabajar. Unos 10 minutos: investiga, enseña los datos con sus enlaces, escribe el guion, fabrica el vídeo y revisa unos fotogramas.
5. Si te pide permiso para algo (buscar en la web, crear una carpeta, correr una herramienta), elige la opción de "sí, y no volver a preguntar".
6. Tu short queda en `proyecto/salida/short.mp4`. Ábrelo con doble clic.

**Para otro tema**, cambia la primera línea del prompt, por ejemplo: *"Hazme un short vertical de GTA 6 sobre lo que se sabe de Vice City"*. Antes de empezar otro short, mueve la carpeta `proyecto/` a otro sitio o renómbrala, para que el nuevo nazca limpio.

Las imágenes que puede usar están en `material/`. Puedes añadir más capturas oficiales (mira la sección 7) y describirlas en `material/FUENTES.md` para que Claude sepa qué hay en cada una.

---

### Tres shorts paso a paso

Si prefieres ir revisando, usa `PROMPTS-POR-PASOS.txt`: el prompt 0 te enseña las reglas, el 1 investiga, el 2 escribe los guiones y el 3 fabrica los tres shorts y los deja en `resultados/`. Es el mismo flujo del vídeo.

## 6. Problemas frecuentes

| Qué ves | Qué hacer |
|---|---|
| `python3: command not found` o `py` no se reconoce | Python no está instalado o no está en el PATH. Reinstálalo (en Windows con la casilla "Add python.exe to PATH") y abre una Terminal nueva |
| `claude: command not found` | Cierra y abre la Terminal después de instalar Claude Code. Si sigue, repite el paso de instalación |
| `Falta la clave de ElevenLabs` | Sección 4. Comprueba que el archivo se llama exactamente `.env` y está en la carpeta del kit, no dentro de `herramientas/` |
| `ElevenLabs no acepta la clave (401)` | La clave está mal copiada o no tiene permiso de Text to Speech. Crea otra |
| `Te quedaste sin caracteres` | Gastaste los caracteres del mes. Espera al mes siguiente o sube de plan |
| `Aviso: tu cuenta no deja usar la voz...` | El kit cambia solo a una voz de reserva. Si quieres otra voz, copia su Voice ID de ElevenLabs y ponlo en el `.env` como `ELEVENLABS_VOICE_ID=...` |
| `CERTIFICATE_VERIFY_FAILED` (Mac) | Doble clic en `Install Certificates.command`, en la carpeta de Python dentro de Aplicaciones |
| Error con Chromium o `Executable doesn't exist` | Vuelve a correr el instalador con internet |
| `No encuentro ffmpeg` | Vuelve a correr el instalador con internet, o instala ffmpeg: Mac `brew install ffmpeg`, Windows `winget install Gyan.FFmpeg` |
| `No encuentro en la voz la frase` | No hagas nada: Claude corrige el guion y lo vuelve a montar sin pagar la voz otra vez |
| Se queda pensando más de 10 minutos | Pulsa Esc y escríbele "sigue donde lo dejaste" |
| El vídeo dice un dato raro | Pídele: "revisa que cada frase del texto esté en las fuentes y vuelve a montarlo" |

---

## 7. Aviso de uso de las imágenes

Las imágenes de `material/` son **capturas oficiales de Grand Theft Auto VI** que Rockstar Games ofrece en descarga gratuita en https://www.rockstargames.com/VI/media. GTA, Grand Theft Auto y sus imágenes son propiedad de Rockstar Games y Take-Two Interactive. Este kit no tiene relación con ellos.

Antes de publicar, lee y respeta sus términos de uso. Úsalas pocos segundos, siempre con comentario propio y con el crédito en pantalla (la animación pone "Imagen oficial: Rockstar Games" sola). No las vendas ni las hagas pasar por tuyas.

La música la genera el propio kit con código, así que no es de nadie. La voz es de ElevenLabs y sigue sus condiciones (sección 1).

---

## 8. Qué hay en la carpeta

| Carpeta o archivo | Qué es |
|---|---|
| `LEEME.md` | Esta guía |
| `PROMPT.txt` | El prompt para pegar en Claude |
| `CLAUDE.md` | Las reglas que Claude lee solo al arrancar en esta carpeta |
| `instalar.py` | El instalador (se corre una vez) |
| `.env.ejemplo` | La plantilla para tu clave de ElevenLabs |
| `herramientas/` | Voz, música, animación y montaje |
| `material/` | Las imágenes oficiales y `FUENTES.md` |
| `proyecto/` | Aquí nace tu short (`proyecto/salida/short.mp4`) |
| `ejemplo/` | Un short ya hecho y su guion, como muestra |
