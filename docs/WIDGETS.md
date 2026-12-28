# Complementos propuestos para Beryllium

Son propuestas para una próxima versión. La plantilla actual utiliza componentes de KDE. Cada complemento se podría añadir o retirar desde el modo de edición y el lanzador seguiría siendo Kickoff.

## 1. Carpetas desplegables

Un icono azul junto a **Menú** da acceso a una carpeta elegida por el usuario. Al abrirlo se despliegan columnas de subcarpetas, como un menú de navegación. Una pestaña amarilla muestra la ruta activa. Con dos carpetas ancladas, **Proyectos** y **Descargas**, se podría llevar un archivo descargado al proyecto adecuado sin reorganizar las ventanas.

La primera entrega cubriría carpetas locales, navegación por teclado, apertura en Dolphin y cancelación con Escape. El siguiente paso sería mantener un archivo sobre una carpeta para entrar en ella y soltarlo en otra. La decisión entre mover, copiar y enlazar debe quedar en manos del usuario. Hay que probar con enlaces cíclicos, destinos de solo lectura y dos monitores antes de admitir ubicaciones remotas.

## 2. Espacios de trabajo

Una cuadrícula pequeña representa los escritorios virtuales. Cada ventana aparece como un rectángulo con una pestaña. La activa lleva la pestaña amarilla y una ventana que solicita atención incorpora un punto rojo. El objetivo es localizar una conversación o terminal sin abrir la vista general.

Primero probaría una representación esquemática de los escritorios y el cambio con teclado o ratón. Después estudiaría el arrastre de ventanas con las API de KWin disponibles en la versión instalada. Evitaría capturas del contenido de las ventanas y ocultaría los títulos cuando el usuario prefiera privacidad.

## 3. Monitor de actividad

Una tira compacta de barras verticales recuerda a Pulse. En el panel se vería la carga agrupada por núcleos o la actividad total, según el espacio. Al pulsar se abrirían temperatura, memoria y actividad de disco, con acceso al Monitor del sistema. Con el panel a 54 px interesa que las barras conserven separación a escalas de 125 % y 150 %.

Empezaría por las fuentes de datos del monitor de KDE. Usaría una actualización por segundo, suspendería las lecturas ocultas y distinguiría un sensor ausente de un valor cero. La temperatura se mostraría solo cuando el equipo la exponga.

## 4. Miniaplicaciones desprendibles

La idea de los Replicants se puede explorar con una primera vista pequeña del monitor de actividad, disponible en el escritorio y en el panel. Una misma configuración definiría los sensores, colores y frecuencia de actualización. Probaría el gesto de arrastre solo dentro del modo de edición para no mover elementos accidentalmente.

Antes de extenderlo a un mezclador o a un reproductor, comprobaría que cambiar de pantalla, cerrar sesión y retirar una de las vistas conserva la configuración de las demás.
