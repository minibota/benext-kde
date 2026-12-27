# Plasma Login Manager

Usa el formulario de acceso que suministra KDE y el fondo de Beryllium. Para instalar los dos fondos en una ruta que pueda leer el gestor de acceso, ejecuta desde la raíz del proyecto `python3 install.py --skip-decoration --login plasmalogin`. El comando instala también los recursos personales.

En Preferencias del sistema busca la configuración de Plasma Login. Selecciona un fondo de tipo Imagen y elige **Beryllium Light · Folds** o **Beryllium Dark · Folds**. Si la galería todavía no los muestra, selecciona el JPEG correspondiente desde `/usr/share/wallpapers/BerylliumLight/contents/images/` o `/usr/share/wallpapers/BerylliumDark/contents/images/`. En caso de querer el mismo fondo en la pantalla de bloqueo, selecciónalo también en la configuración de bloqueo de pantalla de tu cuenta.

Los dos archivos `*.conf.example` documentan las claves visuales para el complemento `org.kde.image`. Sirven para revisar la configuración resultante. El instalador no los escribe en `/etc`. No sustituyas `/etc/plasmalogin.conf` por estos fragmentos, pues ese archivo puede contener ajustes locales que se deben conservar. El cambio entre Light y Dark dentro de tu cuenta es independiente del fondo de acceso que verán los demás usuarios.

Referencias de KDE para revisar cambios entre versiones

- [Plasma Login Manager](https://github.com/KDE/plasma-login-manager)
- [Complemento de fondos de imagen](https://github.com/KDE/plasma-workspace/tree/master/wallpapers/image)
