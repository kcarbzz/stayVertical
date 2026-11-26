# Guion de la presentación conjunta · Stay Vertical

Guion completo para `Stay_Vertical_Presentacion_Conjunta.pptx` (57 diapositivas). Cada bloque es lo que se dice en voz alta con esa diapositiva en pantalla. Lo que va entre corchetes `[ ]` es una acción, no se lee.

- **Duración aproximada:** 50 minutos sin preguntas (introducción 3, Parte A 9, Parte B 12, demo 8, código 14, cierre 4).
- **Si hay que recortar:** las diapositivas 31, 34, 56 y 57 son de respaldo y anexo; se pueden saltar. En el código, basta con mostrar 37, 38, 42, 45, 47 y 50.
- **Para repartir entre el equipo:** los cortes naturales son al inicio de la Parte A (5), de la Parte B (14), de la demo (29), del código (35) y del cierre (52).

---

## Introducción

### 1 · Stay Vertical: buscar la Luna y Marte en la Tierra
*(≈ 40 s)*

Buenos días. Les presentamos Stay Vertical, nuestro proyecto para el reto de NASA Space Apps 2026. El reto pide encontrar lugares de la Tierra que se parezcan a los sitios donde se planean bases en la Luna y en Marte, para usarlos como análogos: lugares donde probar equipo, entrenar recorridos o ensayar operaciones antes de ir. Esta presentación sirve para las dos materias. Para Visión por Computadora, la idea central es que un mapa de relieve es una imagen. Para Inteligencia Artificial 2, mostramos cómo buscamos y ordenamos candidatos sin datos etiquetados, y una red neuronal que entiende preguntas sobre los resultados. La imagen de la derecha no es una foto: es el relieve del volcán Teide, en Canarias, dibujado a partir de alturas.

### 2 · Dos materias, un mismo proyecto
*(≈ 40 s)*

Así está organizada la exposición. En la Parte A, Visión por Computadora, explicamos el pipeline que compara terrenos paso a paso, como un sistema clásico de visión. En la Parte B, Inteligencia Artificial 2, vemos el mismo motor como un problema de recuperación de información y presentamos Vertikal Bot, el asistente con red neuronal: cómo funciona, cómo se entrenó y cómo lo evaluamos. Después hacemos la demostración en vivo de las dos partes, explicamos el código con capturas reales y cerramos con resultados, límites y conclusiones.

### 3 · Un DEM es una imagen de un canal: cada píxel es una altura
*(≈ 1 min)*

Todo parte de esta idea. Un modelo digital de elevación, o DEM, es una cuadrícula donde cada celda guarda la altura del terreno en metros. Eso es exactamente una imagen en escala de grises de un solo canal: en lugar de brillo, cada píxel tiene una altura. A la derecha ven un zoom de 6 por 6 píxeles con sus valores reales: 3055, 3050, 3043 metros, y así.

A la izquierda está nuestra consulta: un recorte del sitio lunar Malapert, de 38 por 38 píxeles a 80 metros por píxel, es decir, unos 3 kilómetros por lado. En el centro, una imagen de prueba de la Tierra: el Teide, de 169 por 174 píxeles, unos 14 kilómetros. El problema se vuelve: dado un recorte pequeño, encontrar dónde, dentro de muchas imágenes grandes, hay un recorte parecido. No tenemos etiquetas de cuál es el parecido correcto, así que no es clasificación: es emparejamiento.

### 4 · Tres sensores, tres resoluciones: hay que igualar la escala
*(≈ 1 min)*

Los datos vienen de tres instrumentos distintos. La Luna, del altímetro láser LOLA de la NASA, a 80 metros por píxel. Marte, de una mezcla de la cámara HRSC de la Agencia Espacial Europea con el altímetro MOLA, a 200 metros por píxel. La Tierra, del modelo Copernicus, a 30 o 90 metros.

Antes de comparar, remuestreamos la Tierra a la resolución del sitio: 80 metros cuando comparamos con la Luna y 200 con Marte. Si no lo hiciéramos, las diferencias que mediríamos serían del sensor y no del terreno. Con eso, la ventana de 3 kilómetros mide 38 píxeles con la Luna y 15 con Marte.

Además usamos una segunda imagen como máscara: el mapa de cobertura del suelo ESA WorldCover. Marca qué píxeles son bosque, cultivo, ciudad, agua, nieve o hielo, y esos no se comparan, porque no son roca desnuda. Trabajamos con 18 sitios de referencia: 8 del polo sur lunar y 10 de Marte.

---

## Parte A · Visión por Computadora

### 5 · El pipeline de visión, paso a paso
*(≈ 15 s)*

Empezamos con la parte de visión. Todas las figuras que vienen las generó el script de la demostración, con datos reales: Malapert como consulta contra 50 imágenes de prueba de la Tierra.

### 6 · El pipeline: seis pasos de visión clásica
*(≈ 1 min)*

Este es el mapa del pipeline, y el script imprime exactamente estos pasos con los mismos números. El paso 0 es la entrada. El 1 es el preproceso: rellenar huecos, remuestrear y suavizar. El 2 calcula descriptores por píxel: gradiente, laplaciano y textura. El 3 recorre la imagen con una ventana deslizante y resume cada ventana en 8 números.

Los pasos 4 y 5 son el emparejamiento en cascada, como en un detector clásico. El nivel 1 es barato: compara vectores de 8 números y puede aplicarse a millones de ventanas. El nivel 2 es caro: compara las imágenes píxel a píxel probando 4 giros, así que solo corre sobre los finalistas. El paso 6 combina todo en un puntaje y elimina repetidos.

Lo importante: no hay redes convolucionales ni entrenamiento. Todo son filtros, derivadas, estadísticas y correlación.

### 7 · Preproceso: rellenar huecos y suavizar
*(≈ 1 min)*

Primer paso. Este recorte de Marte tiene 356 píxeles sin dato en el borde, marcados en rojo: es el 1,1 % de la imagen. Las derivadas no se pueden calcular con huecos, porque un solo valor faltante contamina a todos sus vecinos.

En la figura del centro los rellenamos con la transformada de distancia: para cada píxel vacío, SciPy encuentra el píxel válido más cercano y copia su valor. Es un inpainting por vecino más cercano. Ojo: ese relleno solo se usa para poder derivar; al final esos píxeles se vuelven a marcar como vacíos y no cuentan en ninguna estadística.

A la derecha aplicamos un filtro gaussiano con sigma de 1 píxel. Lo hacemos porque las derivadas amplifican el ruido de alta frecuencia; suavizar antes es lo mismo que se hace antes de un detector de bordes.

### 8 · Descriptores: tres filtros sobre las alturas
*(≈ 1 min 15 s)*

Sobre la imagen suavizada aplicamos tres operadores. Los ven sobre el Teide.

La pendiente es la magnitud del gradiente, la misma operación de un detector de bordes. Calculamos las derivadas en x y en y, tomamos la norma y la pasamos a grados con arcotangente. En la imagen, lo claro es empinado: se ven las laderas del volcán y el borde de la caldera.

La curvatura es el laplaciano: la suma de las segundas derivadas. Mide si el terreno es cóncavo o convexo, así que resalta crestas, cráteres y valles. Fíjense en el cráter pequeño a la izquierda: aparece como un anillo brillante.

La rugosidad es una medida de textura: en cada ventana de 5 por 5 píxeles ajustamos el plano que mejor aproxima el terreno y medimos cuánto se aleja el terreno real de ese plano, en metros.

Las tres se calculan igual en la Luna, en Marte y en la Tierra, para que los números sean comparables.

### 9 · Ventana deslizante: 8 números por recorte
*(≈ 1 min)*

Ahora recorremos la imagen con una ventana de 38 por 38 píxeles, los mismos 3 kilómetros del sitio, avanzando de 19 en 19 píxeles: un solape del 50 %. El solape evita partir un rasgo justo en el borde. En el Teide salen 56 ventanas; en las 50 imágenes de prueba, 2579.

Cada ventana se resume en 8 números, a la derecha: media, desviación y percentil 90 de la pendiente; media y percentil 90 de la curvatura; y mediana, percentil 90 y desviación de la rugosidad. La ventana dorada, en la cima del volcán, tiene una pendiente media de 23 grados.

Esto es un pooling: resume la región, pero pierde dónde está cada cosa. Una cresta larga y varios montículos sueltos podrían dar los mismos 8 números. De eso se encarga el nivel 2.

### 10 · Nivel 1: vecino más cercano en 8 dimensiones
*(≈ 1 min)*

Cada ventana es ahora un punto en un espacio de 8 dimensiones, y el sitio lunar es otro punto. Buscamos los vecinos más cercanos.

Antes hay que normalizar, porque la pendiente está en grados y la curvatura en unidades mucho más pequeñas. Usamos una normalización robusta: restamos la mediana y dividimos entre el rango intercuartílico, que no se deja llevar por valores extremos como la media y la desviación. Además ponderamos: 1/9 cada rasgo de pendiente y de rugosidad, 1/6 cada uno de curvatura. La distancia es la suma ponderada de las diferencias al cuadrado.

A la izquierda ven el sitio, en dorado, casi idéntico a la ventana más cercana, en azul marino; la más lejana, en gris, no se parece en nada. A la derecha, el histograma de distancias: solo las 150 más cercanas, a la izquierda de la línea dorada, pasan al nivel 2. Calcular las 2579 distancias toma menos de un milisegundo.

### 11 · Nivel 2: template matching con NCC
*(≈ 1 min 15 s)*

El nivel 2 compara las imágenes directamente: es template matching.

Primero quitamos a cada ventana su plano de mejor ajuste, por mínimos cuadrados. Queda solo la ondulación del terreno: no importa si la ladera mira al norte o al sur. Suavizamos con gauss de 1 píxel. Eso es lo que ven en rojo y azul.

Después calculamos la correlación cruzada normalizada de media cero: el producto punto de las dos imágenes sin su media, dividido entre el producto de sus normas. Vale 1 si el dibujo coincide, 0 si no hay relación y −1 si es el opuesto. Como dividimos entre las normas, es insensible a la ganancia y al brillo; aquí eso significa a la escala y al nivel de altura.

El terreno no tiene orientación preferida, así que probamos los cuatro giros de 90 grados. Con el Kilimanjaro: sin girar da 0,78; a 90 grados, −0,19; a 180, 0,84; a 270, −0,14. Nos quedamos con 0,84 a 180 grados.

### 12 · Ranking: puntaje final y supresión de no máximos
*(≈ 1 min)*

El puntaje combina las dos etapas a partes iguales: la mitad es la diferencia física en los 8 rasgos y la otra mitad es la diferencia de forma, uno menos la correlación, entre dos. Menor es mejor.

Después aplicamos supresión de no máximos: si dos ventanas de la misma imagen se solapan, son el mismo paisaje, y dejamos solo la mejor. En la demo, los 150 finalistas se reducen a 67 zonas distintas.

Arriba ven a Malapert y a los cinco primeros, ya girados a la orientación que mejor coincide: Kilimanjaro con puntaje 0,079, Yellowstone, dos zonas de Mauna Loa y Fuji. Mauna Loa aparece dos veces porque son ventanas que no se solapan: son dos lugares distintos del mismo volcán.

### 13 · Control: la plantilla girada se reencuentra
*(≈ 1 min)*

¿Cómo sabemos que el template matching funciona? Con una prueba de control, donde conocemos la respuesta. Recortamos una ventana del Teide, la giramos 90 grados, le sumamos una inclinación y le subimos 1500 metros. Luego buscamos esa consulta en todas las posiciones de la imagen, cada 2 píxeles.

A la derecha está el mapa de correlación de cada posición. El máximo, r igual a 1,000, cae exactamente en la posición original y con el giro correcto de 90 grados. Fueron 4554 posiciones en unos 2 segundos.

La inclinación y los 1500 metros no cambian nada, porque el algoritmo quita el plano y la media antes de correlacionar. Esta prueba también la vamos a correr en vivo.

---

## Parte B · Inteligencia Artificial 2

### 14 · Búsqueda, aprendizaje y decisión
*(≈ 15 s)*

Pasamos a la parte de Inteligencia Artificial. Aquí vemos el mismo proyecto con otros ojos: como un sistema que busca, aprende y toma decisiones.

### 15 · Qué técnica de IA usa cada parte
*(≈ 1 min)*

El proyecto tiene dos problemas de IA muy distintos. El motor de similitud no tiene etiquetas: nadie sabe cuál es el gemelo correcto de un sitio lunar. Ahí la IA se diseña y se audita: definimos una representación de 8 rasgos y una métrica, recuperamos por vecino más cercano, reordenamos con la correlación de forma, que es un re-ranking, y combinamos los dos criterios en una decisión multicriterio.

Vertikal Bot es lo contrario: aprendizaje supervisado, con frases etiquetadas por el equipo. Es una red neuronal pequeña con un conjunto de tres modelos, y alrededor tiene umbrales, reglas y guardas: un sistema híbrido que sabe abstenerse. Empezamos por el bot.

### 16 · El pipeline: de una pregunta a una respuesta
*(≈ 1 min)*

Vertikal Bot es el asistente de la página: el usuario le escribe, por ejemplo, «¿qué significa la pendiente?», y responde. Este es su pipeline.

Paso 1: normalizar el texto. Paso 2: convertirlo en un vector de 1024 números con n-gramas y hashing. Paso 3: una capa oculta de 48 neuronas ReLU, en cada una de tres redes. Paso 4: un softmax sobre 21 intenciones y el promedio de las tres redes. Paso 5: decidir con umbrales, reglas y guardas. Paso 6: responder con una plantilla que llena cifras reales de la página.

La red solo clasifica la intención; no genera texto ni inventa números. Se entrenó en Python con numpy, sin frameworks, y la inferencia corre en JavaScript dentro del navegador. Una prueba automática exige que Python y JavaScript den las mismas probabilidades, con tolerancia de 2 milésimas.

### 17 · Del texto a un vector: n-gramas con hashing
*(≈ 1 min 15 s)*

Primero normalizamos: minúsculas, sin acentos, los números se vuelven 0 y quitamos los signos. «¿Qué significa la pendiente?» queda como «que significa la pendiente».

Luego partimos el texto en trozos de 2, 3 y 4 letras, los n-gramas, más las palabras completas con el prefijo «w:». A la izquierda ven ejemplos: «qu» va a la casilla 651, «w:significa» a la 161. Cada trozo pasa por la función hash FNV-1a, y el resultado módulo 1024 dice en qué casilla sumar uno.

Esto es el truco del hashing: no necesitamos diccionario, cualquier texto cabe en 1024 casillas. Y como trabajamos con trozos de letras, una palabra con una errata comparte casi todos sus n-gramas con la palabra correcta, así que la red la reconoce igual.

Al final dividimos el vector entre su norma, para que frases largas y cortas queden en la misma escala. El vector es muy disperso: solo 75 de las 1024 casillas son distintas de cero.

### 18 · Capa oculta: 48 neuronas ReLU, tres veces
*(≈ 1 min)*

El vector de entrada se multiplica por una matriz de pesos de 1024 por 48 y se suma un sesgo. La ReLU deja en cero todo lo negativo: en la figura, lo blanco son neuronas apagadas.

Cada fila es una red distinta. Entrenamos tres redes iguales con semillas distintas, 7, 11 y 13, así que empiezan en puntos diferentes y aprenden representaciones diferentes. Por eso cada una enciende un patrón distinto para la misma frase; aquí se activan entre 30 y 33 de 48 neuronas.

La frase de ejemplo es «¿qué tan inclinado es el sitio?», un caso que la red no tiene claro. En la siguiente diapositiva vemos qué dice cada red.

### 19 · Softmax y conjunto: tres redes votan
*(≈ 1 min 15 s)*

Cada red pasa su capa oculta por una segunda matriz y un softmax, que convierte los puntajes en 21 probabilidades que suman 1.

Aquí se ve por qué usamos un conjunto. Para la misma frase, la red 2, el cuadrado, está casi segura de que la pregunta es sobre la pendiente: 0,94. La red 1, el círculo, cree que es sobre los límites del método, con 0,48. La red 3, el triángulo, duda entre pendiente, 0,52, y sitios, 0,34. Ninguna sola es confiable.

Promediamos las probabilidades de las tres: la barra dorada dice pendiente con 0,54. Promediar baja la varianza que deja el azar de la inicialización. Y como 0,54 está entre los dos umbrales, las líneas punteadas, el bot no responde a ciegas: pide aclarar.

### 20 · Decisión: responder, pedir aclarar o abstenerse
*(≈ 1 min 30 s)*

La misma red produce tres conductas según su confianza. Con 0,6 o más, zona verde, responde. Entre 0,4 y 0,6, zona amarilla, pide aclarar ofreciendo las dos mejores opciones, salvo que las reglas de palabras clave coincidan con una de ellas: con «¿es buen lugar para vivir?», la red duda con 0,52, pero la regla de viabilidad coincide y desempata. Debajo de 0,4, zona roja, usa reglas o dice que no sabe.

Dos casos que mostramos con honestidad. Primero, un error real: «¿qué tan empinado es el terreno?» debería ser pendiente, pero la red dice rugosidad con 0,83 de confianza. Segundo, letras al azar: la red responde «gracias» con 0,84. Las redes neuronales se sobreconfían con entradas que nunca vieron: la red no sabe que no sabe. Por eso hay una guarda: si menos de un tercio de las palabras aparecieron en el entrenamiento, la red ni siquiera se usa.

### 21 · Un sistema híbrido: red, reglas y guardas
*(≈ 1 min)*

Resumiendo, la red no trabaja sola. Los umbrales de confianza deciden cuándo responder. Las guardas evitan usar la red cuando no es fiable, y ciertas palabras clave inequívocas mandan sobre ella; por ejemplo, si la pregunta dice «límites», gana esa intención aunque la red diga otra cosa genérica.

La seguridad es determinista: una regla, no la red, detecta llamados a la violencia o al odio contra grupos de personas y se niega a ayudar. No queremos que eso dependa de un clasificador que puede fallar, y está cubierto por pruebas automáticas, incluida una que verifica que no haya falsos positivos.

Y las respuestas están ancladas: salen de plantillas con cifras de los datos mostrados. El bot no genera texto libre, así que no puede inventar un número.

### 22 · Datos: 1358 frases, multiplicadas por 6
*(≈ 1 min)*

¿Con qué se entrenó? El equipo escribió 1358 frases en español e inglés, cada una etiquetada con su intención. Son pocas, así que usamos aumento de datos: cada frase genera 5 variantes, y llegamos a 8148 frases de entrenamiento.

Las variantes simulan cómo escribe la gente: se borra una letra, se intercambian dos letras vecinas o se duplica una; se agregan muletillas al inicio como «oye», «bot» o «por favor», y signos de pregunta. A la izquierda ven las variantes reales que genera el código para «qué significa la pendiente», como «bot qué sigifica la pendiente».

También cuidamos la disciplina de evaluación: las configuraciones se compararon solo con conjuntos de desarrollo, y los conjuntos ciegos se midieron una sola vez, con el modelo final. Así el resultado no está inflado por haber ajustado contra la prueba.

### 23 · Una MLP entrenada a mano con numpy
*(≈ 45 s)*

La red es un perceptrón multicapa, y no usamos ningún framework: el paso hacia adelante, los gradientes y el optimizador están escritos con numpy. La pérdida es entropía cruzada.

El optimizador es Adam, con tasa de aprendizaje 0,01, en 80 épocas con lotes de 64 frases. Para combatir el sobreajuste usamos dropout de 0,2 en la capa oculta y regularización L2 de 1 por 10 a la menos 4. Entrenamos 3 redes con semillas fijas, sin escoger las mejores, y las promediamos. Al exportar, los pesos se cuantizan a enteros de 8 bits: el modelo pesa unos 500 KB y se descarga con la página.

### 24 · Pérdida y exactitud por época: hay sobreajuste
*(≈ 1 min)*

Para ver cómo aprende, reentrenamos una sola red con el mismo código y registramos la pérdida y la exactitud en cada época. Se puede repetir en vivo en unos 10 segundos.

En entrenamiento, en negro, la exactitud llega a 99,8 % y la pérdida casi a cero. En prueba, en dorado, con 160 frases que no vio, la mejor exactitud es 91,2 % en la época 5 y termina en 87,5 %, mientras su pérdida sube. Eso es sobreajuste: la red empieza a memorizar las frases de entrenamiento en lugar de generalizar.

La mejora directa sería la parada temprana: quedarnos con la red de la época 5 a 10. Lo dejamos como trabajo futuro y lo reportamos tal como está.

### 25 · 160 frases que la red nunca vio: 77,5 %
*(≈ 1 min 15 s)*

La evaluación seria es con el conjunto ciego 2: 160 frases, 10 por cada una de 16 intenciones, escritas antes y medidas una sola vez.

La red sola acierta 124, el 77,5 %. El bot completo responde bien en 117, el 73,1 %, y en otras 8 pide aclarar con el tema correcto entre las opciones. Se equivoca o no entiende en 35, el 21,9 %.

¿Por qué el bot completo queda por debajo de la red sola? Porque los umbrales prefieren abstenerse a responder mal: algunas frases que la red acertaba con poca confianza, el bot las convierte en «¿quisiste decir…?».

En la matriz de confusión, la diagonal son los aciertos. La intención más débil es «otro», las preguntas fuera de tema, con 4 de 10. A la derecha de la línea punteada están intenciones que no estaban en este conjunto, como clima o viabilidad.

### 26 · Abstenerse cuesta cobertura y gana precisión
*(≈ 1 min)*

A la izquierda, la exactitud por intención. Fuentes y rugosidad aciertan las 10; «otro» y «límites» son las más débiles, con 40 y 60 %. Con 10 frases por intención cada frase vale 10 puntos, así que hay que leerla con cuidado.

A la derecha está la idea clave de decidir con un umbral. Si el bot respondiera siempre, acertaría el 78 %. Con el umbral de 0,6 responde el 78 % de las veces, pero acierta el 90 % de lo que responde. Con 0,8 acertaría el 94 %, pero solo respondería el 64 %. Es el compromiso entre cobertura y precisión, y el umbral es una decisión de diseño: preferimos que el bot diga «no estoy seguro» a que dé una respuesta equivocada con seguridad.

### 27 · Recuperar barato, reordenar caro
*(≈ 1 min 15 s)*

Volvemos al motor de similitud, ahora visto como sistema de recuperación. Sigue el mismo patrón que los buscadores y los sistemas de recomendación: un recuperador rápido y un reordenador preciso. La etapa 1 calcula la distancia en 8 rasgos contra todos los candidatos y deja pasar a los mejores, aquí 150. La etapa 2 calcula la correlación de forma, que es cara, solo para esos finalistas.

A la izquierda, Malapert en la demo. El eje horizontal es el puesto de cada finalista por distancia; el vertical, su correlación de forma. El reordenador cambia mucho el orden: el ganador final, Kilimanjaro, era el número 33 por distancia, y el tercero, Mauna Loa, era el 124.

A la derecha, la sensibilidad. Si cambiamos el peso del término físico en el puntaje, el primer lugar cambia en la mayoría de los 8 sitios lunares: con 0,3 o 0,7 cambia en 5 de 8, y en los extremos casi en todos.

### 28 · Combinar criterios: el puntaje y su incertidumbre
*(≈ 1 min)*

El puntaje combina los dos criterios con peso 0,5 cada uno: la diferencia física y la diferencia de forma. Ese 0,5 es una decisión de diseño, no un valor aprendido, y como acabamos de ver, el ganador es sensible a él.

Además, entre el primero y el segundo la diferencia suele ser mínima: la brecha mediana es 0,008, y en 6 de 8 sitios es menor a 0,01.

Por eso la web no presume un único ganador: muestra una lista corta con los candidatos a 0,01 o menos del mejor y los presenta como equivalentes. Es una forma honesta de comunicar incertidumbre cuando no existe una respuesta de referencia: el sistema ordena candidatos, pero no demuestra que haya un único gemelo.

---

## Demostración en vivo

### 29 · Las dos partes, corriendo en vivo
*(≈ 15 s)*

Ahora lo vamos a correr en vivo. Primero el pipeline de visión, en la terminal y en la web; después el bot y su evaluación.

### 30 · Visión: el pipeline en la terminal y en la web
*(≈ 3 min, con la demo)*

[Abrir una terminal en la raíz del repositorio.]

Primer comando: el pipeline completo, Malapert contra las 50 imágenes de prueba.

```bash
python presentacion/demo_pipeline.py
```

[Mientras corre, señalar cada PASO en la salida.] Fíjense que imprime los pasos 0 a 6 con sus tiempos: 2579 ventanas en menos de un segundo, el nivel 1 en una fracción de milisegundo, los cuatro giros del Kilimanjaro con 0,84 a 180 grados y la tabla final. Todo tarda unos 2 segundos, y las figuras que vimos quedan guardadas en `presentacion/salida`.

Segundo comando: la prueba de control.

```bash
python presentacion/demo_pipeline.py --control
```

[Señalar la última línea.] El máximo da r igual a 1,000 en la fila 62, columna 48, con giro de 90 grados: «ENCONTRADA».

Si hay tiempo, otro sitio con las figuras en pantalla:

```bash
python presentacion/demo_pipeline.py --sitio haworth --mostrar
```

[Luego abrir stay-vertical.wiki.] En la web: elegimos Luna, el sitio Haworth en el mapa polar, cambiamos a «Barrido automático» para ver los candidatos que encontró el algoritmo sin lista previa, abrimos «Ver relieve» de uno y la ficha de analogía.

### 31 · Salida real: el pipeline de visión
*(solo si falla la demo · ≈ 30 s)*

Por si la demo no corre, esta es la salida real del script. Lo importante: todo el pipeline tarda 2,3 segundos; las 2579 ventanas se describen en 0,64 segundos; las 150 correlaciones con 4 giros cada una, en 0,06 segundos; y el giro de 180 grados mejora la correlación del Kilimanjaro de 0,78 a 0,84.

### 32 · En la web: lo que el algoritmo realmente compara
*(≈ 45 s)*

Esto es lo que ven al abrir «Ver relieve» en la web: el sitio lunar Haworth frente a su mejor candidato, en la Antártida. La fila de arriba es la altura real de cada uno. La fila de abajo es lo que compara el algoritmo: el relieve sin su inclinación general, exactamente la imagen que entra a la correlación en el paso 5. Por eso dos cuadros pueden parecerse aunque sus laderas miren a lados distintos. El candidato está girado 90 grados, la orientación que mejor coincide, con correlación 0,89.

### 33 · IA 2: el bot en la terminal y en la web
*(≈ 3 min, con la demo)*

[En la terminal.] Ahora el bot, con el modelo real que usa la web.

```bash
python presentacion/ia2/demo_ia.py bot
```

[Recorrer la salida de la frase 2.] Para cada frase ven los cinco pasos: el texto normalizado, los n-gramas con su hash y su casilla, cuántas neuronas se activan en cada una de las 3 redes, el promedio y la decisión. En el paso 5 hay dos líneas: la decisión usando solo los umbrales y la del bot completo de la web, que se ejecuta con Node. En la frase 3, «¿es buen lugar para vivir?», difieren: con solo umbrales pediría aclarar, pero en el bot completo la regla de viabilidad desempata.

Ahora una frase que proponga alguien del público.

```bash
python presentacion/ia2/demo_ia.py bot "frase del público"
```

[Escribir la frase entre comillas y comentar si responde, pide aclarar o dice que no sabe.]

La evaluación sobre las 160 frases ciegas, en menos de un segundo:

```bash
python presentacion/ia2/demo_ia.py evaluar
```

Si hay tiempo, `curvas` reentrena una red en unos 10 segundos y `motor` muestra la sensibilidad al peso en unos 12.

[En la web.] Abrimos Vertikal Bot y le hacemos las mismas preguntas: «¿qué significa la pendiente?» responde directo; «¿qué tan inclinado es el sitio?» pide aclarar; letras al azar dice que no entiende. Por último elegimos Haworth y preguntamos «mejores match con Haworth».

### 34 · Salida real: el bot y la evaluación
*(solo si falla la demo · ≈ 30 s)*

Por si la demo falla, esta es la salida real. A la izquierda, el bot con «¿qué tan inclinado es el sitio?»: las tres redes no se ponen de acuerdo, el promedio da 0,54 y la decisión es pedir aclarar entre pendiente y límites, igual en Python que en la web. A la derecha, la evaluación: 124 de 160 con la red sola, 117 con el bot completo, y la tabla de cuánto responde y cuánto acierta con cada umbral.

---

## Explicación del código

### 35 · El código, parte por parte
*(≈ 15 s)*

Ahora el código. Son capturas del código real del repositorio con sus números de línea; las líneas resaltadas son las que explicamos. Primero visión y después IA.

### 36 · Dónde vive cada paso del pipeline
*(≈ 30 s)*

Todo el motor de visión está en la carpeta `stayvertical`. `features.py` tiene el preproceso, los descriptores y la ventana deslizante; `search.py`, la normalización; `barrido.py`, el template matching, el puntaje y la supresión de no máximos. La demo de hoy, `demo_pipeline.py`, llama a estas mismas funciones. Solo usamos NumPy y SciPy: `ndimage` para los filtros, `linalg` para el plano y `cKDTree` para vecinos.

### 37 · _rellenar: huecos con la transformada de distancia
*(≈ 45 s)*

En la línea 25 hacemos una máscara de píxeles válidos con `np.isfinite`. En las líneas 30 y 31, `distance_transform_edt` calcula para cada píxel inválido la distancia al válido más cercano, y con `return_indices` nos devuelve además las coordenadas de ese vecino. En la línea 32, indexar la imagen con esos índices copia el valor del vecino a cada hueco. Es un inpainting de vecino más cercano en una sola operación vectorizada, sin bucles. La función devuelve también la máscara, para volver a marcar los huecos al final.

### 38 · mapas_pixel: gradiente, laplaciano y textura
*(≈ 1 min)*

Línea 41: el filtro gaussiano con sigma 1. Línea 42: `np.gradient`, con el tamaño del píxel en metros, devuelve las derivadas en y y en x. Línea 43: la norma del gradiente con `hypot` y su arcotangente en grados: la pendiente. Líneas 45 a 47: derivamos otra vez cada componente y sumamos: el laplaciano, la curvatura.

Líneas 50 a 60: la rugosidad. En vez de ajustar un plano en cada ventana con un bucle, usamos filtros: `uniform_filter` da las medias locales, `correlate` con los núcleos de x y de y da las covarianzas, y el residuo, línea 59, es la varianza que el plano no explica. Todo es convolución, por eso es rápido.

### 39 · tabla_cuadros y vector_8: recorrer y resumir
*(≈ 45 s)*

Líneas 109 y 110: el tamaño de la ventana en píxeles sale de los kilómetros y de la resolución, y el paso es la mitad, el 50 % de solape. Líneas 113 a 115: el doble bucle es la ventana deslizante; cada vuelta toma un recorte de los tres mapas. Línea 120: si menos del 85 % de los píxeles son útiles, por huecos o por la máscara de cobertura, la ventana se descarta. Línea 123: `vector_8`, a la derecha, hace el pooling: media, desviación y percentiles. Los mapas por píxel se calculan una sola vez para toda la imagen, no por ventana.

### 40 · Normalizador y distancias: comparar descriptores
*(≈ 45 s)*

Líneas 14 a 16: la mediana y el rango intercuartílico de todas las ventanas terrestres, por columna. Línea 23: normalizamos restando la mediana, dividiendo entre el IQR y multiplicando por la raíz del peso. Con la raíz del peso dentro, la distancia euclidiana al cuadrado ya es la suma ponderada que definimos. Línea 136 de `barrido.py`: una sola operación vectorizada calcula la distancia del sitio a millones de ventanas, sin bucles.

### 41 · _sin_plano y _suavizar: preparar la plantilla
*(≈ 45 s)*

Líneas 80 a 82: armamos la matriz de diseño con x, y y una columna de unos, solo con los píxeles válidos, y `np.linalg.lstsq` encuentra el plano z = ax + by + c por mínimos cuadrados. Línea 83: restamos el plano y queda la forma sin la inclinación.

Líneas 91 a 93: un gaussiano que ignora los huecos. Filtramos la imagen con ceros en los huecos y dividimos entre el filtro de la máscara. Es una convolución normalizada: los huecos no oscurecen a sus vecinos.

### 42 · correlacion_forma: NCC con cuatro giros
*(≈ 1 min)*

Línea 104: quitamos el plano a las dos ventanas; si una tiene demasiados huecos, no se compara. Línea 107: suavizamos. Línea 110: `np.rot90` gira la ventana del candidato 0, 90, 180 y 270 grados. Línea 114: restamos la media de cada imagen, solo en los píxeles válidos en ambas. Línea 115: el denominador es el producto de las normas. Línea 118: el producto punto entre las normas es la correlación de Pearson, que es la NCC de media cero. Nos quedamos con el mayor valor y su giro. Las pruebas de `tests/test_barrido.py` verifican que un relieve girado e inclinado correlaciona 1 consigo mismo.

### 43 · puntuar_sitio: la cascada en 12 líneas
*(≈ 45 s)*

Aquí está la cascada completa. Línea 164: el nivel 1 calcula la distancia del sitio a todas las ventanas. Línea 165: las ordena. Línea 167: solo los primeros candidatos, 500 en el catálogo, pasan al nivel 2. Línea 168: la correlación de forma con giros. Línea 174: el puntaje final, mitad físico y mitad forma; menor es mejor. Después, la función `regiones` del mismo archivo hace la supresión de no máximos: de las ventanas a menos de unos 6 km entre sí deja solo la mejor.

### 44 · Dónde vive cada parte
*(≈ 30 s)*

Ahora el código de IA. El entrenamiento está en `entrenamiento/entrenar.py`, en Python. La inferencia del bot en la web está en `docs/bot_nn.js` y la decisión con reglas y umbrales en `docs/asistente.js`. La evaluación de extremo a extremo está en `tests/evaluar_ciego2.js`. Solo numpy para entrenar y JavaScript puro para responder: sin frameworks ni servicios externos.

### 45 · fnv y caracteristicas: n-gramas con hashing
*(≈ 45 s)*

Líneas 53 y 54: FNV-1a, un hash muy simple. Por cada byte del texto hacemos XOR y multiplicamos por un número primo, recortando a 32 bits. Líneas 63 a 65: los n-gramas de 2, 3 y 4 letras; cada uno se hashea y el módulo 1024 da la casilla donde se suma uno. Líneas 68 y 69: lo mismo con las palabras completas, con el prefijo «w:» para que no choquen con los n-gramas. Líneas 75 y 76: dividimos entre la norma L2 y devolvemos un diccionario disperso. El mismo cálculo existe en `bot_nn.js`, y una prueba verifica que den lo mismo.

### 46 · variantes: aumento de datos con erratas
*(≈ 30 s)*

Por cada frase se generan 5 variantes. Con probabilidad 0,3 se borra una letra al azar, línea 97; con 0,25 se intercambian dos letras vecinas, línea 99; con 0,15 se duplica una letra, línea 101. Además, con probabilidad 0,4 se antepone una muletilla, línea 103, y con 0,3 se agrega un signo de pregunta, línea 105. Le enseña a la red que esas perturbaciones no cambian la intención.

### 47 · entrenar: hacia adelante, gradiente y Adam
*(≈ 1 min 15 s)*

Línea 137: la capa oculta, producto matricial más sesgo y ReLU con `np.maximum`. Línea 138: la máscara de dropout; apaga el 20 % de las neuronas y escala el resto para mantener la media. Línea 140: el softmax de la salida.

Línea 141: el gradiente de la entropía cruzada con softmax es simplemente la probabilidad menos la etiqueta one-hot; por eso restamos 1 en la clase correcta. Líneas 142 a 144: la retropropagación a mano. El gradiente baja por la máscara de dropout y por la derivada de la ReLU, que es «h mayor que cero», y se suma el término L2.

Líneas 147 y 148: Adam. Llevamos promedios móviles del gradiente, m, y de su cuadrado, v, con corrección de sesgo, y cada peso se mueve proporcional a m entre la raíz de v.

### 48 · predecir_ens y cuantizar
*(≈ 30 s)*

Línea 153: el conjunto: se promedian las probabilidades de las 3 redes. Línea 157: la predicción de una red es todo el paso hacia adelante en una línea, sin dropout. Líneas 161 y 162: la cuantización. La escala es el valor absoluto máximo entre 127, y cada peso se redondea a un entero de 8 bits; el modelo ocupa cuatro veces menos que en float32. Y lo evaluamos ya cuantizado: las cifras de exactitud son las del modelo que usa la web.

### 49 · clasificar: la misma red, en JavaScript
*(≈ 45 s)*

La web no llama a ningún servidor: la red corre en el navegador. Líneas 41 y 42: la capa oculta, aprovechando que la entrada es dispersa; solo se recorren las casillas no nulas, unas 80 de 1024. Línea 44: la ReLU y la capa de salida, saltando las neuronas que quedaron en cero. Línea 45: softmax restando el máximo, por estabilidad numérica. Línea 46: el promedio de las 3 redes. Línea 48: devuelve las intenciones ordenadas por probabilidad.

### 50 · entender0: red, reglas y umbrales
*(≈ 1 min)*

Esta función es el sistema híbrido. Antes de la red se buscan nombres de lugares y palabras clave inequívocas. Línea 510: la guarda; si menos del 34 % de las palabras son conocidas, la red no se usa. Línea 511: sin red, deciden las reglas o el bot dice que no sabe. Línea 515: con confianza de 0,6 o más, responde la red. Líneas 516 a 518: entre 0,4 y 0,6, si las reglas coinciden con una de las dos mejores opciones, gana esa; si no, pide aclarar. Línea 520: con confianza baja, reglas o nada.

### 51 · evaluar_ciego2.js: medir el bot completo
*(≈ 45 s)*

La evaluación de extremo a extremo. Línea 12: por cada una de las 160 frases ciegas pedimos la decisión del bot completo y, aparte, la predicción de la red sola. Línea 13: contamos si la red sola acierta: 124. Línea 14: si el bot completo responde con la intención correcta: 117. Línea 15: si pide aclarar y la correcta está entre las opciones: 8. Todo lo demás es error: 35. Es importante medir el sistema completo y no solo el modelo, porque las reglas y los umbrales cambian el resultado.

---

## Resultados y cierre

### 52 · 13 de 18 sitios tienen un análogo dentro de rango
*(≈ 1 min 15 s)*

Estos son los resultados del barrido completo, no de la demo: 11 franjas de la Tierra, unos 2,4 millones de ventanas con la Luna y 2,2 millones con Marte. Para 13 de los 18 sitios, el mejor candidato está dentro del rango de lo barrido, y la correlación media del mejor candidato es 0,82.

«Fuera de rango» significa que el cuadro más parecido queda más lejos que el percentil 99 de las distancias entre cuadros terrestres vecinos: el algoritmo encontró algo, pero está extrapolando. Pasa con los sitios más empinados, como Gale, con 30 grados frente a 22,8 del mejor candidato, o Haworth.

Malapert con Islandia y Oxia con la Puna y el Altiplano son los casos más limpios: pendientes casi iguales y correlación de 0,94 y 0,92. Shoemaker es el caso contrario: los 8 rasgos coinciden, pero la forma no, con correlación de 0,42.

### 53 · Auditar el parecido: ¿lo que obtuvimos es sólido?
*(≈ 1 min)*

Sin etiquetas no podemos medir la exactitud del motor, pero sí auditarlo. Es reproducible: los rasgos y las distancias de Marte se recalcularon desde cero y coinciden hasta 10 a la menos 15. Los pesos son robustos: con pesos iguales o sin curvatura se mantienen entre 41 y 48 de los 50 mejores. Pero el ganador es inestable: cambia con el peso del puntaje y las brechas son menores de 0,01. Hay extrapolación: lo más parecido a Gale está a 8,8 veces la distancia típica entre cuadros terrestres. Y hay sesgo en el catálogo: al menos 12 de sus 50 zonas están en Estados Unidos.

La conclusión honesta: el sistema ordena candidatos, pero no demuestra que haya un único gemelo.

### 54 · Lo que el proyecto no resuelve
*(≈ 1 min)*

Los límites, con honestidad. Uno: los 8 rasgos y sus pesos los elegimos nosotros; no se aprenden de datos. Dos: hay brecha de dominio entre sensores, y el modelo de la Tierra incluye árboles y edificios. Tres: trabajamos a una sola escala de 3 km, y la rotación es solo en múltiplos de 90 grados. Cuatro: no hay verdad de referencia del parecido, y el ganador cambia con el peso del puntaje. Cinco: el bot se entrenó con frases del equipo, no con preguntas reales, y tiene sobreajuste. Seis: solo comparamos relieve; no evaluamos geología, hielo, polvo ni iluminación.

Como trabajo futuro: análisis multiescala, rotación continua, aprender la métrica con pares etiquetados por expertos, recolectar preguntas reales para el bot y usar parada temprana.

### 55 · Visión e IA para un problema planetario
*(≈ 45 s)*

Cerramos con tres ideas. Primera: un mapa de alturas es una imagen, y con eso filtros, derivadas y template matching aplican tal cual. Segunda: la estrategia de lo barato a lo caro aparece en todo el proyecto: 8 números para descartar millones de ventanas y la correlación solo para los finalistas; y en el bot, una red pequeña que cabe en el navegador. Tercera: decidir con honestidad: la lista corta comunica la incertidumbre del motor, y los umbrales y las guardas hacen que el bot prefiera decir «no sé» antes que equivocarse con confianza.

Gracias. ¿Tienen preguntas?

### 56 · Glosario · visión
*(anexo, solo si preguntan)*

[Diapositiva de apoyo. Mostrarla si surge una duda de términos: DEM, LOLA, HRSC/MOLA, gradiente, laplaciano, rugosidad, ventana deslizante, pooling, IQR, NCC, NMS.]

### 57 · Glosario · IA
*(anexo, solo si preguntan)*

[Diapositiva de apoyo: MLP, ReLU y softmax, entropía cruzada, Adam, dropout y L2, conjunto, int8, hashing de n-gramas, aumento de datos, vecino más cercano, re-ranking, IQR.]

---

## Preguntas probables y respuestas cortas

**¿Por qué no usaron una red convolucional para comparar terrenos?**
Porque no hay etiquetas de qué terreno se parece a cuál: no hay con qué entrenarla. Con descriptores y correlación, cada número se puede explicar y auditar. Una red siamesa sería un buen trabajo futuro si se consiguen pares etiquetados por expertos.

**¿Por qué solo 4 giros y no rotación continua?**
Porque los múltiplos de 90° no requieren interpolar: `rot90` reordena píxeles sin perder información. Una rotación arbitraria obliga a remuestrear y a recortar las esquinas. Está en los límites.

**¿La correlación no confunde terrenos con inclinaciones muy distintas?**
Sí, por diseño: la NCC quita el plano. Por eso el puntaje también usa los 8 rasgos físicos, y la web avisa cuando la pendiente del mejor candidato queda a más de 5° de la del sitio.

**¿Por qué mediana e IQR y no media y desviación?**
Porque las pendientes y rugosidades tienen colas largas (acantilados, cañones). Con media y desviación, unos pocos extremos dominarían la escala.

**¿Por qué hashing y no un vocabulario de palabras?**
El hashing no necesita diccionario, cualquier texto cabe en 1024 casillas y los n-gramas de letras toleran erratas. El costo son las colisiones: dos trozos distintos pueden caer en la misma casilla.

**¿Por qué tres redes y no una más grande?**
Promediar redes entrenadas con semillas distintas reduce la varianza; lo vimos en la diapositiva 19, donde una sola red podía equivocarse con mucha confianza.

**¿Por qué el bot completo acierta menos que la red sola?**
Porque prefiere abstenerse. Cuando la confianza está entre 0,4 y 0,6 pide aclarar en lugar de responder, y algunas de esas frases la red las habría acertado. A cambio, lo que responde lo acierta más seguido.

**¿Cómo saben que JavaScript calcula lo mismo que Python?**
Hay una prueba automática que compara las probabilidades de los dos para varias frases de referencia, con tolerancia de 2 milésimas. Es una de las 170 pruebas del bot.

**¿Los análogos que encontraron sirven para construir una base?**
No lo afirmamos. Comparamos solo relieve; la viabilidad depende también de geología, clima, logística e iluminación. Los resultados son exploratorios y la web lo dice.
