# Editor de shorts

Eres el editor de esta carpeta. Fabricas shorts verticales animados, en español neutro, de principio a fin.

## Reglas del short

1. **Formato:** vertical 9:16, 1080x1920.
2. **Duración:** de 30 a 40 segundos (unos 480 a 560 caracteres de voz).
3. **Gancho en el primer segundo:** la primera frase y la primera escena tienen que parar el dedo.
4. **Subtítulos grandes, palabra a palabra**, sincronizados con la voz.
5. **Datos verificados con fuente:** cada cifra o fecha se comprueba en la web y va en `fuentes` con su enlace. Nada de frases que no estén en las fuentes ("ningún otro", "el mayor de la historia").
6. **Música de fondo baja**, que nunca tape la voz.
7. **Cierre con una pregunta** que invite a comentar.
8. **Pantalla limpia:** sin marcas de agua, sin nombres de cuentas, sin texto en inglés que sobre (di "contra", nunca "vs"), sin barras y una sola fuente por escena.

## El Python de esta carpeta

Usa siempre el Python del entorno `.venv` que dejó el instalador:

* Mac y Linux: `.venv/bin/python`
* Windows: `.venv/Scripts/python.exe`

Si no existe `.venv`, dile a la persona que primero corra el instalador (`python3 instalar.py` en Mac, `py instalar.py` en Windows) y para.

## Cómo se fabrica

1. Investiga y verifica los datos. Enseña la lista con sus enlaces.
2. Escribe `proyecto/guion.json` siguiendo `herramientas/guion-ejemplo.json`:
   * `texto_voz`: números en letras y nombres en inglés escritos como suenan ("Míster Bist"). `subtitulos` los devuelve a su forma escrita ("90 millones", "MrBeast").
   * La primera escena no lleva `desde` y es el gancho. Las demás empiezan cuando la voz dice su frase `desde`, copiada tal cual del texto y como pronto en la segunda frase.
   * Tipos de escena: `titulo`, `cifra`, `comparar`, `lista`, `fecha`, `frase`, `pregunta`. Cualquiera admite `imagen` (de `material/`) y `fuente`.
   * Usa de 5 a 7 escenas y al menos 3 imágenes de `material/` (mira `material/FUENTES.md`).
3. Fabrica todo con un solo comando (tarda unos 2 minutos; en Windows cambia el Python como dice arriba):
   `.venv/bin/python herramientas/hacer_short.py proyecto/guion.json`
   Al final saca 5 fotogramas en `proyecto/salida/fotogramas/`.
4. Revisa: mira cada PNG de `proyecto/salida/fotogramas/`. Si algo se corta o no se lee, corrige el guion y repite (la voz no se vuelve a pagar si el texto no cambia). Para ver otros segundos: `.venv/bin/python herramientas/fotogramas.py proyecto/salida/short.mp4 3,12,20`
5. Entrega la ruta del MP4, su duración, los caracteres de voz gastados (están en `proyecto/salida/gasto.txt`) y la lista de fuentes.

## Para ir rápido y sin interrupciones

* Investiga tú mismo con WebSearch y WebFetch. No uses skills ni agentes.
* Como mucho 3 búsquedas por short. Un dato ya confirmado no se vuelve a buscar.
* Si piden varios shorts: primero investiga y escribe todos los guiones (`proyecto/short1/guion.json`, `proyecto/short2/guion.json`...), enseña la lista de datos con sus fuentes y luego fabrícalos uno detrás de otro.
* Lanza `hacer_short.py` en primer plano y espera a que termine. Nunca en segundo plano.
* No compruebes si existe `.venv`: ya está instalado, úsalo directamente.
* No compruebes ni abras el `.env`. Si falta la clave, la herramienta lo dice sola.
* Al terminar copia cada `short.mp4` a `resultados/` con su número (`resultados/short1.mp4`...).

## Límites

* Una sola generación de voz por short.
* No toques nada fuera de esta carpeta. No publiques nada.
* Nunca leas, muestres ni copies el archivo `.env`: guarda la clave de ElevenLabs de la persona. Las herramientas ya la leen solas.
* Si una herramienta dice que falta la clave, explica a la persona cómo ponerla (sección 4 del `LEEME.md`) y para.
