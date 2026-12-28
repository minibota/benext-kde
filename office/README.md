# Beryllium en LibreOffice y Apache OpenOffice

El instalador con `--office` copia los recursos a `$XDG_DATA_HOME/beryllium/office/` (normalmente `~/.local/share/beryllium/office/`) e intenta registrar la extensión para el usuario actual de LibreOffice. Cierra la suite antes de instalar. También puedes utilizar directamente los archivos de esta carpeta.

## LibreOffice 25.2 o posterior

1. Si no usaste `--office` o el instalador no confirmó el registro, abre `BerylliumIcons.oxt` desde el gestor de extensiones. Reinicia LibreOffice.
2. En **Herramientas → Opciones → LibreOffice → Apariencia**, activa **Activar temas de la aplicación** si aparece. Elige **Beryllium Light** o **Beryllium Dark**. La extensión deja intactos el tema activo, el color del papel y los estilos de los documentos.
3. Busca **Tema de iconos** en las opciones de LibreOffice y selecciona la misma variante. En 25.2 aparece en **Ver** y en otras versiones puede estar en **Apariencia**. Si los controles nativos de tu plataforma conservan otro fondo, escoge los iconos que contrasten con ese fondo. El nombre puede aparecer con guion bajo según la versión.
4. Abre el selector de color del texto o de relleno. Las paletas **BerylliumLight** y **BerylliumDark** tienen 40 muestras cada una. Las diez primeras proceden de cada variante. Las otras treinta son comunes para compartir documentos.

La extensión incluye 148 grupos de iconos para 257 nombres de órdenes UNO, incluidos los alias, con tamaños de 16, 24 y 32 píxeles. Cubre operaciones frecuentes de Writer, Calc e Impress. Las órdenes sin icono propio quedan a cargo de LibreOffice. Al alternar la apariencia de Plasma, comprueba los dos selectores de LibreOffice. Para desinstalar, vuelve a los valores automáticos y elimina Beryllium en el gestor de extensiones.

## Apache OpenOffice 4

1. En Draw, abre **Formato → Área → Colores → Cargar lista de colores**. Selecciona `BerylliumLight.soc` o `BerylliumDark.soc`. Antes de cambiar la paleta, guarda cualquier lista personalizada.
2. En cada aplicación, abre **Herramientas → Personalizar → Barras de herramientas**. Selecciona la orden y usa **Modificar → Cambiar icono → Importar**. Elige el PNG en `OpenOffice/Light` para barras claras o en `OpenOffice/Dark` para oscuras. El tamaño pequeño está en `16` y el grande en `26`.
3. Prueba con `open.png`, `save.png`, `print.png`, `bold.png`, `autosum.png` y `presentation.png`. Para revertir un cambio, usa **Restablecer icono** en el mismo menú.

OpenOffice conserva sus controles nativos. La importación de iconos y paletas es manual. La extensión OXT es exclusiva de LibreOffice.

## Desarrollo

Genera los archivos desde la raíz con `python3 tools/office/generate.py` y `rsvg-convert` en la ruta de ejecutables. Las formas compartidas proceden de `tools/icons/actions.py`. Ejecuta `python3 tests/test_office.py` para validar las rutas, los colores y los tamaños de las dos variantes.

Referencias de [iconos de LibreOffice](https://design.blog.documentfoundation.org/2017/10/23/how-to-bundle-icon-themes/), [apariencia](https://help.libreoffice.org/latest/es/text/shared/optionen/01012000.html), [paletas de Apache OpenOffice](https://wiki.openoffice.org/wiki/Documentation/AOO4_User_Guides/Getting_Started/Getting_Started_with_Draw/Choosing_and_Defining_Colors) e [importación de iconos](https://wiki.openoffice.org/wiki/Documentation/AOO4_User_Guides/Writer_Guide/Customizing_Writer/Customizing_Toolbars/Choosing_Icons_for_Toolbar_Commands).
