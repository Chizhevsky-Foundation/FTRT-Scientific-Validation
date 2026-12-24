# Política de seguridad

## Alcance honesto

Este es un repositorio científico de la Fundación Chizhevsky: código de
análisis, datos y documentación. No es un servicio en producción, no
guarda datos de usuarios, no tiene cuentas ni claves, y sus resultados
**no deben usarse como alerta operativa** de tormentas solares ni de
ningún otro fenómeno (ver el estado real en el README).

Aun así, la seguridad importa: un script que descarga datos, una
dependencia comprometida o un secreto filtrado en el historial dañan a
quien clone y ejecute este código.

## Cómo reportar

- **No abras un issue público** con detalles explotables ni con secretos.
- Escribe a **ia.mechmind@gmail.com** con asunto
  `[seguridad] FTRT-Scientific-Validation` y describe el problema, el
  fichero o dependencia afectada y cómo reproducirlo.
- Si el problema es una dependencia, Dependabot ya vigila
  `requirements.txt` y las acciones de GitHub; un aviso por correo ayuda
  a priorizarlo.

## Qué se considera problema de seguridad aquí

- Secretos o credenciales versionados, en el árbol o en el historial.
- Código que ejecute contenido remoto sin verificar, o que escriba fuera
  del repositorio sin avisar.
- Dependencias con vulnerabilidades conocidas sin parche disponible en
  los suelos de `requirements.txt`.
- Workflows con permisos más amplios de lo necesario.

## Qué no es un problema de seguridad

- Que una hipótesis no se sostenga: eso es ciencia funcionando, y se
  discute en issues y en los informes de contraste.
- Resultados que no gusten. Crear para refutar también vale para esto.

## Respuesta

El mantenedor revisa los avisos cuando puede; no hay SLA. Si el arreglo
es claro, irá en un PR pequeño para revisión, como todo en esta casa.
